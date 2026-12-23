# Shared Copilot instructions — Agentic SDLC

- Every application is a folder under `projects/<id>/`. The folder name comes from the requirement name. `projects/todo-list/` is one finished example, not the default target.
- For existing projects resolve the active `project_id` and read `projects/<id>/project.json` first. For new projects use the orchestrator's generator.
- Keep that requirement's write-ups in `projects/<id>/artifacts/` and its application in `projects/<id>/app/`. Do not mix two projects.
- The requirement defines the domain. Reusable role skills define process and quality practices; they must not hard-code entities, endpoints, UI, language, framework or database.
- Do not assume a technology stack. Discover it from the requirement/repository. If unspecified, propose a proportionate stack and obtain human approval before implementation.
- Read only relevant source files and required upstream artifacts. Avoid dumping whole repositories or databases into context.
- Follow `orchestrator/workflow.json` for phase order and limits. The orchestrator records starts, submissions and explicit decisions via `scripts/checkpoint.py`. Resume from `state.json`, not chat history.
- A requirement change after work has started stays in the same project. Record it with `scripts/checkpoint.py <id> change`. The current wording is `intake/requirement.md`. The previous wording is kept in `intake/backup/`.
- Plain requests to show progress, start an app, run tests, or change a requirement are mapped in `commands.json`. Run the matching command. Ask only for a missing project, file, or reason.
- Stop after each phase for human approval. Never self-retry or skip the configured handoff.
- Clearly label facts, assumptions, recommendations and open questions. Preserve requirement traceability.
- Never claim an integration, build, test, commit, PR or deployment succeeded without actual tool evidence.
- No external write, commit, push, PR, merge, publish or deployment without explicit approval.
