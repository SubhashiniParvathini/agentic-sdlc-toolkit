# Implementation report — leave-tracker

- **Project:** leave-tracker
- **Sources:** approved `artifacts/requirements.md`, `artifacts/architecture.md`, `artifacts/design-review.md`, and `artifacts/impl-plan.md`
- **Date:** 2026-12-23
- **Status:** approved
- **Approver:** human, 2026-12-23
- **Application folder:** `projects/leave-tracker/app/`

## What was delivered

The page presentation was replaced. The API, the SQLite table, and the rows already stored were left in place. No login was added. `projects/todo-list/` was not changed.

The list is the first region. The form is a separate region below it. That order stays on a phone and on a laptop. The page uses a system sans-serif, sentence-case labels, rectangular controls, a white background, near-black text, and blue actions. Each row shows the employee name, leave type, dates, and status word. Pending is blue, approved is green, and rejected is red.

## Files

- `projects/leave-tracker/app/static/index.html` — the replacement page. The count ids and the sentence `Nothing in this filter.` remain.
- `projects/leave-tracker/app/manual-tests/manual-test-cases.md` — MT-010 now expects the list above the form. MT-012 and MT-013 cover AC-10 and AC-11.
- `projects/leave-tracker/app/app.py` — unchanged.
- `projects/leave-tracker/app/leave.db` — unchanged schema. Existing rows remain.
- `projects/leave-tracker/app/automation/leave.spec.ts` — unchanged. It was not executed.
- `projects/leave-tracker/project.json` — run command and port `8001` unchanged.

## Checks

Command: `python3 run.py test leave-tracker`

Result: 12 passed.

On the running page at `http://127.0.0.1:8001/`:

- A new pending request showed the name, leave type, dates, and status, and the form cleared.
- The Rejected filter, with a count of 0, said `Nothing in this filter.`
- Approve, Reject, and delete were present on pending rows and absent on approved rows.
- At a phone width the filters and each request stack in one column, with the list still above the form.

The temporary request used for that check was deleted. Playwright source was not run.

## How to run

From the repository root: `python3 run.py leave-tracker` on Mac, or `py -3 run.py leave-tracker` on Windows. Open `http://127.0.0.1:8001/`.

## Unresolved questions

None that block this implementation.
