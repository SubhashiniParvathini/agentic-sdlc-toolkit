# Requirements — To-do list: Add Priority to Tasks

## Source and scope
- **Input source:** `projects/todo-list/intake/requirement.md`.
- **Application:** existing FastAPI + SQLite Task API.
- **Change:** add a priority attribute to tasks.

## User story
As a task owner, I want to assign a priority to each task so that I can distinguish urgent work from normal and low-priority work.

## Clarifications captured
| Question | Decision | Why |
|---|---|---|
| Which priority values are allowed? | `low`, `medium`, `high` | Small controlled vocabulary; avoids arbitrary values. |
| What is the default? | `medium` | Existing tasks remain usable without client changes. |
| Can priority be changed after creation? | Yes, via a dedicated update endpoint | Separates priority update from completion state. |
| Is a UI required? | No, the API change is enough | Keeps the change small and testable. |
| Must existing SQLite data be preserved? | Yes | Additive migration only; existing rows receive `medium`. |

## Functional requirements
- FR-01: A task can be created with `low`, `medium`, or `high` priority.
- FR-02: If priority is omitted, the API assigns `medium`.
- FR-03: A caller can update an existing task's priority.
- FR-04: GET/list responses include priority.
- FR-05: Unsupported priority values are rejected with HTTP 422.
- FR-06: Updating a non-existent task returns HTTP 404.
- FR-07: Existing records and existing task operations remain compatible.

## Non-functional requirements
- NFR-01: Validate input at the API boundary.
- NFR-02: Use parameterized SQL; do not interpolate user input into SQL.
- NFR-03: Keep the change backward compatible and additive.
- NFR-04: Do not introduce an external database service.

## Acceptance criteria
1. Creating a task without priority returns `priority: "medium"`.
2. Creating/updating with each supported value persists and returns that value.
3. `urgent` (or any unsupported value) returns 422.
4. Updating an unknown task ID returns 404.
5. Existing tasks are readable after initialization and default to medium.
6. Existing CRUD and completion tests continue to pass.

## Assumptions and out of scope
- One priority value per task; no custom priority configuration.
- No sorting/filtering by priority in this story.
- No authentication/authorization changes.
