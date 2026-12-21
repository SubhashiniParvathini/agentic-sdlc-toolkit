# Manual test cases — Leave tracker

| ID | Traces to | Steps | Expected result |
|---|---|---|---|
| MT-001 | AC-01 | Open the page. Submit a name, Annual, a start date, and an end date on or after that start. | The request appears as pending. |
| MT-002 | AC-02 | Submit a blank name. Then submit a reason longer than 100 characters. | Neither request is saved. The page explains why. |
| MT-003 | AC-03 | Submit an end date before the start date. | The request is not saved. |
| MT-004 | AC-04 | Create requests, approve one, and reject another. Select each filter. | Only matching requests show. Each filter's number matches the requests in that filter. |
| MT-005 | AC-05 | With no rejected requests, select Rejected. | The page says nothing is in that filter. |
| MT-006 | AC-06 | On a pending request, choose Approve. | The status becomes approved and the request stays listed. Approve, Reject, and delete are gone. |
| MT-007 | AC-07 | On a pending request, choose Reject. | The status becomes rejected and the request stays listed. |
| MT-008 | AC-08 | Delete a pending request. Look at an approved request and a rejected request. | The pending request is gone. Approved and rejected requests have no delete icon and stay listed. |
| MT-009 | AC-09 | Save a request, reload the page. | The request is still listed. |
| MT-010 | NFR-01 | Narrow the browser to a phone width. | The form stays above the list and both remain usable. |

## Gherkin

```gherkin
Feature: Leave requests
  Scenario: A valid request starts as pending
    When I submit a request for "Asha Rao" from 2026-06-01 to 2026-06-03
    Then the list shows that request as "pending"

  Scenario: A blank name is refused
    When I submit a request with a blank name
    Then no request is stored

  Scenario: An approved request cannot be deleted
    Given a pending request
    When I approve it
    Then it stays listed as "approved"
    And it has no delete action
```
