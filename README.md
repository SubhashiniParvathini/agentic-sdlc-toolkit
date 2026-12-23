# Agentic SDLC

Run an example from the terminal, or [build an app in chat](#build-an-app-in-copilot-chat). For a file-by-file explanation, see the [framework guide](docs/FRAMEWORK_EXPLANATION.md).

## Open the project

Install [Python](https://www.python.org/downloads/) (3.11 recommended). Check it with `python3 --version` on Mac or `py -3 --version` on Windows. Already cloned? Open a terminal in the folder containing this README. Otherwise, install [Git](https://git-scm.com/downloads) and run:

```bash
git clone https://github.com/SubhashiniParvathini/agentic-sdlc-toolkit.git
cd agentic-sdlc-toolkit
```

## Run an app or check progress

Say the phrase in Cursor or Copilot Chat, or run the command from the repository root. The phrases are mapped in [commands.json](commands.json), in the same role as `scripts` in a Node `package.json`.

"Leave tracker" means the `leave-tracker` folder. "To-do list" means `todo-list`. For another app, use its folder name under `projects/`.

| Task | You can say | What happens | Windows (PowerShell) | Mac (Terminal) |
|---|---|---|---|---|
| Show progress | Show progress | Status of every project | `py -3 run.py status` | `python3 run.py status` |
| Check one project | Check the leave tracker | Status of that project | `py -3 run.py status leave-tracker` | `python3 run.py status leave-tracker` |
| Start the to-do list | Start the to-do list | Opens the app | `py -3 run.py todo-list` | `python3 run.py todo-list` |
| Start the leave tracker | Start the leave tracker | Opens the app | `py -3 run.py leave-tracker` | `python3 run.py leave-tracker` |
| Test everything | Test everything | Runs every configured app | `py -3 run.py test` | `python3 run.py test` |
| Test one app | Test the leave tracker | Runs that app's tests | `py -3 run.py test leave-tracker` | `python3 run.py test leave-tracker` |

**Open the URL printed in the terminal.** The to-do list is [http://127.0.0.1:8000/](http://127.0.0.1:8000/) and the leave tracker is [http://127.0.0.1:8001/](http://127.0.0.1:8001/). If the usual port is busy, press **Enter** to use a temporary one. Keep the terminal open, use a second terminal for another app, and press **Ctrl+C** to stop.

If prompted, enter `y` to install missing packages. If Windows can't find `py`, try `python` in place of `py -3`. If package installation is blocked, use the [optional virtual environment](docs/FRAMEWORK_EXPLANATION.md#optional-virtual-environment).

### Start or change a project

Edit [my-requirement.md](my-requirement.md) first. Replace the filename, the reason, the phase number, and `leave-tracker` when the project is different.

| Task | You can say | What happens | Windows (PowerShell) | Mac (Terminal) |
|---|---|---|---|---|
| Create a new project | /start-sdlc Leave Tracker Demo using my-requirement.md | Creates `projects/leave-tracker-demo/` and starts phase 1 | `py -3 scripts/new_project.py --name "Leave Tracker Demo" --requirement my-requirement.md` | `python3 scripts/new_project.py --name "Leave Tracker Demo" --requirement my-requirement.md` |
| Start phase 1 | /resume-sdlc leave-tracker | Starts phase 1 when it is ready | `py -3 scripts/checkpoint.py leave-tracker 1 start` | `python3 scripts/checkpoint.py leave-tracker 1 start` |
| Approve the waiting phase | approve | Approves the phase that is awaiting approval. The command shows phase 1; use the phase number from status. | `py -3 scripts/checkpoint.py leave-tracker 1 approve` | `python3 scripts/checkpoint.py leave-tracker 1 approve` |
| Reopen from phase 1 | Change the leave tracker requirement using my-requirement.md. Add half-day leave. | Saves the previous wording in `intake/backup/` and reopens phase 1 | `py -3 scripts/checkpoint.py leave-tracker change --requirement my-requirement.md --reason "Add half-day leave"` | `python3 scripts/checkpoint.py leave-tracker change --requirement my-requirement.md --reason "Add half-day leave"` |
| Keep phases 1–4 approved | Change the leave tracker requirement using my-requirement.md from phase 5. Add half-day leave. | Keeps phases 1–4 approved | `py -3 scripts/checkpoint.py leave-tracker change --requirement my-requirement.md --reason "Add half-day leave" --from 5` | `python3 scripts/checkpoint.py leave-tracker change --requirement my-requirement.md --reason "Add half-day leave" --from 5` |

The terminal create command leaves phase 1 ready. Run the start row next with that project's folder name. A requirement change does the same for the existing project: the new wording is in `intake/requirement.md`, and the start row begins phase 1.

## Build an app in Copilot Chat

Open the repository in VS Code. In **GitHub Copilot Chat**, select **[SDLC Orchestrator](.github/agents/sdlc-orchestrator.agent.md)** and say a phrase from the tables above.

Review each result and reply `approve`, `revise` followed by your feedback, or `reject`. The guided workflow pauses after planning. Approving the last phase opens the pull request into `main`.

[All eight phase prompts](docs/FRAMEWORK_EXPLANATION.md#run-one-phase-at-a-time) · [Framework tests](docs/FRAMEWORK_EXPLANATION.md#what-the-tests-cover) · [Git workflow](docs/FRAMEWORK_EXPLANATION.md#work-on-local-and-publish-through-main)
