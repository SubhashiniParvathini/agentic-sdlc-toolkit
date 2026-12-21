Run the reusable Agentic SDLC workflow for a new project or change.

Requirement source: [local file path]
Project name: [name]
Project ID: [unique id; optional]
Technology constraints/preferences: [optional]

Create `projects/<project-id>/` from the requirement name if it does not exist yet. Read its project record and requirement. Delegate the eight phases to the specialist agents. Keep code in `projects/<project-id>/app/`. Ask clarification questions, and obtain human approval after each phase. Save phase write-ups under `projects/<project-id>/artifacts/`. Pause after phase 4 and offer a fresh-context handoff. Do not make external changes without explicit approval.
