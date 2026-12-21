# Implementation plan — leave-tracker

- **Project:** leave-tracker
- **Sources:** approved requirements, architecture, and design review
- **Date:** 2026-12-18
- **Status:** awaiting approval
- **Approver:** PENDING
- **Code location:** `projects/leave-tracker/app/` only

No task is blocked. Do not change `projects/todo-list/`.

| Order | Task | Files | Depends on | Done when |
|---:|---|---|---|---|
| 1 | Create the SQLite table `leave_requests` on startup | `projects/leave-tracker/app/app.py` | Approved plan | A new database file has the columns and rules from the architecture |
| 2 | Add create and list routes | `projects/leave-tracker/app/app.py` | 1 | Blank name, bad leave type, end date before start date, and a reason over 100 characters are rejected and not stored. A valid request is stored as pending and returned by the list |
| 3 | Add approve, reject, and delete routes | `projects/leave-tracker/app/app.py` | 2 | Pending requests can be approved, rejected, or deleted. A missing id or a request that is not pending is refused and left unchanged (DR-01) |
| 4 | Add the one web page | `projects/leave-tracker/app/static/index.html` | 2, 3 | Form and list are separate. Filters All, Pending, Approved, and Rejected show their own counts. An empty filter says nothing is in it. Statuses look different. Approve, Reject, and delete show only for pending requests. The page works on a laptop and a phone |
| 5 | Add API tests for the acceptance criteria | `projects/leave-tracker/app/tests/` | 1–3 | AC-01 through AC-09 are covered, including reload persistence and the pending-only delete rule |
| 6 | Write manual cases and automation source | `projects/leave-tracker/app/manual-tests/`, `projects/leave-tracker/app/automation/` | 4, 5 | Cases trace to REQ and AC. Automation source is generated. Running it is a separate step |
| 7 | Record the run command | `projects/leave-tracker/artifacts/implementation-report.md` | 4, 5 | The report names the files changed and the exact command that starts the page |

## Acceptance checks

- AC-01 through AC-09 in `artifacts/requirements.md`.
- DR-01: a missing or non-pending approve, reject, or delete does not change stored data.
- DR-02: no login is added.

## Risks

- The page is available only while the Python process is running. That is the approved trade-off.

## How to run after implementation

From the repository root:

```bash
cd projects/leave-tracker/app && python -m uvicorn app:app --reload --port 8001
```

Use port 8001 so the to-do list can keep using port 8000. Open `http://127.0.0.1:8001/`.
