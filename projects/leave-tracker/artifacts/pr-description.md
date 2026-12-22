# PR: Add the local leave tracker

- **Project:** leave-tracker
- **Sources:** approved requirements, architecture, design review, implementation plan, implementation report, code review, and verification report
- **Date:** 2026-12-23
- **Status:** awaiting approval
- **Approver:** PENDING
- **Branch:** `local` (`origin/local`)
- **Base:** `origin/main`
- **Remote pull request:** opened from `local` into `main`

`origin/main` already contains the leave tracker application through earlier merges. This change adds the verification updates and the phase reports. It does not include `Agentic-SDLC-Toolkit-Demo.pptx` or its Office lock file.

## Summary

Adds a single-page leave tracker so a person can record a request, filter it by status, and approve, reject, or delete it while it is pending. Requests stay in a SQLite file inside this project. This matches the approved local, single-user design.

## Changes Made

- Serve one phone-and-laptop page from FastAPI, with the form separate from the list.
- Store requests in `projects/leave-tracker/app/leave.db`, created on startup with the approved columns and checks.
- Accept annual, sick, and unpaid leave. Reject a blank name, an unknown type, an end date before the start date, and a reason over 100 characters.
- Approve, reject, and delete only while a request is pending. A missing id returns 404. A request that is no longer pending returns 409 and stays unchanged.
- Add API tests, manual cases MT-001 through MT-011, Gherkin scenarios, and Playwright source.
- Record the SDLC reports for requirements through verification.

Uncommitted files that belong with this draft:

- `projects/leave-tracker/app/tests/test_api.py`
- `projects/leave-tracker/app/manual-tests/manual-test-cases.md`
- `projects/leave-tracker/app/automation/leave.spec.ts`
- `projects/leave-tracker/artifacts/implementation-report.md`
- `projects/leave-tracker/artifacts/code-review.md`
- `projects/leave-tracker/artifacts/verification-report.md`
- `projects/leave-tracker/artifacts/pr-description.md`
- `projects/leave-tracker/state.json`

`README.md` also has an uncommitted documentation row for checking one project. It is toolkit documentation, separate from the leave tracker behavior.

Already committed application files:

- `projects/leave-tracker/app/app.py`
- `projects/leave-tracker/app/static/index.html`
- `projects/leave-tracker/app/requirements.txt`
- `projects/leave-tracker/app/requirements-dev.txt`
- `projects/leave-tracker/project.json`

## Test Evidence

- Unit tests: from the repository root, `python3 run.py test leave-tracker`. Result: `12 passed, 1 warning in 0.59s`. The warning is `StarletteDeprecationWarning` from FastAPI's test client.
- Manual test cases: MT-001 through MT-011 in `projects/leave-tracker/app/manual-tests/manual-test-cases.md`. They were not re-run as a full manual pass in verification. During implementation, the page showed filters and counts, the empty Rejected message, pending-only actions, blank-name and date-order refusals, create-and-delete, and phone and laptop layouts.
- Automation scripts: `projects/leave-tracker/app/automation/leave.spec.ts`.
- Execution evidence: pytest was run. Playwright was not run.

## Setup

From the repository root, run `python3 run.py leave-tracker`. The saved port is `8001`. Open the URL printed in the terminal. Dependencies are `projects/leave-tracker/app/requirements.txt` and `requirements-dev.txt`. No accounts, environment secrets, or separate database server are required. The table is created on startup. `leave.db` is local data and is not part of the source draft.

## Known Limitations

- The page works only while the Python process is running.
- There is no login. Anyone who can open the page can act on pending requests. That is the approved design.
- Status filters are specified as manual cases. They are not in the default pytest command.
- The Playwright approval test leaves one approved row because an approved request cannot be deleted. Run that file only against a disposable server.
- This file is the pull-request text. Merging it is a separate step.

## Reviewer Checklist

- [ ] Requirements and acceptance criteria are met
- [ ] Architecture and design decisions are documented
- [ ] Code review has no blocking findings; CR-01 and CR-02 are accepted as low
- [ ] Unit tests are adequate
- [ ] Manual test cases are included
- [ ] Automation source is included and was not executed
- [ ] No secrets or credentials are committed
- [ ] The PowerPoint file and its lock file stay out of the change
- [ ] Approve before merge
