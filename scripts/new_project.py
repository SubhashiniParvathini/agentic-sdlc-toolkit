"""Create projects/<name>/ for one requirement.

The folder name is taken from the project name. This script copies the requirement in and creates the empty folders the agents use. It does not write the application.
"""
from __future__ import annotations
import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def slugify(value: str) -> str:
    value = re.sub(r"[^a-zA-Z0-9]+", "-", value.strip().lower()).strip("-")
    if not value:
        raise ValueError("Project name must contain letters or numbers")
    return value[:48]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--name", required=True, help="Short name for this requirement")
    parser.add_argument("--requirement", required=True, help="Path to a Markdown/text requirement file")
    parser.add_argument("--project-id", help="Optional unique project ID; defaults to a slug")
    args = parser.parse_args()
    requirement = Path(args.requirement).expanduser().resolve()
    if not requirement.is_file():
        raise SystemExit(f"Requirement file not found: {requirement}")
    try:
        project_id = args.project_id or slugify(args.name)
    except ValueError as error:
        parser.error(str(error))
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]{1,63}", project_id):
        raise SystemExit("Project ID must be 2-64 letters, numbers, dots, underscores or hyphens")
    workspace = ROOT / "projects" / project_id
    if workspace.exists():
        raise SystemExit(f"Project already exists. Use /resume-sdlc {project_id} or choose another name.")
    text = requirement.read_text(encoding="utf-8")
    if not text.strip():
        parser.error("Write the requirement before creating a project.")
    workflow = json.loads((ROOT / "orchestrator/workflow.json").read_text(encoding="utf-8"))
    phases = workflow["phases"]
    first_phase = phases[0]
    phase_states = {
        str(phase["id"]): {
            "stage_name": phase["name"],
            "status": "ready" if phase["id"] == first_phase["id"] else "blocked",
            "attempts": 0,
            "updated_at": None,
            "artifact": None,
        }
        for phase in phases
    }
    (workspace / "intake").mkdir(parents=True)
    (workspace / "artifacts").mkdir()
    (workspace / "app").mkdir()
    (workspace / "intake" / "requirement.md").write_text(text, encoding="utf-8")
    manifest = {
        "project_id": project_id,
        "project_name": args.name,
        "requirement_source": "intake/requirement.md",
        "application_path": "app",
        "target_stack": {},
        "runtime": {},
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    (workspace / "project.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    state = {
        "workflow": workflow["workflow"], "project_id": project_id, "project_name": args.name,
        "status": "not_started",
        "current_phase": first_phase["id"],
        "current_phase_name": first_phase["name"],
        "last_completed_phase": 0,
        "last_completed_phase_name": None,
        "approved_phases": [], "rejected_phases": [],
        "phase_states": phase_states,
        "events": [{
            "at": manifest["created_at"], "type": "project_created", "phase": None,
            "attempt": None, "artifact": None,
            "message": "Workspace initialized from the local requirement.",
        }],
        "artifacts": [],
        "changes": [],
        "active_change": None,
    }
    (workspace / "state.json").write_text(json.dumps(state, indent=2), encoding="utf-8")
    print(f"Created projects/{project_id}/. To continue in Copilot Chat: /resume-sdlc {project_id}")


if __name__ == "__main__":
    main()
