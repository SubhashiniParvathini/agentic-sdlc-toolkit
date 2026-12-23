# Design review — leave-tracker

- **Project:** leave-tracker
- **Sources:** approved `artifacts/requirements.md`, approved `artifacts/architecture.md`
- **Date:** 2026-12-23
- **Status:** approved
- **Approver:** human, 2026-12-23
- **Review decision:** No blocking finding. The design fits the approved requirements and keeps the running application.

## Check against the requirements

| Area | Result |
|---|---|
| One page, form separate from the list, laptop and phone | One column. The list is first. The form is a separate region below it. |
| Fields, leave types, pending start status | Unchanged `POST /requests` and the existing table rules |
| Blank name, end date before start date, reason over 100 characters | Refused and not stored. The running API returns 422 with a specific message. |
| Status filters with their own counts, empty-filter message | The page filters the full list, so each filter can show its own count |
| Name, leave type, dates, and status visible on the row | Stated in the page presentation |
| Pending, approved, and rejected easy to tell apart | Blue, green, and red, with the status word on the row |
| Approve and reject only while pending, request stays listed | Existing routes. A request that is no longer pending returns 409 and the row stays. |
| Delete only while pending | Existing delete route. A missing id returns 404. An approved or rejected request returns 409 and stays. |
| Local storage in this project folder, existing rows kept | Same `projects/leave-tracker/app/leave.db`. No schema change. |
| Layout and palette different from the to-do list | One column, white page, blue actions, sans-serif. Not the narrow form beside the list, and not warm paper with orange. |
| To-do list left unchanged | Stated in the architecture |

## Findings

| ID | Severity | Evidence | Impact | Recommendation | Status |
|---|---|---|---|---|---|
| DR-01 | Low | `app/tests/test_api.py` expects `id="count-all"`, `id="count-pending"`, `id="count-approved"`, `id="count-rejected"`, and the sentence `Nothing in this filter.` | A page rewrite that renames those ids or that sentence fails the existing home-page test | Keep those ids and that sentence. The API tests cover behavior and do not lock the old layout. | Non-blocking. Planning should include it. |
| DR-02 | Low | The list is above the form, so a long list pushes the form down the page | Adding a request takes a scroll after many rows | Keep the list first. Scanning is the change being made, and the form stays on the same page. | Accepted |
| DR-03 | Low | No accounts, by the approved assumption of one person on this machine | Anyone who can open the page can approve or delete a pending request | Keep it. Do not add login for this requirement. | Accepted |

The earlier note about a vague failure on approve, reject, and delete is already handled in `app/app.py`: 404 when the id is missing, 409 when the request is not pending, and the stored row is left unchanged.

No high or medium findings. A new database, a new process, or user accounts would be extra for this requirement.

## Blocking findings

None.

## Unresolved questions

None. The stack and the presentation were approved with the architecture.
