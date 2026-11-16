# Quickstart: rehearse, reset and rebuild Supabase

This is the validation runbook. Run every step on the rehearsal project first. The live project is Phase B and needs written owner approval before step 6.

## Prerequisites

- Host tools: `psql`, `pg_dump`, `pg_restore` (client only; no PostgreSQL server needed), `uv`.
- Verified tool versions (2026-11-16): `psql (PostgreSQL) 17.x`, `pg_dump (PostgreSQL) 17.x`, `pg_restore (PostgreSQL) 17.x`, `uv 0.9.x`. Record the local output of `psql --version`, `pg_dump --version`, `pg_restore --version` and `uv --version` with the PR evidence.
- No Docker for any step in this runbook. Docker is only used for the separate local pytest database (`compose.yaml`), never for the Supabase reset, backup or import.
- Two managed projects: `REHEARSAL` and `MAIN`. Record both project refs and database names.
- Connection string in the environment only:

```bash
export MENTORA_DATABASE_URL='postgresql://postgres.<ref>:<password>@<pooler-host>:5432/postgres?sslmode=require'
export MENTORA_IMPORT_DATABASE_URL="$MENTORA_DATABASE_URL"
export MENTORA_SUPABASE_REF='<ref>'
```

Use the session pooler (port 5432) with `sslmode=require`. Never the transaction pooler (6543). Never paste credentials into a command, a file in the repo, or a chat message.

Local checks use `backend/tests` with the disposable `mentora_pa3_test` database from `compose.yaml`. Tests never point at Supabase.

### Pre-flight baseline (recorded before the reset)

```bash
git diff --stat frontend/        # empty
cd backend && uv run pytest -q   # all tests pass on mentora_pa3_test
```

Record the actual command output here with the Phase A evidence. Any failure at baseline must be fixed or explained before the rebuild is judged.

## 1. Inventory (no writes)

```bash
uv run --project backend python scripts/db_ops.py inventory --confirm-ref "$MENTORA_SUPABASE_REF"
```

Expected: one line per table with its row count, plus a saved inventory file outside the repository. Confirm the table list matches `data-model.md` and that `public` contains no extension-owned surprises.

## 2. Backup and prove it restores

```bash
uv run --project backend python scripts/db_ops.py backup --confirm-ref "$MENTORA_SUPABASE_REF" --out ~/mentora-backups/pre-wipe.dump
pg_restore --list ~/mentora-backups/pre-wipe.dump | head
uv run --project backend python scripts/db_ops.py restore-check --dump ~/mentora-backups/pre-wipe.dump --into "$REHEARSAL_EMPTY_DATABASE_URL"
```

Expected: `pg_restore --list` shows every table; the rehearsal restore reproduces the inventory counts. If either fails, stop.

## 3. List what will be dropped

```bash
uv run --project backend python scripts/db_ops.py wipe --confirm-ref "$MENTORA_SUPABASE_REF"
```

The preview lists tables, views, materialized views, routines and user-defined types in `public`, excluding objects owned by extensions. Review the list with the owner.

## 4. Wipe the rehearsal project

```bash
uv run --project backend python scripts/db_ops.py wipe --confirm-ref "$MENTORA_SUPABASE_REF" --apply
uv run --project backend python scripts/db_ops.py inventory --confirm-ref "$MENTORA_SUPABASE_REF"
```

Expected: the second inventory returns zero `public` objects. `auth`, `storage`, `extensions` and `realtime` still exist; the `mentora_app` role still exists at cluster level.

## 5. Rebuild from the repository

Start the API once (or call the migration runner) with `DATABASE_URL` pointing at the rehearsal project:

```bash
DATABASE_URL="$MENTORA_DATABASE_URL" MENTORA_DEMO_AUTH=0 uv run --project backend python -c "from mentora.core.db import migrate; migrate()"
```

Expected:

- all tables from `data-model.md` exist, including `bookings.class_id` and `mentor_profile_claims`;
- `users.role` still exists;
- `007_role_cleanup.sql` is absent and nothing dropped that column;
- grants exist for `mentora_app`.

Verify RLS and schema:

```bash
psql "$MENTORA_DATABASE_URL" -c "select tablename from pg_tables where schemaname='public' and rowsecurity=false;"
psql "$MENTORA_DATABASE_URL" -c "select column_name from information_schema.columns where table_name='bookings' and column_name='class_id';"
psql "$MENTORA_DATABASE_URL" -c "select rolname from pg_roles where rolname='mentora_app';"
```

Expected: the first query returns zero rows; the other two return the column and role.

## 6. Dry-run the three files

```bash
uv run --project backend python scripts/import_data_foundation.py --dry-run \
  --roster Data/raw/user.csv --tutors Data/raw/tutor.csv --classes Data/raw/course.csv
```

Expected report:

- roster `input/valid = 1811/1811`
- tutors `input/valid = 420/420`, `unknown_graduation_years = 11`
- classes `input/valid = 518/518`
- `status_totals = {open: 248, assigned: 270}`
- `issues` contains only row numbers and label codes, with no names, emails, addresses or salaries.

Review every `unmapped_*` code. Add the missing alias to the catalogue seed, then repeat this step until the remaining issues are approved. Never auto-create a catalogue entry.

## 7. Apply on the rehearsal project

```bash
uv run --project backend python scripts/import_data_foundation.py --apply --approve-status-mapping \
  --roster Data/raw/user.csv --tutors Data/raw/tutor.csv --classes Data/raw/course.csv
```

Expected: `state='completed'`, 1,811 roster rows, 420 profiles and 420 placeholder accounts, 518 classes, zero stored salaries.

Spot-check:

```bash
psql "$MENTORA_DATABASE_URL" -c "select count(*) from student_directory;"
psql "$MENTORA_DATABASE_URL" -c "select count(*) from mentor_profiles where origin='external';"
psql "$MENTORA_DATABASE_URL" -c "select status,count(*) from classes group by status;"
psql "$MENTORA_DATABASE_URL" -c "select count(*) from users where id like 'ext-%';"
psql "$MENTORA_DATABASE_URL" -c "select count(*) from mentor_profiles p join users u on u.id=p.user_id where p.origin='external' and u.id like 'ext-%';"
```

Expected: 1,811 / 420 / (248 open, 270 assigned) / 420 / 420.

## 8. Prove idempotency

Run step 7 again with the same files.

Expected: `unchanged: true`, `inserted: 0`, `updated: 0`, and identical table counts. No duplicate profile for the same `(source, source_id)`.

## 9. Prove privacy

```bash
psql "$MENTORA_DATABASE_URL" -c "set role mentora_app; set mentora.user_id='learner-tri'; select count(*) from student_directory;"
psql "$MENTORA_DATABASE_URL" -c "set role mentora_app; set mentora.user_id='learner-tri'; select count(*) from mentor_profile_sources;"
psql "$MENTORA_DATABASE_URL" -c "set role mentora_app; set mentora.user_id='learner-tri'; select count(*) from mentor_profiles where publication_state<>'published' or review_state<>'approved';"
```

Expected: zero rows each. Also attempt a read with the Supabase publishable key on `/rest/v1/student_directory`; the Data API is disabled, so it must not return data.

## 10. Run the backend checks

```bash
cd backend
uv run ruff check .
uv run ruff format --check .
uv run pytest -q
```

Expected: all pass on `mentora_pa3_test`. This is the real proof that the rebuilt schema keeps the API contract.

## 11. Repeat on the live project (Phase B gate)

Only after the owner has signed off the target ref, classified the data as demo or real, and the rehearsal above passed end to end. Repeat steps 1–10 against `MAIN`, then take a post-rebuild backup:

```bash
uv run --project backend python scripts/db_ops.py backup --confirm-ref "$MENTORA_SUPABASE_REF" --out ~/mentora-backups/post-rebuild.dump
```

## 12. Final checks

```bash
git diff --stat frontend/          # must be empty
git status --short                 # no dumps, no .env, no Data/raw committed
```

- Scraped profiles remain `published=false` until source, rights and privacy approval is recorded.
- Both backups exist outside the repository.
- Free-tier project: note the pause-after-inactivity behaviour and how to resume it.
