"""Record one orchestrator action. Reading status never advances a project."""
from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile

if __package__:
    from .ports import assign_port
else:  # Invoked directly as python scripts/checkpoint.py
    from ports import assign_port

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = json.loads((ROOT / "orchestrator/workflow.json").read_text(encoding="utf-8"))
PHASES = {phase["id"]: phase for phase in WORKFLOW["phases"]}
ORDER = list(PHASES)
LIMIT = WORKFLOW["controls"]["max_retries_per_phase"]
PAUSE = WORKFLOW["controls"]["pause_after_phase"]
BASELINE = WORKFLOW["workspace"]["requirement"]
BACKUP = WORKFLOW["workspace"]["requirement_backup"].strip("/")
IMPLEMENTATION = next(number for number, phase in PHASES.items() if phase["name"] == "implementation")
PHASE_STATE_FIELDS = {"stage_name", "status", "attempts", "updated_at", "artifact"}
EVENT_FIELDS = {"at", "type", "phase", "attempt", "artifact", "message"}


def phase_label(number: int) -> str:
    return f"{number} - {PHASES[number]['name'].replace('-', ' ').title()}"


def project_file(folder: Path, relative: object) -> Path:
    if not isinstance(relative, str) or not relative or Path(relative).is_absolute():
        raise ValueError("Project files must stay inside the project.")
    path = (folder / relative).resolve()
    if not path.is_relative_to(folder.resolve()):
        raise ValueError("Project files must stay inside the project.")
    return path


def open_change_keeps_app(state: dict) -> bool:
    """A change may leave the application in place while implementation is redone."""
    active = state.get("active_change")
    if not active:
        return False
    change = next(item for item in state["changes"] if item["id"] == active)
    phase_status = state["phase_states"][str(IMPLEMENTATION)]["status"]
    return change["from_phase"] <= IMPLEMENTATION and phase_status in {"ready", "blocked"}


def check_application(folder: Path, status: str, state: dict) -> None:
    manifest = json.loads((folder / "project.json").read_text(encoding="utf-8"))
    app = folder / manifest["application_path"]
    existing = manifest.get("target_stack", {}).get("status") == "existing"
    has_files = app.is_dir() and any(p.is_file() for p in app.rglob("*") if not p.name.startswith("."))
    if status in {"ready", "blocked"} and not existing and has_files and not open_change_keeps_app(state):
        raise ValueError("Application files exist before implementation. Confirm the checkpoint before resuming.")
    if status in {"approved", "awaiting_approval"} and not has_files:
        raise ValueError("Implementation is recorded but the application is missing.")


def validate_changes(folder: Path, manifest: dict, state: dict) -> None:
    changes = state.get("changes", [])
    if not isinstance(changes, list):
        raise ValueError("Changes must be a list.")
    for index, change in enumerate(changes, start=1):
        if not isinstance(change, dict) or change.get("id") != index:
            raise ValueError("Change ids must be sequential.")
        if change.get("from_phase") not in PHASES or not str(change.get("reason", "")).strip():
            raise ValueError(f"Check change {index}.")
        if not change.get("opened_at") or not isinstance(change.get("previous_approved_phases"), list):
            raise ValueError(f"Check change {index}.")
        backup = project_file(folder, change.get("backup", ""))
        archive = project_file(folder, change.get("archive", ""))
        if not backup.is_file() or not backup.read_text(encoding="utf-8").strip():
            raise ValueError(f"Missing backup for change {index}.")
        if not archive.is_dir():
            raise ValueError(f"Missing archive for change {index}.")
    active = state.get("active_change")
    if active is not None and active not in {item["id"] for item in changes}:
        raise ValueError("The open change is not recorded.")
    if changes and manifest["requirement_source"] != BASELINE:
        raise ValueError(f"The current requirement must stay at {BASELINE}.")


def load(folder: Path) -> dict:
    """Refuse inconsistent checkpoints rather than inferring a human decision."""
    manifest = json.loads((folder / "project.json").read_text(encoding="utf-8"))
    state = json.loads((folder / "state.json").read_text(encoding="utf-8"))
    state.setdefault("changes", [])
    state.setdefault("active_change", None)
    if any(not PHASE_STATE_FIELDS.issubset(step) for step in state.get("phase_states", {}).values()):
        raise ValueError("Checkpoint phase states are missing required fields.")
    if any(not EVENT_FIELDS.issubset(event) for event in state.get("events", [])):
        raise ValueError("Checkpoint events are missing required fields.")
    current = state["current_phase"]
    approved = state["approved_phases"]
    if not (manifest["project_id"] == state["project_id"] == folder.name):
        raise ValueError("Folder name, project.json and state.json must identify the same project.")
    if not project_file(folder, manifest["requirement_source"]).is_file():
        raise ValueError("Missing project requirement.")
    if not project_file(folder, BASELINE).is_file():
        raise ValueError("Missing original requirement.")
    validate_changes(folder, manifest, state)
    if approved != ORDER[:len(approved)]:
        raise ValueError("Approvals are out of order.")
    completed = approved == ORDER
    expected_current = ORDER[-1] if completed else ORDER[len(approved)]
    if completed != (state["status"] == "completed") or current != expected_current:
        raise ValueError("Current phase conflicts with recorded approvals.")
    last = approved[-1] if approved else 0
    if (
        state["last_completed_phase"] != last
        or state["last_completed_phase_name"] != PHASES.get(last, {}).get("name")
        or state["current_phase_name"] != PHASES[current]["name"]
    ):
        raise ValueError("Phase summary does not match the workflow and approvals.")

    for number, phase in PHASES.items():
        step = state["phase_states"][str(number)]
        status = step["status"]
        if step["stage_name"] != phase["name"] or (status == "approved") != (number in approved):
            raise ValueError(f"Check phase {number} name and approval.")
        if number > current and status != "blocked":
            raise ValueError(f"Phase {number} must remain blocked.")
        if not 0 <= step["attempts"] <= LIMIT:
            raise ValueError(f"Invalid attempt count for phase {number}.")
        if number == current and not completed:
            expected = "ready" if state["status"] in {"not_started", "paused"} else state["status"]
            if status != expected:
                raise ValueError(f"Phase {number} status conflicts with the checkpoint.")
        if phase["name"] == "implementation":
            check_application(folder, status, state)
        path = folder / "artifacts" / phase["artifact"]
        if status in {"approved", "awaiting_approval"}:
            text = path.read_text(encoding="utf-8") if path.is_file() else ""
            if not text.strip():
                raise ValueError(f"Missing or empty {path.name}. Review the checkpoint before continuing.")
            relative = f"artifacts/{path.name}"
            if path.name not in state["artifacts"] or step.get("artifact", relative) != relative:
                raise ValueError(f"Checkpoint does not reference {path.name} correctly.")
            header = re.search(r"^- \*\*Status:\*\* (.+)$", text, re.M)
            if header and header[1].strip().replace(" ", "_").lower() != status:
                raise ValueError(f"{path.name} disagrees with phase {number} status.")
        elif status in {"ready", "blocked"} and path.exists():
            raise ValueError(f"Unexpected {path.name} before phase {number} started.")
    return state


def summary(folder: Path) -> str:
    state = load(folder)
    current = state["current_phase"]
    step = state["phase_states"][str(current)]
    status = state["status"]
    actions = {
        "not_started": f"Start {PHASES[current]['agent']}.",
        "ready": "Run the current phase.",
        "paused": "Choose whether to continue here or in a new chat.",
        "in_progress": f"Resume {PHASES[current]['agent']} without starting a new attempt.",
        "awaiting_approval": f"Review {PHASES[current]['artifact']}: approve, reject or revise.",
        "rejected": "Stopped by human decision.",
        "escalated": "Attempt limit reached. Human review required.",
        "completed": "All phases approved.",
    }
    following = next((n for n in PHASES if n > current), None)
    changes = state.get("changes") or []
    note = ""
    active = state.get("active_change")
    if active:
        change = next(item for item in changes if item["id"] == active)
        note = (
            f"\nRequirement change {active}. Current requirement: {BASELINE}. "
            f"Previous wording: {change['backup']}"
        )
    elif changes:
        note = f"\nRequirement changes recorded: {len(changes)}."
    return (
        f"{state.get('project_name', folder.name)} | {phase_label(current)} | "
        f"{status.replace('_', ' ')} | {len(state['approved_phases'])}/{len(PHASES)} approved | "
        f"attempt {step['attempts']}/{LIMIT}\n"
        f"Next phase: {phase_label(following) if following else 'none'}. Action: {actions[status]}"
        f"{note}"
    )


def save(path: Path, text: str) -> None:
    with NamedTemporaryFile("w", dir=path.parent, encoding="utf-8", delete=False) as temp:
        temp.write(text)
    Path(temp.name).replace(path)


def record(folder: Path, number: int, action: str, feedback: str = "") -> None:
    state = load(folder)
    status = state["status"]
    allowed = {
        "start": {"not_started", "ready", "paused"},
        "submit": {"in_progress"},
        "approve": {"awaiting_approval"},
        "revise": {"awaiting_approval"},
        "reject": {"awaiting_approval"},
    }
    if number != state["current_phase"] or status not in allowed[action]:
        raise ValueError(f"Cannot {action} phase {number}. {summary(folder)}")

    now = datetime.now(timezone.utc).isoformat()
    phase = PHASES[number]
    step = state["phase_states"][str(number)]
    path = folder / "artifacts" / phase["artifact"]
    if action in {"start", "revise"}:
        if action == "revise" and not feedback.strip():
            raise ValueError("Include the requested changes.")
        if step["attempts"] >= LIMIT:
            status, event = "escalated", "attempt_limit_reached"
        else:
            step["attempts"] += 1
            status = "in_progress"
            event = "phase_started" if action == "start" else "revision_requested"
    elif action == "submit":
        if not path.is_file() or not path.read_text(encoding="utf-8").strip():
            raise ValueError(f"Write {path.name} before submitting phase {number}.")
        status, event = "awaiting_approval", "phase_submitted"
        if phase["name"] == "implementation":
            check_application(folder, status, state)
            port = assign_port(folder)
            if port is not None:
                print(f"Saved web port: {port}")
        step["artifact"] = f"artifacts/{path.name}"
        if path.name not in state["artifacts"]:
            state["artifacts"].append(path.name)
        if phase["name"] == "requirements" and (path.parent / "clarification-log.md").is_file():
            if "clarification-log.md" not in state["artifacts"]:
                state["artifacts"].append("clarification-log.md")
    elif action == "reject":
        status, event = "rejected", "human_rejected"
        state["rejected_phases"].append(number)
    else:
        status, event = "approved", "human_approved"
        state["approved_phases"].append(number)
        state["last_completed_phase"] = number
        state["last_completed_phase_name"] = phase["name"]

    if action in {"submit", "approve", "reject", "revise"}:
        text = path.read_text(encoding="utf-8")
        approver = f"human, {now[:10]}" if action == "approve" else "PENDING"
        text = re.sub(r"^- \*\*Status:\*\* .+$", f"- **Status:** {status.replace('_', ' ')}", text, count=1, flags=re.M)
        text = re.sub(r"^- \*\*Approver:\*\* .+$", f"- **Approver:** {approver}", text, count=1, flags=re.M)
        save(path, text)

    step.update(status=status, updated_at=now)
    state["status"] = status
    if status == "approved":
        if number != ORDER[-1]:
            upcoming = ORDER[len(state["approved_phases"])]
            state["current_phase"] = upcoming
            state["current_phase_name"] = PHASES[upcoming]["name"]
            state["phase_states"][str(upcoming)].update(status="ready", updated_at=now)
            state["status"] = "paused" if number == PAUSE else "ready"
        else:
            state["status"] = "completed"
            active = state.get("active_change")
            if active:
                for change in state["changes"]:
                    if change["id"] == active:
                        change["closed_at"] = now
                state["active_change"] = None
    state["events"].append({
        "at": now, "type": event, "phase": number, "attempt": step["attempts"],
        "artifact": f"artifacts/{path.name}", "message": feedback or event.replace("_", " "),
    })
    save(folder / "state.json", json.dumps(state, indent=2) + "\n")


def archive_replaced_reports(folder: Path, state: dict, destination: Path, from_phase: int) -> None:
    destination.mkdir(parents=True, exist_ok=True)
    for phase in PHASES.values():
        if phase["id"] < from_phase:
            continue
        source = folder / "artifacts" / phase["artifact"]
        if source.is_file():
            source.rename(destination / phase["artifact"])
    if from_phase == ORDER[0]:
        log = folder / "artifacts" / "clarification-log.md"
        if log.is_file():
            log.rename(destination / log.name)
    state["artifacts"] = [name for name in state["artifacts"] if (folder / "artifacts" / name).is_file()]


def reopen_phases(state: dict, from_phase: int, now: str) -> None:
    approved = [number for number in state["approved_phases"] if number < from_phase]
    state["approved_phases"] = approved
    state["rejected_phases"] = [number for number in state["rejected_phases"] if number < from_phase]
    last = approved[-1] if approved else 0
    state["last_completed_phase"] = last
    state["last_completed_phase_name"] = PHASES[last]["name"] if last else None
    state["current_phase"] = from_phase
    state["current_phase_name"] = PHASES[from_phase]["name"]
    state["status"] = "ready"
    for number in PHASES:
        if number < from_phase:
            continue
        step = state["phase_states"][str(number)]
        step.update(
            status="ready" if number == from_phase else "blocked",
            attempts=0,
            updated_at=now,
            artifact=None,
        )


def open_change(folder: Path, requirement: str, reason: str, from_phase: int | None) -> None:
    """Keep this project and redo the phases affected by a new requirement."""
    state = load(folder)
    if state["status"] == "not_started":
        raise ValueError(f"This project has not started. Update {BASELINE} before phase 1, or start that phase.")
    if not reason.strip():
        raise ValueError("Include the reason for the change.")
    start = ORDER[0] if from_phase is None else from_phase
    if start not in PHASES:
        raise ValueError("Choose a phase from the workflow.")
    if state["status"] != "completed" and start > state["current_phase"]:
        raise ValueError(f"Phase {start} has not been reached. Current phase is {state['current_phase']}.")
    source = Path(requirement).expanduser().resolve()
    if not source.is_file():
        raise ValueError(f"Requirement file not found: {source}")
    text = source.read_text(encoding="utf-8")
    if not text.strip():
        raise ValueError("Write the requirement before recording a change.")
    current_path = project_file(folder, BASELINE)
    if text == current_path.read_text(encoding="utf-8"):
        raise ValueError("That requirement matches the active one. Nothing to change.")

    now = datetime.now(timezone.utc).isoformat()
    change_id = len(state.get("changes", [])) + 1
    relative_archive = f"{BACKUP}/{change_id:03d}"
    relative_backup = f"{relative_archive}/request.md"
    backup = project_file(folder, relative_backup)
    archive = project_file(folder, relative_archive)
    if archive.exists():
        raise ValueError(f"Change {change_id} already has files.")
    previous_attempts = {
        str(number): state["phase_states"][str(number)]["attempts"] for number in PHASES if number >= start
    }
    archive.mkdir(parents=True)
    backup.write_text(current_path.read_text(encoding="utf-8"), encoding="utf-8")
    current_path.write_text(text, encoding="utf-8")
    archive_replaced_reports(folder, state, archive, start)
    if state.get("active_change"):
        for earlier in state["changes"]:
            if earlier["id"] == state["active_change"]:
                earlier["superseded_at"] = now
    state.setdefault("changes", []).append({
        "id": change_id,
        "reason": reason.strip(),
        "backup": relative_backup,
        "from_phase": start,
        "archive": relative_archive,
        "previous_status": state["status"],
        "previous_approved_phases": list(state["approved_phases"]),
        "previous_attempts": previous_attempts,
        "opened_at": now,
    })
    state["active_change"] = change_id
    reopen_phases(state, start, now)
    manifest = json.loads((folder / "project.json").read_text(encoding="utf-8"))
    manifest["requirement_source"] = BASELINE
    save(folder / "project.json", json.dumps(manifest, indent=2) + "\n")
    state["events"].append({
        "at": now, "type": "requirement_change", "phase": start, "attempt": 0,
        "artifact": BASELINE, "message": reason.strip(),
    })
    save(folder / "state.json", json.dumps(state, indent=2) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project")
    parser.add_argument("phase_or_change", help="Phase number, or change")
    parser.add_argument("action", nargs="?", default=None)
    parser.add_argument("feedback", nargs="?", default="")
    parser.add_argument("--requirement", help="Markdown file containing the changed requirement")
    parser.add_argument("--reason", default="", help="Why the requirement changed")
    parser.add_argument("--from", dest="from_phase", type=int, help="First phase to redo; default is phase 1")
    args = parser.parse_args()
    folder = ROOT / "projects" / args.project
    if (
        folder.parent != ROOT / "projects" or folder.name != args.project
        or folder.is_symlink() or not (folder / "project.json").is_file()
    ):
        parser.error("Use an existing project folder name, not a path.")
    try:
        if args.phase_or_change == "change":
            if args.action or args.feedback:
                parser.error("A requirement change uses --requirement and --reason.")
            if not args.requirement:
                parser.error("Pass --requirement with the new requirement file.")
            open_change(folder, args.requirement, args.reason, args.from_phase)
        else:
            if args.requirement or args.reason or args.from_phase is not None:
                parser.error("Use the change action to record a new requirement.")
            if args.action not in {"start", "submit", "approve", "revise", "reject"}:
                parser.error("Action must be start, submit, approve, revise or reject.")
            try:
                number = int(args.phase_or_change)
            except ValueError:
                parser.error("Use a phase number or change.")
            if number not in PHASES:
                parser.error("Choose a phase from the workflow.")
            record(folder, number, args.action, args.feedback)
        print(summary(folder))
    except (OSError, KeyError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
