# Code review — leave-tracker

- **Project:** leave-tracker
- **Sources:** approved requirements, architecture, design review, implementation plan, and `projects/leave-tracker/app/`
- **Date:** 2026-12-23
- **Status:** approved
- **Approver:** human, 2026-12-22
- **Review decision:** No blocking finding. The implementation matches the approved design.

## Scope

Reviewed `app/app.py`, `app/static/index.html`, `app/tests/test_api.py`, `app/manual-tests/manual-test-cases.md`, and `app/automation/leave.spec.ts`. No code was changed. `projects/todo-list/` was not part of this review.

`python3 run.py test leave-tracker` from the repository root: `11 passed, 1 warning in 0.53s`. The warning is `StarletteDeprecationWarning` from FastAPI's test client.

## Check against the approved design

| Area | Evidence | Result |
|---|---|---|
| Local SQLite table and pending start status | `app.py` lines 40–48 and 91–95 | Pass |
| Blank name, leave type, date order, reason length | `app.py` lines 53–58 and 84–88 | Pass |
| Approve, reject, and delete only while pending; missing id is not found | `app.py` lines 108–147 | Pass. DR-01 is implemented |
| No login | No account or password code | Pass. DR-02 stays accepted |
| One page, separate form and list, filters, pending-only actions | `static/index.html` | Pass |
| User text is not written as HTML | `static/index.html` lines 281–293 use `textContent` | Pass |
| Parameterized SQL | `app.py` lines 74, 91–96, 115–117, and 144 | Pass |

## Findings

| ID | Severity | Evidence | Impact | Recommendation | Status |
|---|---|---|---|---|---|
| CR-01 | Low | `app/automation/leave.spec.ts` creates requests on the configured server and does not delete them | Running that file against the saved database would leave extra rows | Point it at a disposable database, or delete the rows it creates. It is not part of `python3 run.py test leave-tracker` | Non-blocking |
| CR-02 | Low | API tests cover AC-01 through AC-03 and AC-06 through AC-09. Filter behavior for AC-04 and AC-05 lives in the page | A page-only filter regression would not fail the default test command | Keep the manual cases. Add a browser check later if this page keeps changing | Non-blocking |

No high or medium findings.

## Blocking findings

None.

## Assumptions

The approved single-user design still applies. Open access to the local page is intentional.

## Unresolved questions

None. Fixes are not required before approval. Any later code change needs another review.
