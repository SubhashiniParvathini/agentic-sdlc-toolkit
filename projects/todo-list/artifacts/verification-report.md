# Verification Report — To-do list

## Verification scope
- Existing CRUD regression behavior.
- Default priority behavior.
- Supported priority update.
- Unsupported priority validation.
- Missing task behavior.
- Manual/Gherkin test design.

## Automated test command
```bash
python -m pytest -q
```

Run that from the repository root.

## Result
Latest local run: **4 passed**. Covered cases are task create/read/update/delete, priority default and update, invalid priority 422, missing task 404, and the task home page.

## Automation source
Playwright source is in `projects/todo-list/app/automation/priority.spec.ts`. This phase delivers that source. Running Playwright is separate from these API tests.

## Manual cases
See `projects/todo-list/app/manual-tests/manual-test-cases.md` (MT-001 through MT-007).
