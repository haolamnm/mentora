# S4-10 evidence: authentication and booking regressions
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

Date: 2026-11-16 Asia/Ho_Chi_Minh. Revision before commit: `81aa8e0` (branch `chore/s4-10-auth-booking-regression`). Environment: local Docker PostgreSQL 17 on `127.0.0.1:55440`, Python 3.14 via uv, pytest.

## Added coverage
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

`backend/tests/test_auth_booking_regression.py` covers expired-session rejection on every protected route, hashed session storage, role denial without mutation, owner denial without mutation, expired-hold recovery, confirmed/cancelled booking persistence with slot release, overlap versus adjacent publication, two independent database connections racing a hold and a confirmation, and denied actions leaving rows unchanged.

## Commands and actual results
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

```bash
docker compose up -d --wait db
cd backend && uv run ruff check tests/test_auth_booking_regression.py
cd backend && uv run ruff format --check tests/test_auth_booking_regression.py
cd backend && uv run pytest -q tests/test_auth_booking_regression.py
cd backend && uv run pytest -q
cd backend && uv run ruff check . && uv run ruff format --check .
```

- Targeted run: `12 passed, 1 warning in 3.72s`.
- Full backend suite: `60 passed, 1 warning in 22.26s`.
- Ruff check: `All checks passed!`; format check: `36 files already formatted`.

## Red-capable check
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

A deliberate local mutation removed the learner-role guard from `BookingService.hold_slot`. The targeted parametrized case failed as intended:

```text
AssertionError: assert 200 == 403
1 failed, 2 passed, 1 warning in 1.23s
```

The mutation was reverted immediately; `git diff -- backend/mentora/features/booking/service.py` is empty. This check is not committed as a source change.

## Environment note
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

The existing `mentora_pa3_test` database had an older `mentor_profiles` schema without the `subjects` column, so `CREATE TABLE IF NOT EXISTS` could not repair it. The disposable test database was recreated with `DROP DATABASE IF EXISTS mentora_pa3_test WITH (FORCE)`; the demo database was not touched. This is a local test-environment reset, not a migration fix.

## Remaining gates
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

Human PR approval by a different teammate is still required. No Jira task is marked Done by this evidence alone.
