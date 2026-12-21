# Agentic SDLC

Run an example locally or [build a new app from a requirement](#3-create-a-new-app).

## 1. Open the project

Install [Python](https://www.python.org/downloads/) (3.11 recommended). Already cloned? Open a terminal in the folder containing this README. Otherwise, install [Git](https://git-scm.com/downloads) and run:

```bash
git clone https://github.com/SubhashiniParvathini/agentic-sdlc-toolkit.git
cd agentic-sdlc-toolkit
```

## 2. Run an example

Run **one command** from the repository root. If prompted, enter `y` to install missing dependencies. No Copilot or virtual environment is required by the toolkit.

| App | Windows (PowerShell) | Mac (Terminal) | Open |
|---|---|---|---|
| To-do list | `py -3 run.py todo-list` | `python3 run.py todo-list` | [Port 8000](http://127.0.0.1:8000/) |
| Leave tracker | `py -3 run.py leave-tracker` | `python3 run.py leave-tracker` | [Port 8001](http://127.0.0.1:8001/) |

Keep the terminal open. Use a second terminal for the other app. Press **Ctrl+C** to stop. Each laptop starts with its own empty SQLite databases.

**Ports are automatic.** New web apps get `8002`, `8003`, and so on, skipping busy ports and those saved by other projects. If a saved port is busy, press **Enter** to accept a temporary port. Open the URL printed in the terminal.

<details>
<summary>Python command not found or installation blocked?</summary>

- **Windows:** If `py` isn't available, try `python --version`. If it shows Python 3, replace `py -3` with `python`.
- **Mac:** If `pip` reports `externally-managed-environment`, run `python3 -m venv .venv` once. Run `source .venv/bin/activate` in each terminal before using the Mac commands.

</details>

## 3. Create a new app

Write your requirement in a Markdown file or use [my-requirement.md](my-requirement.md). Open this repository in VS Code. In **GitHub Copilot Chat**, select **[SDLC Orchestrator](.github/agents/sdlc-orchestrator.agent.md)** and send:

```text
/start-sdlc Leave Tracker Demo using my-requirement.md
```

This creates `projects/leave-tracker-demo/`, copies the requirement and starts phase 1. Use a unique name for each new app.

## 4. Review, resume or check progress

Reply **approve**, **reject** or **revise** followed by your feedback. Guided runs pause after planning so you can continue here or in a new chat.

- `/status` — show all projects without changing them.
- `/status leave-tracker` — check one project and see what to do next.
- `/resume-sdlc leave-tracker` — continue from saved progress.

<details>
<summary>Prefer to run one phase at a time? Show all eight prompts.</summary>

Instead of the guided run, paste **one** [phase prompt](.github/prompts/run-phase.prompt.md) into **Copilot Chat**, not the terminal. Replace `leave-tracker-demo` with your folder name under `projects/`.

| Phase | Copilot Chat prompt | What to review in `artifacts/` |
|---|---|---|
| 1. Requirements | `/run-phase leave-tracker-demo 1` | Testable requirements in `requirements.md` |
| 2. Architecture | `/run-phase leave-tracker-demo 2` | Technology and structure in `architecture.md` |
| 3. Design review | `/run-phase leave-tracker-demo 3` | Design findings in `design-review.md` |
| 4. Planning | `/run-phase leave-tracker-demo 4` | Implementation tasks in `impl-plan.md` |
| 5. Implementation | `/run-phase leave-tracker-demo 5` | Code and test summary in `implementation-report.md` |
| 6. Code review | `/run-phase leave-tracker-demo 6` | Code findings in `code-review.md` |
| 7. Verification | `/run-phase leave-tracker-demo 7` | Manual cases and automation coverage in `verification-report.md` |
| 8. Pull request | `/run-phase leave-tracker-demo 8` | Local PR draft in `pr-description.md` |

In this mode, **approve** saves progress and stops. Send the next prompt when ready. You cannot skip approvals.

</details>

## 5. Run tests

| Terminal | All configured apps | One app |
|---|---|---|
| Windows | `py -3 run.py test` | `py -3 run.py test leave-tracker` |
| Mac | `python3 run.py test` | `python3 run.py test leave-tracker` |

These commands run each app's tests separately, not Playwright. Replace `test` with `status` to see progress without Copilot.

[Framework guide: manual setup, local data and how the agents work](docs/FRAMEWORK_EXPLANATION.md)
