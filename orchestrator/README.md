# Orchestrator policy

`workflow.json` lists the eight phases. Each requirement gets one folder under `projects/<name>/`.

- `intake/requirement.md` is the requirement you supplied.
- `project.json` records the folder name and points at `app/`.
- `artifacts/` holds the eight phase write-ups.
- `app/` is the application the agents build for that requirement.
- `state.json` stores phase status.

`scripts/new_project.py` only creates that folder. The agents run when you start the SDLC Orchestrator in Copilot and point it at the requirement. Editing the requirement file by itself does not start them.
