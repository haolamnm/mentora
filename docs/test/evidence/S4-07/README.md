# S4-07 / SCRUM-59 — Profile, course and mentor-scope migration

Owner: Dat Nguyen · Reviewer: Van Phu Duc (pending review) · Edited by: Dat Nguyen

Date: 2026-11-17. This evidence describes repository state and checks run against the disposable PostgreSQL database `mentora_pa3_test`.

## Scope and implementation references

S4-07 covers FG1/FG2 and UC-01, UC-02, UC-06: versioned profile/course/mentor-scope schema changes that keep the PA3 booking slice intact.

- `backend/migrations/004_profiles_credentials.sql` adds `teaching_scope` and `out_of_scope` to `mentor_profiles`; creates and seeds `courses`; creates `credentials`; extends the user role constraint for administrators; and adds query/uniqueness indexes.
- `backend/mentora/features/auth/demo.py` seeds synthetic demo accounts and mentor profile data.
- `specs/004-mentor-profile/` contains related profile specification artifacts. No standalone S4-07 spec/plan/tasks set is present.
- `backend/schema.sql` is absent; the maintained schema source is the ordered SQL migration set.

## Acceptance evidence and gaps

| Requirement | Evidence / status |
|---|---|
| Versioned schema changes | Present in `backend/migrations/004_profiles_credentials.sql`. Migration is additive to profile/course/credential data and contains no `DROP` or rewrite of PA3 `slots`/`bookings`. |
| Apply to empty application schema | `test_concurrent_migrations_from_a_blank_schema` clears `public`, runs startup migrations concurrently and checks baseline tables (`users`, `slots`, `bookings`). It does not assert the new course/profile objects in that test, and does not create a new PostgreSQL database/role/extension from scratch. |
| Preserve existing PA3 booking rows | The migration source does not alter booking tables, but the current test suite has no dedicated pre-existing-booking fixture applied across migration 004. A historical PA3 snapshot was not used. Acceptance remains unverified. |
| Foreign keys, uniqueness and indexes | The migration defines credential user foreign keys; course primary key; one-pending-credential partial unique index; credential status/decision checks; credential mentor/status index; and GIN indexes for profile course/subject arrays. Existing tests exercise profile/credential behavior, but no current test asserts duplicate-course or duplicate-pending-credential rejection. |
| Query and profile behavior | `test_profiles.py` covers owner writes/reads, published-only public profile visibility, credential status, scope validation/deduplication and boundary access. `test_prod_schema_compat.py` re-applies migrations twice on a production-shaped profile schema and checks profile save/discovery. |
| Synthetic fixtures | Demo accounts include `mentor-hao`, learners and `admin-demo`; profile tests create additional synthetic users/credential rows. |
| Schema/ERD and rollback limitations | `backend/schema.sql` is absent. The ERD in `docs/analysis-and-design/software_architecture_document.md` omits courses and credentials. There is no down migration; dropping the added columns/tables or reverting the role constraint after use could lose stored data. No rollback procedure has been tested. |

## Checks run

Commands run from `backend/`:

```powershell
uv run pytest -q tests/test_migrate.py tests/test_profiles.py tests/test_auth_booking_regression.py tests/test_prod_schema_compat.py
uv run ruff check .
uv run ruff format --check .
```

Results:

- Targeted migration/profile/booking/compatibility tests: **24 passed**, 1 Starlette/httpx deprecation warning, 16.71s.
- Ruff check: **All checks passed**.
- Ruff format check: **78 files already formatted**.

These checks use only the disposable test database. They are not a migration rehearsal against a historical PA3 database snapshot.

## Handoff status

The repository implementation and focused regression suites exist, but direct proofs for preserving an already-populated PA3 booking through migration 004 and duplicate rejection are still missing. ERD/schema-source decision and rollback plan are also open. Reviewer: Van Phu Duc (pending). No commit or push was made.
