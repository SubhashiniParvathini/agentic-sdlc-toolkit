# Manual Test Cases — To-do list: Task Priority

| ID | Scenario | Steps | Expected result |
|---|---|---|---|
| MT-001 | Default priority | Create a task without `priority`; retrieve it | Priority is `medium` |
| MT-002 | High priority | Create or update a task with `high` | API returns and persists `high` |
| MT-003 | Low priority | Update an existing task to `low`; retrieve it | API returns and persists `low` |
| MT-004 | Invalid priority | Send `urgent` to create/update | HTTP 422 validation response |
| MT-005 | Missing task | Update priority for an unknown ID | HTTP 404 `Task not found` |
| MT-006 | Existing task compatibility | List/get/update completion on tasks created before migration | Existing records remain readable; priority defaults to `medium` |
| MT-007 | Empty title regression | Create a task with blank title | HTTP 422 validation response |

## Gherkin

```gherkin
Feature: Task priority
  Scenario: New task receives medium priority by default
    When I create a task with title "Review release" and no priority
    Then the response priority should be "medium"

  Scenario Outline: User can set a supported priority
    Given a task exists
    When I set its priority to "<priority>"
    Then the response priority should be "<priority>"
    Examples:
      | priority |
      | low      |
      | medium   |
      | high     |

  Scenario: Unsupported priority is rejected
    Given a task exists
    When I set its priority to "urgent"
    Then the API should return status 422

  Scenario: Unknown task cannot be updated
    When I set priority for task 999999 to "high"
    Then the API should return status 404
```
