# PR: Add task priority to the Task API

## Summary
Adds a controlled priority attribute to tasks so users can distinguish low-, medium-, and high-priority work. Existing tasks default to medium, preserving compatibility with existing records and clients.

## Changes Made
- Add priority validation and persistence to the FastAPI Task API.
- Add an idempotent SQLite migration for existing databases.
- Add a dedicated priority update endpoint.
- Add automated API tests and manual/Gherkin test cases.
- Add a task page at `/` so the API can be used in a browser.

## Test Evidence
From the repository root, `python -m pytest -q`.

## Known Limitations
- No priority sorting or priority-change history.
- This description is the pull-request text. Opening it on GitHub is a separate step.

## Reviewer Checklist
- [ ] Confirm requirement/acceptance-criteria traceability.
- [ ] Inspect migration behavior with an existing SQLite database.
- [ ] Verify invalid priority returns 422 and missing task returns 404.
- [ ] Run automated tests.
- [ ] Confirm no secrets or credentials are committed.
- [ ] Approve before merge.
