# Architecture — To-do list: Task Priority

## Current system (observed)
- FastAPI exposes task CRUD endpoints in `projects/todo-list/app/app.py`.
- SQLite stores tasks in a local file; schema is initialized at application startup.
- Pydantic models validate request payloads.

## Proposed change
Add a `priority` column and API model validation in the existing service. Keep the current deployment topology and database choice.

```mermaid
flowchart LR
  C[API Client / Swagger UI] --> R[FastAPI Routes]
  R --> V[Pydantic Validation]
  V --> S[Task Service Logic]
  S --> D[(SQLite tasks table)]
  S --> R
  R --> C
```

## Data model
| Field | Type | Rule |
|---|---|---|
| priority | TEXT | `low`, `medium`, or `high`; default `medium` |

Migration strategy: create the table with the priority column for new databases. For an existing database, inspect `PRAGMA table_info(tasks)` and add the column with a `medium` default only if it is absent. This makes startup migration idempotent.

## API contract
- `POST /tasks`: accepts optional `priority`; default is `medium`.
- `GET /tasks` and `GET /tasks/{task_id}`: return priority.
- `PATCH /tasks/{task_id}/priority`: accepts `{ "priority": "low|medium|high" }`.
- Invalid values: 422; unknown task ID: 404.

## Design choices
- Reuse FastAPI/Pydantic/SQLite; no new service or external dependency.
- Dedicated priority endpoint avoids changing the existing completion update contract.
- Parameterized SQL remains the persistence boundary.

## Risks / assumptions
- SQLite migration is additive and runs during app initialization.
- A future production database would need its own migration mechanism; this sample is SQLite-specific.
