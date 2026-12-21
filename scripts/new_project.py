"""Create projects/<name>/ for one requirement.

The folder name is taken from the project name. This script copies the requirement in and creates the empty folders the agents use. It does not write the application.
"""
from __future__ import annotations
import argparse, json, re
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
    project_id = args.project_id or slugify(args.name)
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]{1,63}", project_id):
        raise SystemExit("Project ID must be 2-64 letters, numbers, dots, underscores or hyphens")
    workspace = ROOT / "projects" / project_id
    if workspace.exists():
        raise SystemExit(f"Project workspace already exists: {workspace}. Choose a new project ID.")
    phases = json.loads((ROOT / "orchestrator" / "workflow.json").read_text(encoding="utf-8"))["phases"]
    first_phase = phases[0]
    phase_states = {
        str(phase["id"]): {
            "stage_name": phase["name"],
            "status": "ready" if phase["id"] == first_phase["id"] else "blocked",
            "attempts": 0,
            "updated_at": None,
        }
        for phase in phases
    }
    (workspace / "intake").mkdir(parents=True)
    (workspace / "artifacts").mkdir()
    (workspace / "app").mkdir()
    (workspace / "intake" / "requirement.md").write_text(requirement.read_text(encoding="utf-8"), encoding="utf-8")
    manifest = {
        "project_id": project_id,
        "project_name": args.name,
        "description": "Created from the supplied requirement. The agents design and build the application in app/.",
        "requirement_source": "intake/requirement.md",
        "application_path": "app",
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    (workspace / "project.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    state = {
        "workflow": "agentic-sdlc", "project_id": project_id, "project_name": args.name,
        "status": "not_started",
        "current_phase": first_phase["id"],
        "current_phase_name": first_phase["name"],
        "last_completed_phase": 0,
        "last_completed_phase_name": None,
        "approved_phases": [], "rejected_phases": [],
        "phase_states": phase_states,
        "events": [{"at": datetime.now(timezone.utc).isoformat(), "type": "project_created", "message": "Workspace initialized from the local requirement."}],
        "artifacts": [], "execution_mode": "copilot_agent_execution_pending"
    }
    (workspace / "state.json").write_text(json.dumps(state, indent=2), encoding="utf-8")
    print(f"Created project workspace: {workspace}")
    print(f"Project ID: {project_id}")
    print("Next: open this repository in Copilot Agent Mode and run the SDLC Orchestrator with:")
    print(f"  projects/{project_id}/intake/requirement.md")

if __name__ == "__main__":
    main()
