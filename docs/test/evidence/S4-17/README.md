# S4-17 / SCRUM-69 — Workspace and revision-asset migration evidence

Owner: Dat Nguyen · Reviewer: Van Phu Duc (pending review) · Edited by: Dat Nguyen

Checked: 2026-11-18. This record uses existing migrations, ERD and tests; no `.py` source was changed.

## Existing schema and indexes

- `backend/migrations/002_learning.sql` creates `workspaces`, `workspace_versions`, `workspace_consents`, `revision_requests` and `revision_assets`, with booking/user/source-version foreign keys, unique workspace per booking, version keys and RLS.
- `backend/migrations/008_workspace_indexes.sql` adds `workspace_versions_author_idx` and `revision_requests_workspace_created_idx`.
- The learning data model is shown in `docs/analysis-and-design/software_architecture_document.md` §6.1.

## Existing test coverage

- `test_concurrent_migrations_from_a_blank_schema` applies startup migrations from a cleared `public` schema; `test_learning_lookup_indexes_exist` checks both S4-17 index names.
- `test_history_lists_saved_versions_newest_first`, `test_history_and_sync_are_participants_only` and `test_cancelled_booking_closes_history_and_polling` verify history and participant lifecycle.
- `test_learning_rls_hides_private_rows_and_rejects_forged_writes` verifies another learner cannot read workspace, version, consent, request or asset rows and can’t forge consent writes.

Commands run from `backend/`:

```powershell
uv run pytest -q tests/test_migrate.py tests/test_workspace_sync.py tests/test_learning.py
```

Result: **43 passed**, 1 Starlette/httpx deprecation warning, 40.40s.

## Acceptance gaps

- Migration startup from an empty application schema and index existence are tested. No test runs `EXPLAIN` to prove that the history and rate-limit queries actually choose those indexes.
- Migrations use idempotent `IF NOT EXISTS`/replace patterns and the blank-schema migration test runs concurrent startup; there is no dedicated S4-17 replay test over a populated historical PA3 database.
- Reviewer and Jira evidence update remain pending. No commit or push was made.
