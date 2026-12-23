# Code review — leave-tracker

- **Project:** leave-tracker
- **Sources:** approved requirements, architecture, design review, implementation plan, and the implementation diff
- **Date:** 2026-12-23
- **Status:** approved
- **Approver:** human, 2026-12-23
- **Review decision:** No blocking finding. The page change matches the approved plan.

## What changed

`projects/leave-tracker/app/static/index.html` is the page rewrite. `projects/leave-tracker/app/manual-tests/manual-test-cases.md` updates MT-010 and adds MT-012 and MT-013. `app/app.py`, `app/leave.db`, and `projects/todo-list/` are unchanged.

## Check against the approved design

| Area | Result |
|---|---|
| One column, list first, form below | The requests section is first. The form section follows it. At 800px and below, the row and the form fields become one column. |
| White page, blue actions, sans-serif, rectangular controls | Set in the page styles. No serif font, pill radius, or side-by-side form column. |
| Name, type, dates, and status on the row | Written with `textContent` in `card`. Status uses the word plus blue, green, or red. |
| Filters, counts, empty sentence | The four count ids remain. An empty filter sets the text `Nothing in this filter.` |
| Approve, Reject, and delete only while pending | Those buttons are added only when `item.status === "pending"`. |
| Stored requests and API | No schema or route change. User-entered text is assigned with `textContent`. |

## Findings

| ID | Severity | Evidence | Impact | Recommendation | Status |
|---|---|---|---|---|---|
| CR-01 | Low | `index.html` puts a saved reason on the dates element's `title` and does not show that text in the row | The reason is stored and returned by the API, and it is easy to miss on the page | Leave it. REQ-15 requires the name, type, dates, and status on the row, and it does not require the reason there. | Accepted |

No high or medium findings. The API tests reported with the implementation, 12 passed, still cover the stored behavior. The page change does not alter those routes.

## Blocking findings

None.

## Unresolved questions

None.
