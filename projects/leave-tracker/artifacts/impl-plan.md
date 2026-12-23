# Implementation plan — leave-tracker

- **Project:** leave-tracker
- **Sources:** approved requirements, architecture, and design review
- **Date:** 2026-12-23
- **Status:** approved
- **Approver:** human, 2026-12-23
- **Code location:** `projects/leave-tracker/app/` only

No task is blocked. The API, the SQLite table, and `app/leave.db` stay as they are. Do not change `projects/todo-list/`.

| Order | Task | Files | Depends on | Done when |
|---:|---|---|---|---|
| 1 | Replace the page layout and palette | `projects/leave-tracker/app/static/index.html` | Approved plan | One column at every width. The list is the first region and the form is a separate region below it. System sans-serif, sentence-case labels, rectangular controls, white page, near-black text, blue actions. No serif display font, rounded cards, pill buttons, pale green page, or 320px form column. Each row shows employee name, leave type, start date, end date, and status. Pending, approved, and rejected use blue, green, and red with the status word visible. |
| 2 | Keep the behavior the current tests lock | `projects/leave-tracker/app/static/index.html` | 1 | The page still has `id="count-all"`, `id="count-pending"`, `id="count-approved"`, `id="count-rejected"`, and the sentence `Nothing in this filter.` Filters All, Pending, Approved, and Rejected each show their own count. Approve, Reject, and delete appear only for a pending request. A blank name, a reason over 100 characters, and an end date before the start date are refused with the messages the page already shows. |
| 3 | Update the manual case that describes the old layout | `projects/leave-tracker/app/manual-tests/manual-test-cases.md` | 1 | MT-010 expects the list first and the form below it on both a phone and a laptop, and expects the two pages to be distinguishable from the to-do list without reading the title. Add a case for AC-10 and AC-11. Leave the behavior cases MT-001 through MT-009 and MT-011 as they are. |
| 4 | Run the existing API tests | `projects/leave-tracker/app/tests/test_api.py` | 2 | `python3 run.py test leave-tracker` passes. No new API route or schema test is required. Automation source in `app/automation/leave.spec.ts` calls the API only, so it stays unchanged. |
| 5 | Record the run | `projects/leave-tracker/artifacts/implementation-report.md` | 1–4 | The report names the files changed and the command that starts the page. |

## Out of this change

- `projects/leave-tracker/app/app.py`
- `projects/leave-tracker/app/leave.db`
- `projects/leave-tracker/project.json` runtime and port 8001
- `projects/todo-list/`

## Acceptance checks

- AC-01 through AC-09 still pass through the existing API tests and manual cases.
- AC-10: the leave page is one column, white and blue, and is not the to-do list layout or palette.
- AC-11: name, leave type, dates, and status are visible on the row.
- DR-01: the four count ids and `Nothing in this filter.` remain.
- DR-02: the list stays above the form.
- DR-03: no login is added.

## Risks

- Rewriting `index.html` can drop a form field or a filter id. Task 2 and the existing home-page test catch that.
- Opening the existing `leave.db` with a changed table would reject stored rows. This plan does not change the table.

## How to run after implementation

From the repository root, run `python3 run.py leave-tracker` on Mac or `py -3 run.py leave-tracker` on Windows. Open `http://127.0.0.1:8001/`.
