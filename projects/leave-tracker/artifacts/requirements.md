# Requirements — leave-tracker

- **Project:** leave-tracker
- **Source:** `projects/leave-tracker/intake/requirement.md`
- **Date:** 2026-12-18
- **Status:** approved
- **Approver:** human, 2026-12-18
- **Current application:** `projects/leave-tracker/app/` is empty. This is a new application. The to-do list in `projects/todo-list/` is out of scope.

## Goal

A person can record a leave request on one web page, see requests by status, and a reviewer can approve or reject a pending request.

## Actors

- **Employee:** submits a request and looks at requests.
- **Reviewer:** approves or rejects a pending request.

The source does not describe separate logins. Both actions are on the same page.

## Facts from the source

- One web page, usable on a laptop and a phone.
- The form and the list are visually separate.
- Form fields: employee name, leave type, start date, end date, optional reason.
- Leave types: annual, sick, unpaid.
- Statuses: pending, approved, rejected.
- A new request starts as pending.
- Filters: All, Pending, Approved, Rejected. Each filter shows its own count.
- An empty filter says that nothing is in that filter.
- Approve and Reject apply to a pending request.
- Each request has a delete icon.
- Employee name is required.
- End date cannot be before the start date.
- Approved and rejected requests stay in the list.
- Requests are stored locally in this project's application folder.

## Functional requirements

- **REQ-01:** The page has a form for employee name, leave type, start date, end date, and optional reason. The reason is at most 100 characters.
- **REQ-02:** Leave type is one of annual, sick, or unpaid.
- **REQ-03:** The page refuses a request with a blank employee name.
- **REQ-04:** The page refuses a request whose end date is before its start date.
- **REQ-05:** A saved request starts as pending.
- **REQ-06:** The page lists requests and shows each status so pending, approved, and rejected are easy to tell apart.
- **REQ-07:** Filters All, Pending, Approved, and Rejected each show the count for that filter.
- **REQ-08:** An empty filter states that nothing is in that filter.
- **REQ-09:** A reviewer can approve a pending request. The status becomes approved and the request remains listed.
- **REQ-10:** A reviewer can reject a pending request. The status becomes rejected and the request remains listed.
- **REQ-11:** Approve and Reject are available for a pending request.
- **REQ-12:** A pending request can be deleted. An approved or rejected request stays in the list and cannot be deleted.
- **REQ-13:** Requests persist locally in `projects/leave-tracker/app/`.

## Acceptance criteria

- **AC-01** (REQ-01, REQ-02, REQ-05): Given an empty list, when a request is submitted with a name, leave type annual, a start date, and an end date on or after the start date, then the list shows that request as pending.
- **AC-02** (REQ-01, REQ-03): Given the form, when the name is blank or the reason is longer than 100 characters, then the request is not saved.
- **AC-03** (REQ-04): Given the form, when the end date is before the start date, then the request is not saved.
- **AC-04** (REQ-06, REQ-07): Given requests in more than one status, when a filter is selected, then only matching requests show and that filter's count matches the number shown.
- **AC-05** (REQ-08): Given no rejected requests, when Rejected is selected, then the page says nothing is in that filter.
- **AC-06** (REQ-09, REQ-11): Given a pending request, when Approve is used, then its status is approved and it remains in the list.
- **AC-07** (REQ-10, REQ-11): Given a pending request, when Reject is used, then its status is rejected and it remains in the list.
- **AC-08** (REQ-12): Given a pending request, when its delete icon is used, then that request is gone from the list and from local storage. Given an approved or rejected request, the delete action is not available and the request stays listed.
- **AC-09** (REQ-13): Given a saved request, when the page is reloaded, then the request is still listed.

## Non-functional requirements

- **NFR-01:** One page, with the form and the list visually separate, and usable on a laptop and a phone.
- **NFR-02:** Statuses are visually distinct.

## Out of scope

- Changes to `projects/todo-list/`.
- Leave balances, holidays, weekends, overlapping-request checks, email, and multiple companies. None of these are in the source.

## Decisions from review on 2026-12-18

- The list shows stored requests. All, Pending, Approved, and Rejected filters are how a person narrows that list to the requests they need. The list is not limited to the name typed in the form.
- An approved or rejected request is kept. It cannot be deleted.
- The optional reason is at most 100 characters.

## Assumptions

- No user accounts or passwords. The employee name is text on the form.
- Dates are calendar dates, with no time of day.
- Deleting a pending request removes it permanently.

## Unresolved questions

None. The three questions in `clarification-log.md` are answered.

## Traceability

| Requirement | Acceptance criteria | Later test |
|---|---|---|
| REQ-01, REQ-02, REQ-05 | AC-01 | To be written in verification |
| REQ-01, REQ-03 | AC-02 | To be written in verification |
| REQ-04 | AC-03 | To be written in verification |
| REQ-06, REQ-07 | AC-04 | To be written in verification |
| REQ-08 | AC-05 | To be written in verification |
| REQ-09, REQ-11 | AC-06 | To be written in verification |
| REQ-10, REQ-11 | AC-07 | To be written in verification |
| REQ-12 | AC-08 | To be written in verification |
| REQ-13 | AC-09 | To be written in verification |
