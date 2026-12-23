# Design review — leave-tracker

- **Project:** leave-tracker
- **Sources:** approved `artifacts/requirements.md`, `artifacts/architecture.md`
- **Date:** 2026-12-18
- **Status:** approved
- **Approver:** human, 2026-12-18
- **Review decision:** No blocking finding. The design fits the approved requirements.

## Check against the requirements

| Area | Result |
|---|---|
| One page, form separate from the list, laptop and phone | Covered by the page component |
| Fields, leave types, pending start status | Covered by `POST /requests` and the table rules |
| Blank name, end date before start date, reason over 100 characters | Rejected and not stored |
| Status filters with their own counts, empty-filter message | Covered by the page using the full list |
| Approve and reject only while pending, request stays listed | Covered |
| Delete only while pending; approved and rejected stay | Covered |
| Local storage in this project folder | `projects/leave-tracker/app/leave.db` |
| To-do list left unchanged | Stated in the architecture |

## Findings

| ID | Severity | Evidence | Impact | Recommendation | Status |
|---|---|---|---|---|---|
| DR-01 | Low | Approve, reject, and delete do not say what happens when the id is missing or the request is no longer pending | The page could show a vague failure | Return a clear not-found or not-allowed response and leave the stored row unchanged | Non-blocking. Planning should include it |
| DR-02 | Low | No accounts, by the approved assumption of one person on this machine | Anyone who can open the page can approve or delete a pending request | Keep it. Do not add login for this requirement | Accepted |

No high or medium findings. A separate database server or user accounts would be extra for this requirement.

## Blocking findings

None.

## Unresolved questions

None. The Python process and SQLite file were approved with the architecture.
