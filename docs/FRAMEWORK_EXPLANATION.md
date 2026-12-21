# How the toolkit works

“I write a requirement and give it a project name. The orchestrator creates a folder, then delegates each phase to a specialist. I review each result before the next phase starts. I can continue from a different laptop using the saved project files.”

The same agents handle the to-do list, leave tracker and future applications. Only the examples use FastAPI and SQLite by default. New projects start without a selected stack.

## From requirement to application

Use the [README commands](../README.md) in the terminal to run an existing app, or the [Copilot prompts](../.github/prompts/) in chat to create or continue a project. Saving a requirement alone does not start an agent.

Each folder under `projects/` contains:

- `intake/requirement.md` — the copied requirement. Later edits to the original file do not change this copy.
- `project.json` — project ID, approved stack and launch settings.
- `state.json` — current phase, attempts, decisions and history.
- `artifacts/` — reports handed from one specialist to the next.
- `app/` — application, tests and local data.

The [workflow](../orchestrator/workflow.json) defines phase order, agents and report names. The [orchestrator](../.github/agents/sdlc-orchestrator.agent.md) records each start, submission and decision through `scripts/checkpoint.py`. Approving makes the next phase eligible. A revision uses another attempt, up to three total. Rejection stops work. After planning, the orchestrator pauses for a handoff. The last phase writes a PR draft, not a remote PR.

If a run is interrupted, `/resume-sdlc <id>` checks the saved work before continuing. An unfinished attempt resumes without another attempt charge. A submitted report waits for a decision. If files and approvals disagree, review the mismatch before making changes. Never use an existing file as proof of approval.

## Optional manual setup

To create the folder without running agents, use one of these **instead of** `/start-sdlc`:

```bash
# Mac
python3 scripts/new_project.py --name "Leave Tracker Demo" --requirement my-requirement.md
```

```powershell
# Windows
py -3 scripts/new_project.py --name "Leave Tracker Demo" --requirement my-requirement.md
```

Then send `/resume-sdlc leave-tracker-demo` in Copilot Chat. To develop on the shared branch, use `git switch local` and open a pull request to `main` when ready.

## Run and test settings

`run.py` reads `runtime` in each [project record](../projects/leave-tracker/project.json). `run` and `test` are command argument lists, executed from the project's `app/` directory. A leading `python` uses the current interpreter. For Python, `run_requirements` and `test_requirements` select the pip files to check. Review these settings before running unfamiliar projects.

Only web apps with a separate `{port}` argument in `runtime.run` get a port. When implementation is submitted (or on first launch if missing), the toolkit saves the lowest free local TCP port starting at `8000` in `runtime.port`. It skips ports reserved by other projects even when they are stopped. At startup, a conflict prompts for a temporary alternative. Non-interactive runs use the alternative automatically. Neither changes the saved preference.

The launcher asks before installing missing packages. The test command runs each configured suite in a separate process. The examples also include manual cases under `app/manual-tests/` and Playwright API checks under `app/automation/`. Playwright is separate and can write records. Use a disposable instance if running it: `API_BASE_URL` selects the to-do server and `LEAVE_BASE_URL` selects the leave server.

## View local data

After starting the apps, open the API docs for [tasks](http://127.0.0.1:8000/docs) or [leave](http://127.0.0.1:8001/docs). To read the local files directly, install the [SQLite CLI](https://www.sqlite.org/cli.html) and run from the repository root:

```bash
sqlite3 -readonly projects/todo-list/app/tasks.db "SELECT id, title, description, completed, priority FROM tasks;"
sqlite3 -readonly projects/leave-tracker/app/leave.db "SELECT id, employee_name, leave_type, start_date, end_date, status FROM leave_requests;"
```

For tasks, `completed` is `0` for open or `1` for done. Git does not copy the databases between laptops.
