# Agentic SDLC

Run an example with Python or [build a new app with GitHub Copilot](#build-an-app-in-copilot-chat). For a file-by-file explanation, see the [framework guide](docs/FRAMEWORK_EXPLANATION.md).

## Open the project

Install [Python](https://www.python.org/downloads/) (3.11 recommended). Already cloned? Open a terminal in the folder containing this README. Otherwise, install [Git](https://git-scm.com/downloads) and run:

```bash
git clone https://github.com/SubhashiniParvathini/agentic-sdlc-toolkit.git
cd agentic-sdlc-toolkit
```

## Run an app or check progress

Choose one command from the repository root. You don't need Copilot. If prompted, enter `y` to install missing packages.

| Task | Windows (PowerShell) | Mac (Terminal) |
|---|---|---|
| Check Python | `py -3 --version` | `python3 --version` |
| Show project progress | `py -3 run.py status` | `python3 run.py status` |
| Check one project | `py -3 run.py status leave-tracker` | `python3 run.py status leave-tracker` |
| Start [To-do list](http://127.0.0.1:8000/) | `py -3 run.py todo-list` | `python3 run.py todo-list` |
| Start [Leave tracker](http://127.0.0.1:8001/) | `py -3 run.py leave-tracker` | `python3 run.py leave-tracker` |
| Test all configured apps | `py -3 run.py test` | `python3 run.py test` |
| Test one app | `py -3 run.py test leave-tracker` | `python3 run.py test leave-tracker` |

**Open the URL printed in the terminal.** If the usual port is busy, press **Enter** to use a temporary one. Keep the terminal open, use a second terminal for another app, and press **Ctrl+C** to stop.

For another project, use its folder name under `projects/` in place of `leave-tracker`.

If Windows can't find `py`, try `python` in place of `py -3`. If package installation is blocked, use the [optional virtual environment](docs/FRAMEWORK_EXPLANATION.md#optional-virtual-environment).

## Build an app in Copilot Chat

Open the repository in VS Code. In **GitHub Copilot Chat**, select **[SDLC Orchestrator](.github/agents/sdlc-orchestrator.agent.md)**. Send these prompts in chat, not the terminal.

**New project:** Use the sample [my-requirement.md](my-requirement.md) or supply your own Markdown file. Choose a unique project name.

```text
/start-sdlc Leave Tracker Demo using my-requirement.md
```

This creates `projects/leave-tracker-demo/` and starts phase 1. Review each result and reply `approve`, `revise` followed by your feedback, or `reject`. The guided workflow pauses after planning.

**Existing project:**

- `/status` — show all projects without changing them.
- `/status leave-tracker` — check one project and see what to do next.
- `/resume-sdlc leave-tracker` — continue from saved progress.

[All eight phase prompts](docs/FRAMEWORK_EXPLANATION.md#run-one-phase-at-a-time) · [Framework tests](docs/FRAMEWORK_EXPLANATION.md#what-the-tests-cover) · [Git workflow](docs/FRAMEWORK_EXPLANATION.md#work-on-local-and-publish-through-main)
