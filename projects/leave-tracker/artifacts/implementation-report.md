# Implementation report — leave-tracker

- **Project:** leave-tracker
- **Sources:** approved `artifacts/requirements.md`, `artifacts/architecture.md`, `artifacts/design-review.md`, and `artifacts/impl-plan.md`
- **Date:** 2026-12-22
- **Status:** approved
- **Approver:** human, 2026-12-22
- **Application folder:** `projects/leave-tracker/app/`

## What was delivered

The interrupted implementation attempt already contained the page, API, SQLite file, API tests, manual cases, and Playwright source. This resume verified that work against the approved plan and recorded the results. No other project was changed.

The application is one FastAPI process. It serves `static/index.html` and stores rows in `app/leave.db`. There is no login.

## Files

- `projects/leave-tracker/app/app.py` — creates `leave_requests` on startup and serves create, list, approve, reject, and delete.
- `projects/leave-tracker/app/static/index.html` — one page with a separate form and list, status filters, and pending-only actions.
- `projects/leave-tracker/app/tests/test_api.py` — API tests for the acceptance criteria that the API owns.
- `projects/leave-tracker/app/manual-tests/manual-test-cases.md` — manual cases MT-001 through MT-010, traced to AC-01 through AC-09 and NFR-01.
- `projects/leave-tracker/app/automation/leave.spec.ts` — Playwright source. It was not executed.
- `projects/leave-tracker/app/requirements.txt` and `requirements-dev.txt` — runtime and test packages.
- `projects/leave-tracker/project.json` — already records the run and test commands and saved port `8001`.

## Commands and results

From the repository root:

```text
python3 run.py test leave-tracker
```

Result: `11 passed, 1 warning in 0.48s`. The warning is `StarletteDeprecationWarning` from FastAPI's test client. The tests passed.

```text
python3 run.py leave-tracker
```

Result: the page started at `http://127.0.0.1:8001/`. The saved port stayed `8001`.

On that page, with the three requests already stored:

- All showed 3, Pending 1, Approved 2, and Rejected 0. Each filter showed only its own requests.
- Rejected showed "Nothing in this filter."
- Approve, Reject, and delete appeared on the pending request only.
- A blank name showed "Employee name is required." and was not saved.
- An end date before the start date showed "End date cannot be before the start date." and was not saved.
- A valid request was stored as pending, appeared under Pending, and was deleted. The stored rows returned to the original three.
- At 1280px the form and list sit side by side and the four filters sit in one row. At 390px the form sits above the list and the filters wrap to two columns.
- Pending and approved use different colors. No rejected row was stored, so that color was not on screen. The page defines a separate rejected color.

## Traceability

| Requirement | Acceptance criteria | Evidence |
|---|---|---|
| REQ-01, REQ-02, REQ-05 | AC-01 | `test_ac01_valid_request_is_stored_as_pending`; page submit |
| REQ-01, REQ-03 | AC-02 | `test_ac02_blank_name_and_long_reason_are_not_saved`; page blank-name message |
| REQ-04 | AC-03 | `test_ac03_end_date_before_start_is_not_saved`; page date message |
| REQ-06, REQ-07 | AC-04 | Page filters and counts checked in the browser. Manual case MT-004 |
| REQ-08 | AC-05 | Rejected filter showed the empty message. Manual case MT-005 |
| REQ-09, REQ-11 | AC-06 | `test_ac06_approve_keeps_the_request` |
| REQ-10, REQ-11 | AC-07 | `test_ac07_reject_keeps_the_request` |
| REQ-12 | AC-08 | `test_ac08_delete_only_a_pending_request`; pending delete on the page |
| REQ-13 | AC-09 | `test_ac09_request_survives_a_new_client`; stored rows were listed after startup |
| DR-01 | — | `test_missing_or_decided_request_is_left_unchanged` returns 404 or 409 and leaves the row unchanged |
| DR-02 | — | No login was added |

## Assumptions

- One person uses the page on this machine. The employee name is text, not an account.
- Dates are calendar dates.

## Risks

- The page is available only while the Python process is running.
- `app/automation/leave.spec.ts` is source only. Running it is a later step and is not part of `python3 run.py test leave-tracker`.

## Unresolved questions

None.

## Follow-up

Review this report and approve, reject, or revise it. Code review is the next phase after approval.
