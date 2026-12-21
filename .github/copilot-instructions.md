# Shared Copilot instructions — Agentic SDLC Factory

- Every application is a folder under `projects/<id>/`. The folder name comes from the requirement name. `projects/todo-list/` is one finished example, not the default target.
- Resolve the active `project_id` from the user's request and read `projects/<id>/project.json` first.
- Keep that requirement's write-ups in `projects/<id>/artifacts/` and its application in `projects/<id>/app/`. Do not mix two projects.
- The requirement defines the domain. Reusable role skills define process and quality practices; they must not hard-code entities, endpoints, UI, language, framework or database.
- Do not assume a technology stack. Discover it from the requirement/repository. If unspecified, propose a proportionate stack and obtain human approval before implementation.
- Read only relevant source files and required upstream artifacts. Avoid dumping whole repositories or databases into context.
- Save durable Markdown artifacts and update the JSON checkpoint after each phase. The checkpoint, not chat history, is the source of resume state.
- Stop after each phase for human approval. Maximum 3 attempts per phase. No unbounded self-retry.
- Clearly label facts, assumptions, recommendations and open questions. Preserve requirement traceability.
- Never claim an integration, build, test, commit, PR or deployment succeeded without actual tool evidence.
- No external write, commit, push, PR, merge, publish or deployment without explicit approval.
