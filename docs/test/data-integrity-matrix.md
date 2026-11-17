# Sprint 4 persistence and integrity matrix

Source: `docs/management/sprint4/plan.json`. This matrix records database invariants implemented in migrations and the regression seams that exercise them. It is not a Jira status report or peer approval.

| Data | Database invariant | Access boundary | Regression evidence |
|---|---|---|---|
| Profiles and courses | Profile owner FK; course code PK; unique course name; unique array tags at the API boundary; GIN indexes for courses and subjects | Published profiles are discoverable; private credential evidence remains owner/admin only | `test_learning.py`; `test_migrate.py`; `test_prod_schema_compat.py` |
| Credentials | Mentor FK; allowed kinds/states; one pending credential per mentor/kind; decided rows require reviewer, timestamp and reason | Mentor submits/reads own claims; admin makes decisions; derived status omits evidence | `test_admin.py`; `test_learning.py` |
| Bookings | Slot/user FKs; exclusion constraint prevents overlapping mentor availability; partial unique index allows one confirmed booking per slot | RLS and service authorization scope rows to participants | `test_booking.py`; `test_auth_booking_regression.py` |
| Workspaces and revisions | One workspace per booking; positive `(workspace_id, version)` key; revision source-version FK; one pending revision per workspace; asset request/source-version FKs | Participant RLS; writes bind author/requester to authenticated identity | `test_learning.py`; `test_migrate.py` |
| Resources and moderation | Resource mentor/course FKs; unique storage key; one report per resource/reporter; report/resource/user and action/admin FKs; action constrained to dismiss/hide/restore/remove | Active resources are public; owner/admin visibility and admin-only audit decisions | `test_resources.py`; `test_resource_storage.py` |
| Reviews and reputation | One review per booking; booking and participant FKs; each rating is 1–5; completed booking required by insert policy | Learner/mentor see participant review; aggregate function exposes totals without other learners' rows | `test_reviews_progress.py` |
| Progress | Derived from confirmed bookings whose workspace is completed; revision assets are counted through their workspace booking | Query is scoped to the authenticated user's own bookings under RLS | `test_reviews_progress.py` |

## Repeatable checks

Run from `backend/` against the guarded disposable `mentora_pa3_test` database:

```bash
uv run pytest -q tests/test_migrate.py tests/test_prod_schema_compat.py tests/test_booking.py tests/test_auth_booking_regression.py tests/test_learning.py tests/test_resources.py tests/test_reviews_progress.py
```

The suite includes blank-schema concurrent migration, repeated migration against the data-lane schema, index-plan checks, cross-user access checks, booking races, restart persistence, resource moderation, multiple-review aggregation, timezone-aware session duration and cancellation exclusion. Record actual output in the Sprint 4 evidence report after running; no result is implied by this matrix.

## Explicit limits

- The review API is create-only. Review edits are not part of the current UC-08 main flow; no edit capability or moderation effect on reputation is claimed.
- Progress hours are elapsed `ends_at - starts_at` for completed sessions, converted to hours and rounded to two decimals. The database stores `timestamptz`; display timezone conversion belongs to the client.
- Rescheduling is not implemented. The booking invariant covers hold, confirm, cancel/reopen and concurrent single-winner behavior.
- Human peer PR approval and Jira status/evidence updates remain human-owned.
