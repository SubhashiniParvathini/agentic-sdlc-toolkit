---
description: Show SDLC progress and the next action without changing anything.
agent: 'SDLC Orchestrator'
argument-hint: '[project-id]'
---

Read-only: run `python3 run.py status` from the repository root (`py -3 run.py status` on Windows). If given one project ID, append it as a single argument. Do not pass a path or shell fragment.

Report the current phase, approvals, attempt, next phase and action. If a check fails, explain the mismatch and stop. Do not start agents, update files or record decisions.
