# S4-27 / SCRUM-79 — Resource, review and moderation migration evidence

Owner: Dat Nguyen · Reviewer: Van Phu Duc (pending review) · Edited by: Dat Nguyen

Checked: 2026-11-18. Tests ran against the disposable PostgreSQL database `mentora_pa3_test` configured by `backend/tests/conftest.py`.

## Implementation references

- `backend/migrations/009_resources.sql` adds course-tagged resources, reports and auditable moderation actions with foreign keys, uniqueness, checks, indexes and RLS. Incompatible legacy resource tables are renamed to `legacy_*`.
- `backend/migrations/009_reviews_progress.sql` adds per-booking reviews, three 1–5 rating constraints, completion/participant policies and the `mentor_reputation(text)` aggregate.
- `backend/mentora/features/resources/` and `backend/mentora/features/reviews/` contain the API, authorization services and repositories.
- `specs/008-resource-review-migration/` records the feature schema decisions and remaining proof limits.

## Acceptance evidence

| Requirement | Evidence / status |
|---|---|
| Duplicate and ineligible reviews rejected | `backend/tests/test_reviews_progress.py` covers duplicate review rejection, incomplete-session rejection, wrong role and wrong learner. |
| Three rating dimensions constrained to 1–5 | API validation tests exercise out-of-range scores; migration checks constrain all three stored dimensions. |
| Resource, report and moderation relationships valid | `backend/tests/test_resources.py` covers reports tied to resources, wrong-resource moderation rejection, admin boundaries and audit rows. Database FKs also connect resources to mentors/courses, reports to resources/reporters, and moderation actions to resource/optional report/administrator. |
| Reputation query defined | `mentor_reputation(text)` returns review count, per-dimension averages, average of each review's three scores and zeroes for no reviews. Current tests verify the one-review fixture; multiple-rating arithmetic is not separately covered. |
| Preserve existing booking/workspace rows | Migration SQL is additive and does not alter PA3 booking or S4-17 workspace tables. **No direct migration-over-existing-booking/workspace regression test is present in the current test tree**, and no historical PA3 snapshot was used. Acceptance remains unverified. |
| Rollback limitations | No down migration exists. Removing resource/review/moderation schema after data is written would require an explicit retention decision. No production rollback was attempted. |

## Checks run

Commands run from `backend/`:

```powershell
uv run pytest -q tests/test_resources.py tests/test_reviews_progress.py
uv run ruff check .
uv run ruff format --check .
uv run pytest -q
```

Results:

- Targeted resource/review tests: **19 passed**, 1 Starlette/httpx deprecation warning, 18.24s.
- Ruff check: **All checks passed**.
- Ruff format check: **78 files already formatted**.
- Full backend suite: **174 passed**, 1 warning, 100.03s.

The tests use synthetic fixtures in the disposable test database; they do not establish preservation on a historical PA3 database. No production/demo database was touched.

## Handoff status

The resource/review schema and API tests pass. Direct proof of migration preservation over existing booking/workspace rows remains missing. Multiple-rating aggregate arithmetic and a historical PA3 snapshot also remain unverified. Reviewer: Van Phu Duc (pending); Jira status/evidence update pending. No commit or push was made.
