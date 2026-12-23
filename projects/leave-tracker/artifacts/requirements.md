# Requirements — leave-tracker

- **Project:** leave-tracker
- **Source:** `projects/leave-tracker/intake/requirement.md`
- **Previous wording:** `projects/leave-tracker/intake/backup/001/request.md`
- **Date:** 2026-12-23
- **Status:** approved
- **Approver:** human, 2026-12-23
- **Application folder:** `projects/leave-tracker/app/`. The to-do list in `projects/todo-list/` is out of scope.

## Goal

A person can record a leave request on one web page, see requests by status, and a reviewer can approve or reject a pending request. This change keeps that behavior and replaces the page's presentation so it is easier to scan and visibly different from the to-do list.

## Actors

- **Employee:** submits a request and looks at requests.
- **Reviewer:** approves or rejects a pending request.

The source does not describe separate logins. Both actions are on the same page.

## What the application does today

Confirmed from `projects/leave-tracker/app/` and the previously approved requirements in `intake/backup/001/requirements.md`:

- One page stores requests locally in this project's application folder.
- The form asks for employee name, leave type, start date, end date, and an optional reason of at most 100 characters.
- Leave types are annual, sick, and unpaid. A saved request starts as pending.
- A blank name, a reason over 100 characters, or an end date before the start date is refused.
- The list shows stored requests for every employee. Filters are All, Pending, Approved, and Rejected, each with its own count. An empty filter says that nothing is in that filter.
- Approve and Reject apply only to a pending request. The request stays in the list.
- Delete applies only to a pending request. Approved and rejected requests cannot be deleted.
- The form and the list are separate panels. On a wide screen the form is a narrow column beside the list. On a narrow screen they stack.
- The page uses the same visual pattern as the to-do list: a serif page font, a pale page background, rounded cards, uppercase field labels, and pill-shaped buttons. The colors differ: leave uses a green accent, and the to-do list uses an orange accent on a warm paper background.

## What this change asks for

From the current `intake/requirement.md`:

- Keep the current leave behavior.
- Make the interface clearer and easier to scan.
- Do not reuse the to-do list layout, colors, or visual pattern.
- A person should be able to tell the two applications apart at a glance.
- The form and the list stay visually separate, and the page stays usable on a laptop and a phone.
- Pending, approved, and rejected stay easy to tell apart.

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
- **REQ-14:** The leave page uses a different layout structure and a different color palette from the to-do list. The two pages are distinguishable without reading the page title.
- **REQ-15:** Each listed request shows the employee name, leave type, dates, and status in the list itself.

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
- **AC-10** (REQ-14): Given the leave page and the to-do list page, when both are viewed, then the leave page does not use the to-do list's narrow-form-beside-list layout or its warm-paper and orange palette, and the pages can be told apart without reading the titles.
- **AC-11** (REQ-06, REQ-15): Given a saved request, when it appears in the list, then its employee name, leave type, dates, and status are visible without opening the request. Pending, approved, and rejected use different status colors.

## Non-functional requirements

- **NFR-01:** One page, with the form and the list visually separate, and usable on a laptop and a phone.
- **NFR-02:** Statuses are visually distinct.
- **NFR-03:** The leave page does not reuse the to-do list layout, colors, or visual pattern.

## Out of scope

- Changes to `projects/todo-list/`.
- Leave balances, holidays, weekends, overlapping-request checks, email, accounts, and multiple companies. None of these are in the source.
- A prescribed font, brand color, or illustration. The source requires a difference, and it does not name a visual theme.

## Decisions still in force

- The list shows stored requests. All, Pending, Approved, and Rejected filters narrow that list. The list is not limited to the name typed in the form.
- An approved or rejected request is kept. It cannot be deleted.
- The optional reason is at most 100 characters.

## Assumptions

- No user accounts or passwords. The employee name is text on the form.
- Dates are calendar dates, with no time of day.
- Deleting a pending request removes it permanently.
- Existing leave behavior stays unless this change explicitly replaces the presentation.

## Unresolved questions

None. The visual change is constrained by REQ-14 and REQ-15. The particular theme is left to the architecture phase.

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
| REQ-14 | AC-10 | To be written in verification |
| REQ-06, REQ-15 | AC-11 | To be written in verification |
