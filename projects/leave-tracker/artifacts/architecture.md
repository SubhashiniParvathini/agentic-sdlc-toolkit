# Architecture — leave-tracker

- **Project:** leave-tracker
- **Source:** approved `projects/leave-tracker/artifacts/requirements.md`
- **Date:** 2026-12-23
- **Status:** approved
- **Approver:** human, 2026-12-23
- **Application folder:** `projects/leave-tracker/app/`

## Decision

Keep the existing local application. One Python process serves one web page and a JSON API. Requests stay in the SQLite file `projects/leave-tracker/app/leave.db`. The approved stack in `project.json` stays: Python, FastAPI, SQLite, and a static page served by the API, on port 8001.

This change replaces the page presentation. The routes, the table, and the rows already stored stay.

## Why this shape

| Option | Fit | Trade-off |
|---|---|---|
| Restyle the current side-by-side page | Smallest edit | Keeps the narrow-form-beside-list layout that REQ-14 rejects |
| Keep the API and database, replace the page layout and palette | Meets REQ-14 and REQ-15 and keeps stored requests | The page file is rewritten |
| New process, database, or frontend host | Extra moving parts | Larger than a presentation change |

## Components

- **Page:** `projects/leave-tracker/app/static/index.html`. One column at every width. The request list is the first region, so it is what a person scans. The form is a separate region below the list. On a phone the same order stacks. Fields in the form sit in a row on a laptop and in one column on a phone.
- **API:** unchanged. Create a request, list requests, approve a pending request, reject a pending request, delete a pending request.
- **Store:** unchanged. `projects/leave-tracker/app/leave.db`, created on first startup if it is missing. Existing rows are kept. No schema change.

No login, no external services, and no change to `projects/todo-list/`.

## Page presentation

Confirmed current page, from `app/static/index.html`: a serif font, a pale green page, rounded cards, uppercase labels, pill buttons, and a 320px form column beside the list.

The replacement:

- The whole page uses a system sans-serif. Labels are sentence case. Controls are rectangular. There are no rounded cards and no pill buttons.
- The page background is white. Text is near-black. The action color is blue. This is not the to-do list warm-paper and orange palette, and it is not the current green page.
- Pending, approved, and rejected each have their own color on the request row: blue, green, and red.
- Each row shows the employee name, leave type, start date, end date, and status without opening the request.
- Filters All, Pending, Approved, and Rejected stay, each with its own count. An empty filter says that nothing is in that filter.
- Approve, Reject, and delete stay available only for a pending request.

## Data

Table `leave_requests`, unchanged:

| Column | Rule |
|---|---|
| id | Integer, generated |
| employee_name | Text, required, stored trimmed, must not be blank |
| leave_type | `annual`, `sick`, or `unpaid` |
| start_date | Calendar date |
| end_date | Calendar date, on or after `start_date` |
| reason | Text, optional, at most 100 characters |
| status | `pending`, `approved`, or `rejected`. New rows are `pending` |

Approve and reject update `status` only when the current status is `pending`. Delete removes a row only when the status is `pending`.

## Interfaces

- `POST /requests` creates a pending request. A blank name, an unknown leave type, an end date before the start date, or a reason over 100 characters is refused and not stored.
- `GET /requests` returns every stored request.
- `POST /requests/{id}/approve` sets status to approved when the request is pending.
- `POST /requests/{id}/reject` sets status to rejected when the request is pending.
- `DELETE /requests/{id}` deletes a pending request. An approved or rejected request is not deleted.
- `GET /` serves the page.

The page calls these routes. Filtering by status happens in the page from the full list, so each filter can show its own count.

## Traceability

| Requirement | Component |
|---|---|
| REQ-01 through REQ-05, REQ-13 | Form, `POST /requests`, existing SQLite file |
| REQ-06 through REQ-08, REQ-15 | Request rows, status colors, filters |
| REQ-09 through REQ-12 | Existing approve, reject, and delete routes |
| REQ-14, NFR-01, NFR-03 | One-column page, white and blue palette, sans-serif |

## Assumptions

- One person uses the page on this machine. There are no accounts.
- Dates have no time of day.
- Rows already in `leave.db` remain valid because the table does not change.

## Unresolved questions

None that block this design.
