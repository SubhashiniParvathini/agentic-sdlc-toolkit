# Implementation Report — To-do list

## Change delivered
Added task priority to the FastAPI + SQLite sample application.

## Files changed
- `projects/todo-list/app/app.py`
  - Added allowed values `low`, `medium`, `high`.
  - Defaulted new tasks to `medium`.
  - Added an idempotent SQLite schema migration for existing databases.
  - Included priority in task responses.
  - Added `PATCH /tasks/{task_id}/priority`.
- `projects/todo-list/app/tests/test_api.py`
  - Added tests for default priority, valid update, invalid value and missing task.
- `projects/todo-list/app/manual-tests/manual-test-cases.md`
  - Added manual and Gherkin scenarios.

## Implementation notes
- Reused existing FastAPI, Pydantic and SQLite stack.
- Kept SQL parameterized.
- No third-party runtime dependency added.

## Verification status
Test results are recorded in `verification-report.md`. Do not infer success from this report alone; rerun `pytest -q` in the target environment when presenting live evidence.
