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


def phase_label(number: int) -> str:
    return f"{number} - {PHASES[number]['name'].replace('-', ' ').title()}"


def check_application(folder: Path, status: str) -> None:
    manifest = json.loads((folder / "project.json").read_text(encoding="utf-8"))
    app = folder / manifest["application_path"]
    existing = manifest.get("target_stack", {}).get("status") == "existing"
    has_files = app.is_dir() and any(p.is_file() for p in app.rglob("*") if not p.name.startswith("."))
    if status in {"ready", "blocked"} and not existing and has_files:
        raise ValueError("Application files exist before implementation. Confirm the checkpoint before resuming.")
    if status in {"approved", "awaiting_approval"} and not has_files:
        raise ValueError("Implementation is recorded but the application is missing.")


def load(folder: Path) -> dict:
    """Refuse inconsistent checkpoints rather than inferring a human decision."""
    manifest = json.loads((folder / "project.json").read_text(encoding="utf-8"))
    state = json.loads((folder / "state.json").read_text(encoding="utf-8"))
    current = state["current_phase"]
    approved = state["approved_phases"]
    if not (manifest["project_id"] == state["project_id"] == folder.name):
        raise ValueError("Folder name, project.json and state.json must identify the same project.")
    if not (folder / manifest["requirement_source"]).is_file():
        raise ValueError("Missing project requirement.")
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
            check_application(folder, status)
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
    return (
        f"{state.get('project_name', folder.name)} | {phase_label(current)} | "
        f"{status.replace('_', ' ')} | {len(state['approved_phases'])}/{len(PHASES)} approved | "
        f"attempt {step['attempts']}/{LIMIT}\n"
        f"Next phase: {phase_label(following) if following else 'none'}. Action: {actions[status]}"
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
            check_application(folder, status)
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
    state["events"].append({
        "at": now, "type": event, "phase": number, "attempt": step["attempts"],
        "artifact": f"artifacts/{path.name}", "message": feedback or event.replace("_", " "),
    })
    save(folder / "state.json", json.dumps(state, indent=2) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project")
    parser.add_argument("phase", type=int, choices=PHASES)
    parser.add_argument("action", choices=["start", "submit", "approve", "revise", "reject"])
    parser.add_argument("feedback", nargs="?", default="")
    args = parser.parse_args()
    folder = ROOT / "projects" / args.project
    if (
        folder.parent != ROOT / "projects" or folder.name != args.project
        or folder.is_symlink() or not (folder / "project.json").is_file()
    ):
        parser.error("Use an existing project folder name, not a path.")
    try:
        record(folder, args.phase, args.action, args.feedback)
        print(summary(folder))
    except (OSError, KeyError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
