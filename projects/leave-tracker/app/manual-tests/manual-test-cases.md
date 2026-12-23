# Manual test cases — Leave tracker

Cases use the page at the URL printed by `python3 run.py leave-tracker`. No separate login exists.

| ID | Traces to | Preconditions | Test data | Steps | Expected result |
|---|---|---|---|---|---|
| MT-001 | AC-01 | The page is open. | Name `Asha Rao`, Annual, 2026-06-01 to 2026-06-03, reason `Family visit`. | Submit the form. | The request appears as pending. The form is cleared. |
| MT-002 | AC-02 | The page is open. | A name of only spaces. Then a real name with a reason of 101 characters. | Submit each one. | Neither request is saved. The page explains why. |
| MT-003 | AC-03 | The page is open. | Name `Date check`, start 2026-06-05, end 2026-06-01. | Submit the form. | The request is not saved. The page says the end date cannot be before the start date. |
| MT-004 | AC-04 | At least one pending, one approved, and one rejected request exist. | Use MT-001, then Approve on one request and Reject on another. | Select All, Pending, Approved, and Rejected. | Each filter shows only matching requests. Its count matches the number shown. |
| MT-005 | AC-05 | No request has status rejected. | — | Select Rejected. | The page says nothing is in that filter. The Rejected count is 0. |
| MT-006 | AC-06 | One pending request is listed. | The request from MT-001. | Choose Approve. | The status becomes approved and the request stays listed. Approve, Reject, and delete are gone. |
| MT-007 | AC-07 | One pending request is listed. | A second request, name `Dev Patel`, Sick, 2026-07-10 to 2026-07-12. | Choose Reject. | The status becomes rejected and the request stays listed. Approve, Reject, and delete are gone. |
| MT-008 | AC-08 | One pending, one approved, and one rejected request are listed. | The requests from MT-006 and MT-007, plus one new pending request. | Delete the pending request. Inspect the other two. | The pending request is gone. Approved and rejected requests have no delete icon and stay listed. |
| MT-009 | AC-09 | One request has been saved. | The request from MT-001. | Reload the page. | The same request is still listed. |
| MT-010 | NFR-01, NFR-02 | The page has one request in each status. | Results of MT-004. | Narrow the browser to a phone width, then widen it to a laptop width. | The request list stays above the form at both widths, and both regions remain usable. Pending, approved, and rejected use different colors and the status word is visible. |
| MT-011 | AC-01, AC-02 | The page is open. | Name `Boundary`, Unpaid, 2026-08-01 to 2026-08-01, reason of exactly 100 characters. | Submit the form. | The same-day request is saved as pending and the full reason is kept. |
| MT-012 | AC-10 | The leave page and the to-do list page can both be opened. | — | Look at both pages without reading the titles. | The leave page is one column on a white page with blue actions. It does not use the to-do list's side-by-side cards, serif type, warm paper, or orange. |
| MT-013 | AC-11 | One request is saved. | The request from MT-001. | Read the request row. | The row shows the employee name, leave type, start date, end date, and status without opening the request. |

## Gherkin

```gherkin
Feature: Leave requests

  Scenario: A valid request starts as pending
    When I submit "Asha Rao", "annual", from 2026-06-01 to 2026-06-03, reason "Family visit"
    Then that request is stored as "pending"
    And the list shows it

  Scenario: A blank name is refused
    When I submit a request whose name is only spaces
    Then no request is stored
    And the page says the employee name is required

  Scenario: A reason over 100 characters is refused
    When I submit a request whose reason is 101 characters
    Then no request is stored

  Scenario: A reason of 100 characters is accepted
    When I submit a request whose reason is 100 characters
    Then the request is stored with that reason

  Scenario: An end date before the start date is refused
    When I submit "Date check" from 2026-06-05 to 2026-06-01
    Then no request is stored
    And the page says the end date cannot be before the start date

  Scenario: Same-day leave is accepted
    When I submit "Boundary", "unpaid", from 2026-08-01 to 2026-08-01
    Then that request is stored as "pending"

  Scenario: Filters show only the matching status
    Given one pending, one approved, and one rejected request
    When I select each status filter
    Then only matching requests show
    And each filter count equals the number shown

  Scenario: An empty filter says it is empty
    Given no rejected requests
    When I select Rejected
    Then the page says nothing is in that filter

  Scenario: Approving a pending request keeps it
    Given a pending request
    When I approve it
    Then it stays listed as "approved"
    And Approve, Reject, and delete are not available

  Scenario: Rejecting a pending request keeps it
    Given a pending request
    When I reject it
    Then it stays listed as "rejected"
    And Approve, Reject, and delete are not available

  Scenario: Only a pending request can be deleted
    Given a pending request and an approved request
    When I delete the pending request
    Then the pending request is gone
    And the approved request stays listed with no delete action

  Scenario: A saved request survives a reload
    Given a saved request
    When I reload the page
    Then the request is still listed
```
