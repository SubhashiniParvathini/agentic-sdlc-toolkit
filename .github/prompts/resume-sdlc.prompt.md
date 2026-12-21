Resume the Agentic SDLC workflow for project [PROJECT_ID].

Read `projects/[PROJECT_ID]/project.json`, `projects/[PROJECT_ID]/state.json`, its intake requirement, all approved artifacts, and the current application workspace. Verify checkpoint/artifact consistency. Continue from the next unapproved phase only. Do not rely on chat history or rerun completed phases without a justified reset. Enforce the 3-attempt cap and human approval after every phase. Do not perform external writes without explicit approval.
