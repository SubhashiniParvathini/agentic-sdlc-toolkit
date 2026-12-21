# Implementation Plan — To-do list

| Order | Task | Files | Depends on | Done when |
|---:|---|---|---|---|
| 1 | Add priority column and idempotent migration | `projects/todo-list/app/app.py` | Approved design | New and existing SQLite files have priority |
| 2 | Add request models and response mapping | `projects/todo-list/app/app.py` | 1 | Supported values validate; response includes priority |
| 3 | Add create/update endpoint behavior | `projects/todo-list/app/app.py` | 2 | Default and explicit values persist |
| 4 | Add unit/API tests | `projects/todo-list/app/tests/test_api.py` | 1–3 | Positive, negative, 404 and regression tests pass |
| 5 | Add manual and Gherkin cases | `projects/todo-list/app/manual-tests/manual-test-cases.md` | Approved acceptance criteria | Cases trace to FR/AC |
| 6 | Generate Playwright automation source | `projects/todo-list/app/automation/` | 5 | Script is committed; execution is optional for the Copilot-track demo |
| 7 | Review diff and prepare PR evidence | `projects/todo-list/artifacts/` | 1–6 | Review findings and PR draft are available |
