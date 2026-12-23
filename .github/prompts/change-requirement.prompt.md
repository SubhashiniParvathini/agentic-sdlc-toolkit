---
description: Record a requirement change for a project that has already started.
agent: 'SDLC Orchestrator'
argument-hint: '<project-id> using <requirement file>'
---

The project already exists. The text after `using` is the new requirement file. Ask for the project ID, the file, or the reason when any of them is missing. Do not create a project.

Follow the requirement-change steps in the [orchestrator](../agents/sdlc-orchestrator.agent.md). Pass the human's reason to the checkpoint. Reopen from phase 1 unless the human explicitly names an earlier phase that still stands. After the checkpoint succeeds, start the reopened phase and stop for clarification or approval.
