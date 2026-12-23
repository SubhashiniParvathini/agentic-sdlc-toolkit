# How the toolkit works

Use the [README](../README.md) for cloning, starting apps, checking progress and using Copilot Chat. This guide explains the files behind those commands. Run terminal commands from the repository root.

**Running an app and developing it are separate.** Starting Leave tracker opens the existing app. Resuming Leave tracker in Copilot continues the saved development work. Starting the server never approves a phase.

## What each project saves

Each application has its own folder, such as [todo-list](../projects/todo-list/) or [leave-tracker](../projects/leave-tracker/). Its folder name is the project ID. Both examples use the same layout:

- **`intake/requirement.md`** — the current request. A later change updates this file and keeps the previous wording in `intake/backup/`. You can reuse the sample [my-requirement.md](../my-requirement.md) for another app.
- **`project.json`** — how to run the app: its ID, paths, approved technology choices, commands and any assigned port. New projects start without a selected technology stack.
- **`state.json`** — where development stopped: current and last completed phases, names, attempts, approvals, rejections, reports and event history. Before the first approval, the last completed phase is `0` with no name.
- **`artifacts/`** — the [reports for each phase](#run-one-phase-at-a-time). `clarification-log.md` records questions and answers when needed. Later reports appear as work progresses.
- **`app/`** — the [application files](#inside-the-example-apps), separate from the reports.

## How the framework manages progress

- [orchestrator/workflow.json](../orchestrator/workflow.json) defines the phase order, names, agents, report filenames, approval rules and attempt limit.
- [scripts/new_project.py](../scripts/new_project.py) creates the folders, copies the requirement and initializes the two JSON files. It refuses to overwrite a project.
- [scripts/checkpoint.py](../scripts/checkpoint.py) checks the project against the workflow and records phase starts, submissions and decisions. The orchestrator calls it; you don't need to edit `state.json`.

An approval unlocks the next phase. A revision uses another attempt, up to three attempts total per phase. At the limit, a further revision needs human review. Rejection stops the workflow. A requirement change after work has started stays on the same project. See [When the requirement changes](#when-the-requirement-changes).

After an interruption, resume the existing project. Work in progress continues on the same attempt. A submitted report waits for your decision. If the reports and checkpoint disagree, resolve the mismatch before continuing; a file alone does not prove approval.

### When the requirement changes

`revise` reworks only the phase that is waiting for approval. A new requirement uses the same project. The phrases and commands are in the [README](../README.md#start-or-change-a-project).

`intake/requirement.md` becomes the new wording. The previous wording and the previous phase reports are saved together in `intake/backup/001/`. The change leaves phase 1 ready, and the start command begins it. The application in `app/` stays, including its saved port. You approve the reopened phases the same way as the first pass.

This works while a project is in progress, paused, rejected, escalated, or already complete. Before phase 1 has started, edit `intake/requirement.md` directly.

`--from 5` keeps phases 1–4 approved when those reports still match the new request. Later phases run again.

## Create a workspace

The [README create row](../README.md#start-or-change-a-project) makes the folder. The chat phrase also starts phase 1. The terminal command only creates the folder and leaves phase 1 ready, so you can start that phase yourself. The script refuses a name that already exists.

## Run one phase at a time

The [SDLC Orchestrator](../.github/agents/sdlc-orchestrator.agent.md) checks the saved progress, assigns one specialist and asks you to review the result. In [Copilot Chat](../README.md#build-an-app-in-copilot-chat), send **only the current unapproved phase**. Replace `leave-tracker-demo` with your project ID. In this mode, approval saves progress and stops until you send the next prompt.

| Copilot Chat prompt | Specialist and responsibility | File to review in `artifacts/` |
|---|---|---|
| `/run-phase leave-tracker-demo 1` | [Requirements](../.github/agents/requirements.agent.md) clarifies the request and defines testable acceptance criteria. | `requirements.md` |
| `/run-phase leave-tracker-demo 2` | [Architecture](../.github/agents/architecture.agent.md) proposes the technology, components and data design. | `architecture.md` |
| `/run-phase leave-tracker-demo 3` | [Design Review](../.github/agents/design-review.agent.md) identifies risks and gaps before coding. | `design-review.md` |
| `/run-phase leave-tracker-demo 4` | [Planning](../.github/agents/planning.agent.md) orders tasks and defines how to check each one. | `impl-plan.md` |
| `/run-phase leave-tracker-demo 5` | [Implementation](../.github/agents/implementation.agent.md) writes code and tests, then records actual results. | `implementation-report.md` |
| `/run-phase leave-tracker-demo 6` | [Code Review](../.github/agents/code-review.agent.md) compares the changes with the approved requirements and design. | `code-review.md` |
| `/run-phase leave-tracker-demo 7` | [Verification](../.github/agents/verification.agent.md) maps acceptance criteria to manual cases and automation. | `verification-report.md` |
| `/run-phase leave-tracker-demo 8` | [PR](../.github/agents/pr.agent.md) drafts a pull request with test evidence and limitations. Approving it opens the pull request. | `pr-description.md` |

## Where Copilot gets its instructions

The files in [.github/prompts/](../.github/prompts/) connect chat shortcuts to the orchestrator. `start-sdlc.prompt.md` creates a project, `resume-sdlc.prompt.md` reopens one, `change-requirement.prompt.md` records a requirement change, `status.prompt.md` only reads progress, and `run-phase.prompt.md` selects single-phase mode.

### Skills

Agents define **who does the work**. Each folder in [.github/skills/](../.github/skills/) contains a `SKILL.md` checklist for **how to do it**. These are instructions, not programs to run.

- `application-discovery` — identify existing behavior, users and technology constraints.
- `requirements` — turn requests into measurable criteria and record open questions.
- `architecture-design` — choose a design that fits the problem and preserves existing data.
- `implementation-quality` — check input validation, error handling and focused tests.
- `code-review` — report problems with evidence, severity and a suggested fix.
- `test-design` — cover normal use, invalid inputs, boundaries and regressions.
- `delivery-readiness` — check approvals, test evidence and known limitations before delivery.

### Shared rules

- [.github/copilot-instructions.md](../.github/copilot-instructions.md) sets repository-wide boundaries for Copilot, including human approval and project isolation.
- [.github/instructions/project.instructions.md](../.github/instructions/project.instructions.md) keeps work in the correct project and follows its approved technology choices.
- [.github/instructions/artifacts.instructions.md](../.github/instructions/artifacts.instructions.md) defines report details such as status, approver and links between requirements and tests.
- [.github/instructions/python.instructions.md](../.github/instructions/python.instructions.md) sets coding and testing conventions for Python files only.
- [.cursor/rules/framework-standards.mdc](../.cursor/rules/framework-standards.mdc) guides Cursor when maintaining checkpoints, port assignments and existing project history.
- [.cursor/rules/plain-commands.mdc](../.cursor/rules/plain-commands.mdc) runs the phrase mapped in `commands.json` when you ask in chat.
- [.github/pull_request_template.md](../.github/pull_request_template.md) provides GitHub's standard change summary, test evidence and reviewer checklist.

## Inside the example apps

These files are relative to each project's `app/` folder. Other technology choices may use a different layout.

- `app.py` — FastAPI backend that validates requests, applies business rules and reads or writes SQLite data.
- `static/index.html` — the page, styling and JavaScript that calls the backend.
- `requirements.txt` — packages needed to run the app: FastAPI and the Uvicorn web server.
- `requirements-dev.txt` — includes the runtime packages plus pytest and HTTPX for API tests.
- `tests/`, `manual-tests/` and `automation/` — [three ways to check the app](#what-the-tests-cover).

### Why there is one launcher

The [README](../README.md#run-an-app-or-check-progress) lists the phrases. [run.py](../run.py) runs them for any project. It reads `runtime` from [project.json](../projects/leave-tracker/project.json), checks the relevant dependencies and asks before installing missing ones. Review these settings before running an unfamiliar project.

`runtime.run` and `runtime.test` are lists of arguments executed from `app/`. A leading `python` uses the interpreter that started the launcher. `run_requirements` and `test_requirements` identify the respective pip files.

[scripts/ports.py](../scripts/ports.py) assigns a port only when `runtime.run` has a separate `{port}` argument. At implementation submission, or first launch if needed, it saves the lowest free port from `8000` in `runtime.port`. It skips busy ports and those reserved by stopped projects. With the two examples reserving `8000` and `8001`, the next web app gets `8002` if free.

A startup conflict never changes the saved port. Non-interactive launches automatically use a temporary alternative. `projects/.port-allocation.lock` prevents two projects from claiming the same port at once.

### Optional virtual environment

Use this if you want isolated packages or see `externally-managed-environment`. Create `.venv` once, then activate it in each new terminal.

| Terminal | Create once | Activate |
|---|---|---|
| Mac | `python3 -m venv .venv` | `source .venv/bin/activate` |
| Windows PowerShell | `py -3 -m venv .venv` | `.\.venv\Scripts\Activate.ps1` |

While active, use `python` instead of `python3` or `py -3` in the commands. Run `deactivate` to leave the environment.

## What the tests cover

The [README test commands](../README.md#run-an-app-or-check-progress) run each configured app's test command in a separate process. The examples use `app/tests/test_api.py` with temporary databases to check tasks and priorities or leave requests and decisions.

[tests/test_toolkit.py](../tests/test_toolkit.py) checks the framework itself in temporary projects: creation, approvals, retries, resume, dependency checks and port conflicts.

**Why [pytest.ini](../pytest.ini)?** Both examples have a file called `test_api.py`. Pytest's `importlib` mode keeps them distinct when testing the whole repository. `pythonpath = .` makes the root modules available to tests. Pytest reads this file automatically.

Run the README's all-app test command first and accept any missing test packages. Then choose the scope:

| Scope | Windows (PowerShell) | Mac (Terminal) |
|---|---|---|
| Framework only | `py -3 -m pytest -q tests/test_toolkit.py` | `python3 -m pytest -q tests/test_toolkit.py` |
| Framework and both examples | `py -3 -m pytest -q` | `python3 -m pytest -q` |

Two checks are separate from these Python tests:

- `app/manual-tests/manual-test-cases.md` contains steps, expected results and Gherkin scenarios for a person to follow.
- `app/automation/priority.spec.ts` (To-do list) and `app/automation/leave.spec.ts` (Leave tracker) are Playwright API checks. They can write records. If explicitly running them, target a disposable server with `API_BASE_URL` or `LEAVE_BASE_URL`, respectively.

## View local data

Append `/docs` to the running app's URL to explore its API. To inspect the default SQLite files directly, start each app once, install the [SQLite CLI](https://www.sqlite.org/cli.html) and run:

```bash
sqlite3 -readonly projects/todo-list/app/tasks.db "SELECT id, title, description, completed, priority FROM tasks;"
sqlite3 -readonly projects/leave-tracker/app/leave.db "SELECT id, employee_name, leave_type, start_date, end_date, status FROM leave_requests;"
```

For tasks, `completed` is `0` for open or `1` for done. `TASK_DB_PATH` and `LEAVE_DB_PATH` can override these default file locations.

[.gitignore](../.gitignore) excludes the default databases, `.env`, `.venv/`, Python caches, the port lock and generated test reports. A fresh clone gets committed development progress, not the tasks or leave requests entered on another laptop.

## Work on local and publish through main

For development, use the shared branch named `local`. For running a fresh clone, you can stay on `main`. Check that your working tree is clean before switching branches.

```bash
git status
git switch local
git pull --ff-only
```

Make your changes and run the relevant tests. When ready to publish, stage only the files you intend to share. Replace the example path and message below with your own:

```bash
git add -- README.md
git diff --cached
git commit -m "Clarify setup instructions"
git push origin local
```

On GitHub, [compare `local` into `main`](https://github.com/SubhashiniParvathini/agentic-sdlc-toolkit/compare/main...local). Review the diff, create the pull request and merge after approval. Keep `local` for future work.

After a merge, update your laptop's copy of `main`:

```bash
git switch main
git pull --ff-only
```

If Git can't fast-forward, stop and review the differing commits before proceeding. To resume work on another laptop, first pull the branch containing the saved project files.
