# PR: Make the leave tracker page easier to scan

- **Project:** leave-tracker
- **Sources:** approved requirements, architecture, design review, implementation plan, implementation report, code review, and verification report
- **Date:** 2026-12-23
- **Status:** approved
- **Approver:** human, 2026-12-23
- **Branch:** `local`
- **Base:** `main`
- **Remote pull request:** opened from `local` into `main` when this phase is approved

The page rewrite and its reports are included. Approving this phase commits those files, pushes `local`, and opens the pull request.

## Summary

Replaces the leave tracker page so the request list is easier to scan and the page is visually different from the to-do list. The list comes first and the form sits below it. Stored requests, the API, and the SQLite file stay as they are.

## Changes Made

- Rewrite `projects/leave-tracker/app/static/index.html` as one column, with a white page, blue actions, sans-serif type, and rectangular controls.
- Show the employee name, leave type, dates, and status word on each row. Pending, approved, and rejected use blue, green, and red.
- Keep the existing count ids, the sentence `Nothing in this filter.`, and pending-only approve, reject, and delete.
- Update `projects/leave-tracker/app/manual-tests/manual-test-cases.md` so MT-010 matches the new layout, and add MT-012 and MT-013.
- Record the implementation, code review, and verification reports for this pass.

Files in this page change:

- `projects/leave-tracker/app/static/index.html`
- `projects/leave-tracker/app/manual-tests/manual-test-cases.md`
- `projects/leave-tracker/artifacts/implementation-report.md`
- `projects/leave-tracker/artifacts/code-review.md`
- `projects/leave-tracker/artifacts/verification-report.md`
- `projects/leave-tracker/artifacts/pr-description.md`
- `projects/leave-tracker/state.json`

Unchanged by this page change:

- `projects/leave-tracker/app/app.py`
- `projects/leave-tracker/app/leave.db`
- `projects/leave-tracker/project.json` port `8001`
- `projects/todo-list/`

## Test Evidence

- Unit tests: from the repository root, `python3 run.py test leave-tracker`. Result: `12 passed, 1 warning in 0.50s`. The warning is `StarletteDeprecationWarning` from FastAPI's test client.
- Manual test cases: MT-001 through MT-013 in `app/manual-tests/manual-test-cases.md`. The full manual list was not re-executed in verification.
- Automation scripts: `app/automation/leave.spec.ts` covers the API only. It was not executed.
- Execution evidence: during implementation, `http://127.0.0.1:8001/` showed a new pending row, the empty Rejected message, pending-only actions, and the list above the form at laptop and phone widths. The temporary row was deleted.

## Known Limitations

- AC-04, AC-05, AC-10, and AC-11 are checked by manual cases and by one look at the running page. They are not in the default pytest command.
- A saved reason is stored and returned by the API. On the page it is a tooltip on the dates, which code review accepted because the approved requirements do not require the reason in the row.
- There is no login. That is the approved single-user design.
- No database migration. Existing rows stay valid.

## Reviewer Checklist

- [x] Requirements and acceptance criteria are met
- [x] Architecture and design decisions are documented
- [x] Code review findings are resolved or explicitly accepted
- [x] Unit tests are adequate for the API behavior
- [x] Manual test cases are included
- [x] Automation scripts are included and marked as not executed
- [x] No secrets or credentials are committed
- [ ] Documentation outside this project is unchanged by the page rewrite

## Follow-up

This phase is approved. The pull request is opened from `local` into `main`. Merging it is a separate step.
