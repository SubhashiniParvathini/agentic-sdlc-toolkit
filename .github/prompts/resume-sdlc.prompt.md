---
description: Continue an existing project from its saved checkpoint.
agent: 'SDLC Orchestrator'
argument-hint: '<project-id>'
---

Resume the given project ID in guided mode using the [orchestrator](../agents/sdlc-orchestrator.agent.md). Never create a project here. If no ID was supplied, list projects with `run.py status` and ask which to resume.

Check saved progress first. A resume request is not approval and it is not a requirement change. Continue an interrupted attempt, show an outstanding decision, or start the next ready phase as appropriate. Do not replay approved phases. A new requirement uses `/change-requirement`.
