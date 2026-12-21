---
description: Run one SDLC phase for an existing project and stop for approval.
agent: 'SDLC Orchestrator'
argument-hint: '<project-id> <phase-number>'
---

Use the supplied project ID and phase number in **single-phase mode**. Ask for missing arguments. Do not create a project.

Follow the [orchestrator](../agents/sdlc-orchestrator.agent.md). Only run the requested phase if it is the current unapproved phase in the validated checkpoint. Otherwise explain which phase is available and stop without writing.

Stop after this phase. A later explicit approval records the decision but does not start another phase.
