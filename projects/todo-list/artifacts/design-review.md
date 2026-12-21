# Design Review — To-do list

## Review outcome
**Approved with recommendations** for this low-risk additive API enhancement.

| Area | Finding | Severity | Decision |
|---|---|---:|---|
| Backward compatibility | Existing rows and clients need a default | Medium | Additive column with `medium` default; preserve current endpoints |
| Input validation | Arbitrary strings must not reach persistence | Medium | Pydantic `Literal` validation; invalid input returns 422 |
| SQL safety | User input must not be concatenated into SQL | High | Use bound parameters |
| Migration | Repeated startup must not add the column repeatedly | Medium | Check schema before `ALTER TABLE` |
| Error handling | Unknown task ID must be explicit | Low | Return 404 |
| Testability | Cover valid values, invalid value, missing record, regression | Medium | Add API tests and manual cases |

## Human decision checkpoint
The reviewer should approve the accepted values (`low`, `medium`, `high`), default (`medium`), and backward-compatible migration before implementation. These decisions are captured in `requirements.md` and `architecture.md`.

## Residual limitations
- No audit history for priority changes.
- No priority-based sorting/filtering.
- No multi-tenant access control in the sample application.
