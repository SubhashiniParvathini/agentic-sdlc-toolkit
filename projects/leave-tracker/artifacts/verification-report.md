# Verification report — leave-tracker

- **Project:** leave-tracker
- **Sources:** approved requirements, implementation report, code review, and `projects/leave-tracker/app/`
- **Date:** 2026-12-23
- **Status:** approved
- **Approver:** human, 2026-12-23
- **Application folder:** `projects/leave-tracker/app/`

## What was checked

The default test command was run again after the page change. Manual cases now include the new layout and the row contents. Playwright source was not executed.

## Command and result

From the repository root:

```text
python3 run.py test leave-tracker
```

Result: `12 passed, 1 warning in 0.50s`. The warning is `StarletteDeprecationWarning` from FastAPI's test client. The tests passed.

`test_home_page_serves_leave_ui` still finds the four count ids and the sentence `Nothing in this filter.`

## Automation source

`projects/leave-tracker/app/automation/leave.spec.ts` remains Playwright source for the API rules. It does not check the page layout. It was not executed.

## Manual cases

`projects/leave-tracker/app/manual-tests/manual-test-cases.md` holds MT-001 through MT-013 and the Gherkin scenarios. These cases were not re-executed as a full manual pass in this phase.

During implementation, the page at `http://127.0.0.1:8001/` showed a new pending row with name, leave type, dates, and status, the empty Rejected message, pending-only actions, and the list above the form on both a laptop width and a phone width. The to-do list page source still uses a side-by-side layout, a serif font, warm paper, and an orange accent.

## Traceability

| Requirement | Acceptance criteria | Tests |
|---|---|---|
| REQ-01, REQ-02, REQ-05 | AC-01 | `test_ac01_valid_request_is_stored_as_pending`, MT-001 |
| REQ-01, REQ-03 | AC-02 | `test_ac02_blank_name_and_long_reason_are_not_saved`, `test_reason_of_100_characters_is_saved`, MT-002, MT-011 |
| REQ-04 | AC-03 | `test_ac03_end_date_before_start_is_not_saved`, `test_same_day_leave_is_allowed`, MT-003, MT-011 |
| REQ-06, REQ-07 | AC-04 | Page check during implementation, MT-004 |
| REQ-08 | AC-05 | Page check during implementation, MT-005 |
| REQ-09, REQ-11 | AC-06 | `test_ac06_approve_keeps_the_request`, MT-006 |
| REQ-10, REQ-11 | AC-07 | `test_ac07_reject_keeps_the_request`, MT-007 |
| REQ-12 | AC-08 | `test_ac08_delete_only_a_pending_request`, MT-008 |
| REQ-13 | AC-09 | `test_ac09_request_survives_a_new_client`, MT-009 |
| REQ-14 | AC-10 | Page check during implementation, comparison with the to-do list source, MT-012 |
| REQ-06, REQ-15 | AC-11 | Page check during implementation, MT-013 |
| NFR-01, NFR-02, NFR-03 | — | MT-010, MT-012 |
| DR-01 | — | `test_missing_or_decided_request_is_left_unchanged` |

## Assumptions

One person uses the local page. There are no accounts to verify.

## Risks

AC-04, AC-05, AC-10, and AC-11 are page behavior. They are specified in manual cases and were observed on the running page during implementation. They are not in the default pytest command.

## Unresolved questions

None.

## Follow-up

Review this report. The next phase drafts the pull-request description and does not publish it.
