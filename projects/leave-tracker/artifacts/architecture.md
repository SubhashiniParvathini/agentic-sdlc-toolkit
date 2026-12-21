# Architecture — leave-tracker

- **Project:** leave-tracker
- **Source:** approved `projects/leave-tracker/artifacts/requirements.md`
- **Date:** 2026-12-18
- **Status:** approved
- **Approver:** human, 2026-12-18
- **Application folder:** `projects/leave-tracker/app/` (empty today)

## Decision

One small local application. A single Python process serves one web page and a JSON API. Requests are stored in a SQLite file inside `projects/leave-tracker/app/`.

The requirement does not name a language or framework. This stack is a recommendation for a single-user page with local file storage. It is not copied from the to-do list. Implementation must wait until this architecture is approved.

## Why this shape

| Option | Fit | Trade-off |
|---|---|---|
| Browser-only page, data in the browser | One page, no server | Data would not live in the application folder, which REQ-13 requires |
| Python process, one page, SQLite file in `app/` | Meets the page, the rules, and local storage in this project | Needs the process running to use the page |
| Separate frontend host and database server | Extra moving parts | Larger than this requirement |

## Components

- **Page:** one HTML page. The form and the request list are separate regions. Layout works on a laptop and a phone.
- **API:** create a request, list requests, approve a pending request, reject a pending request, delete a pending request.
- **Store:** one SQLite file, `projects/leave-tracker/app/leave.db`, created on first startup.

No login, no external services, and no change to `projects/todo-list/`.

## Data

Table `leave_requests`:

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

## Page behavior

- Filters All, Pending, Approved, and Rejected each show their own count.
- An empty filter says that nothing is in that filter.
- Pending, approved, and rejected are visually distinct.
- Approve and Reject are shown for a pending request.
- The delete icon is shown for a pending request only.

## Interfaces

- `POST /requests` creates a pending request. Blank name, unknown leave type, end date before start date, or a reason over 100 characters is rejected and not stored.
- `GET /requests` returns every stored request.
- `POST /requests/{id}/approve` sets status to approved when the request is pending.
- `POST /requests/{id}/reject` sets status to rejected when the request is pending.
- `DELETE /requests/{id}` deletes a pending request. An approved or rejected request is not deleted.

The page calls these routes. Filtering by status happens in the page from the full list, so each filter can show its own count.

## Traceability

| Requirement | Component |
|---|---|
| REQ-01 through REQ-05, REQ-13 | Form, `POST /requests`, SQLite |
| REQ-06 through REQ-08 | Page list and filters |
| REQ-09 through REQ-11 | Approve and reject routes, pending-only actions |
| REQ-12 | Delete route, pending only |

## Assumptions

- One person uses the page on this machine. There are no accounts.
- Dates have no time of day.

## Unresolved questions

None that block this design. The stack recommendation still needs approval before any code is written.
