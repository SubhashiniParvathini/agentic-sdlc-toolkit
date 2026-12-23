# Verification report — leave-tracker

- **Project:** leave-tracker
- **Sources:** approved requirements, implementation report, code review, and `projects/leave-tracker/app/`
- **Date:** 2026-12-23
- **Status:** approved
- **Approver:** human, 2026-12-22
- **Application folder:** `projects/leave-tracker/app/`

## What was checked

The default test command was run. Manual cases and Gherkin now cover every acceptance criterion, including the same-day and 100-character boundaries. Playwright source was updated and was not executed.

## Command and result

From the repository root:

```text
python3 run.py test leave-tracker
```

Result: `12 passed, 1 warning in 0.59s`. The warning is `StarletteDeprecationWarning` from FastAPI's test client. The tests passed.

The new test checks that a reason of exactly 100 characters is stored. A reason of 101 characters was already rejected.

## Automation source

`projects/leave-tracker/app/automation/leave.spec.ts` is Playwright source for the API rules. It is not part of the default test command. The pending-request test now deletes the row it creates. The approval test still leaves one approved row, because an approved request cannot be deleted. Run that file only against a disposable server.

## Manual cases

`projects/leave-tracker/app/manual-tests/manual-test-cases.md` holds MT-001 through MT-011 and the Gherkin scenarios. These cases were not re-executed as a separate manual pass in this phase. During implementation, the page at `http://127.0.0.1:8001/` showed the filters and counts, the empty Rejected message, pending-only actions, a blank-name refusal, a date-order refusal, a create-and-delete, and both phone and laptop layouts.

## Traceability

| Requirement | Acceptance criteria | Tests |
|---|---|---|
| REQ-01, REQ-02, REQ-05 | AC-01 | `test_ac01_valid_request_is_stored_as_pending`, MT-001, Gherkin valid request |
| REQ-01, REQ-03 | AC-02 | `test_ac02_blank_name_and_long_reason_are_not_saved`, `test_reason_of_100_characters_is_saved`, MT-002, MT-011 |
| REQ-04 | AC-03 | `test_ac03_end_date_before_start_is_not_saved`, `test_same_day_leave_is_allowed`, MT-003, MT-011 |
| REQ-06, REQ-07 | AC-04 | Page behavior in implementation check, MT-004 |
| REQ-08 | AC-05 | Page behavior in implementation check, MT-005 |
| REQ-09, REQ-11 | AC-06 | `test_ac06_approve_keeps_the_request`, MT-006 |
| REQ-10, REQ-11 | AC-07 | `test_ac07_reject_keeps_the_request`, MT-007 |
| REQ-12 | AC-08 | `test_ac08_delete_only_a_pending_request`, MT-008 |
| REQ-13 | AC-09 | `test_ac09_request_survives_a_new_client`, MT-009 |
| NFR-01, NFR-02 | — | Layout and status colors checked on the page, MT-010 |
| DR-01 | — | `test_missing_or_decided_request_is_left_unchanged` |
| DR-02 | — | No login tests. Open access remains the approved design |

## Assumptions

One person uses the local page. There are no accounts to verify.

## Risks

AC-04 and AC-05 are page behavior. They are specified in manual cases and were observed once on the running page. They are not in the default pytest command.

## Unresolved questions

None.

## Follow-up

Review this report. The next phase drafts the pull-request description and does not publish it.
