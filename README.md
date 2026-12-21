# Agentic SDLC

The agents are generic. Each requirement becomes its own folder under `projects/`. The folder name comes from the name you give the requirement. Inside that folder are the requirement, the agent write-ups, and the application.

`projects/todo-list/` is the finished example. It is a to-do list, not a template the next requirement must copy.

## How to start a new application

1. Write the requirement in a Markdown file anywhere, for example `my-requirement.md`.
2. From the repository root, create the project folder. The name you pass is the folder name:

```bash
# Create projects/leave-tracker/ from that requirement. Does not write application code yet.
python scripts/new_project.py --name "Leave tracker" --requirement my-requirement.md
```

That creates:

```text
projects/leave-tracker/
  intake/requirement.md
  artifacts/
  app/
  project.json
  state.json
```

3. In Copilot Agent Mode, select the SDLC Orchestrator and tell it to run `projects/leave-tracker/intake/requirement.md`.
4. The eight agents then work only inside `projects/leave-tracker/`. They run the phases below, one at a time. You approve each phase before the next one starts.
5. Saving a change to the requirement file does not start the agents. Run the orchestrator again for that same folder when you want them to continue.

## The eight phases

Phase 1 is requirements. The Requirements agent reads `intake/requirement.md`, turns it into testable requirements, and asks any question that would change the page. For the leave tracker that file is `projects/leave-tracker/artifacts/requirements.md`. The `app/` folder stays empty. Nothing is coded until you approve this phase.

The same stop happens after every phase. Reply **approve** to start the next one.

| Phase | What it does | File it writes |
|---|---|---|
| 1. Requirements | Turns the requirement into testable requirements. | `artifacts/requirements.md` |
| 2. Architecture | Chooses the structure and technology. Still no code. | `artifacts/architecture.md` |
| 3. Design review | Checks that design before coding starts. | `artifacts/design-review.md` |
| 4. Planning | Splits the work into small tasks. | `artifacts/impl-plan.md` |
| 5. Implementation | Writes the application and its tests in `app/`. | `artifacts/implementation-report.md` |
| 6. Code review | Reviews that code. | `artifacts/code-review.md` |
| 7. Verification | Writes manual tests and automation source. | `artifacts/verification-report.md` |
| 8. Pull request | Writes the pull-request description. | `artifacts/pr-description.md` |

Application code is written in phase 5, inside `projects/<name>/app/`. Phases 1 through 4 only write files in `artifacts/`.

## Commands for the to-do list

Run these from the repository root.

```bash
# Install the to-do list libraries.
python -m pip install -r projects/todo-list/app/requirements.txt

# Start the to-do list. Open http://127.0.0.1:8000/
cd projects/todo-list/app && python -m uvicorn app:app --reload --port 8000

# Install pytest, then run the to-do list tests.
python -m pip install -r projects/todo-list/app/requirements-dev.txt
python -m pytest -q projects/todo-list/app/tests

# Read the tasks saved in the local database. completed is 0 for open and 1 for done.
sqlite3 projects/todo-list/app/tasks.db "SELECT id, title, description, completed, priority FROM tasks;"
```

The to-do page is http://127.0.0.1:8000/. The API reference is http://127.0.0.1:8000/docs.

## What sits in the to-do list folder

| Piece | Where |
|---|---|
| Requirement | `projects/todo-list/intake/requirement.md` |
| Agent write-ups | `projects/todo-list/artifacts/` |
| Application | `projects/todo-list/app/` |
| Checkpoint | `projects/todo-list/state.json` |

How to explain a run: `docs/FRAMEWORK_EXPLANATION.md`.
