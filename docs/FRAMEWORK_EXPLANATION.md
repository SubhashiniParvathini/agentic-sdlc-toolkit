# How to explain this project

The agents are not tied to one application. You give a requirement and a name. The name becomes a folder under `projects/`. Everything for that application stays in that folder: the requirement, the eight agent write-ups, and the code.

`projects/todo-list/` is the one application already built. It is a to-do list. Priority can be low, medium, or high. Open it at http://127.0.0.1:8000/. Its tasks are stored in `projects/todo-list/app/tasks.db`.

## What you say

I put a requirement in a file and run one command. That command creates `projects/<name>/` and copies the requirement into `intake/requirement.md`. I then start the SDLC Orchestrator in Copilot and point it at that file. The eight agents read that requirement, not a fixed to-do list. They design the application from the requirement and write it in `projects/<name>/app/`. I approve each phase before the next one starts. A different requirement gets a different folder. The to-do list stays where it is.

## The command

From the repository root:

```bash
python scripts/new_project.py --name "Leave tracker" --requirement my-requirement.md
```

`Leave tracker` becomes the folder `projects/leave-tracker/`.

## What the agents do, in order

1. Requirements — turn the file into testable requirements.
2. Architecture — choose the structure for that requirement.
3. Design review — check that design.
4. Planning — break the work into tasks.
5. Implementation — write the application in `app/`.
6. Code review — review that code.
7. Verification — write manual tests and automation source.
8. Pull request — write the pull-request description.

The checkpoint for the to-do list, `projects/todo-list/state.json`, says those eight phases are finished for that requirement.
