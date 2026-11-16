# Quickstart: Validate the data foundation

This is the planned validation path after implementation. Use local PostgreSQL and the disposable test database only. Do not point tests or imports at `mentora_s4` or a production Supabase project.

## Prerequisites

- Python environment managed by `uv` and backend dependencies installed.
- Local PostgreSQL from `compose.yaml` running on the configured development port.
- The source files under `Data/raw/` available locally. They contain personal data; keep reports aggregate-only.
- A reviewed status mapping and approval for any external source data that will be published.

## Start the local stack

From the repository root:

```bash
uv run --project backend python scripts/setup.py
```

This prepares the local database and project dependencies. The import dry-run does not require or target the hosted Supabase database.

## Run import validation

From the repository root, first run the dry-run contract:

```bash
uv run --project backend python scripts/import_data_foundation.py \
  --dry-run \
  --roster "Data/raw/user.csv" \
  --tutors "Data/raw/tutor.csv" \
  --classes "Data/raw/course.csv"
```

Expected summary: 1,811 roster rows, 420 tutor rows, 518 class rows, 248 open and 270 assigned class rows after the approved mapping, and 11 unknown graduation years. The report contains no personal values or salary values. Any unmapped subjects, levels, or areas appear as review issues.

Only after reviewing the dry-run and source permissions, apply to the local development database explicitly:

```bash
uv run --project backend python scripts/import_data_foundation.py \
  --apply \
  --approve-status-mapping \
  --roster "Data/raw/user.csv" \
  --tutors "Data/raw/tutor.csv" \
  --classes "Data/raw/course.csv"
```

Run the same command again and confirm it reports unchanged/idempotent rows without duplicating records. Resource inventory/upload is a separate story; do not transfer local materials to R2 until source and redistribution review is complete.

## Recorded validation

Dry-run against the real source files on 2026-11-16:

```text
roster:  input 1811, valid 1811, rejected 0
tutors:  input 420,  valid 420,  rejected 0, unknown graduation years 11
classes: input 518,  valid 518,  rejected 0
status totals: open 248, assigned 270
issues: one invalid_subject (row 23, class listing "Tin tuyển dụng")
```

The report contains no names, student numbers, emails, addresses, salary values or source URLs. The real-data apply to an isolated non-production database remains gated on data-owner approval of the status mapping and source/privacy review; synthetic fixtures cover the apply path in `backend/tests/test_data_import.py`.

## Run automated checks

From the repository root:

```bash
cd backend
uv run ruff check .
uv run ruff format --check .
uv run pytest -q tests/test_data_foundation.py tests/test_data_import.py tests/test_data_rls.py
uv run pytest -q
```

The focused tests must cover clean migration, migration re-run, role backfill, source-key idempotency, no salary persistence, `0` graduation-year handling, taxonomy issue reporting, application/claim races, batch rollback safeguards, and RLS access as `mentora_app` for both owners and outsiders.

## Optional local application check

After migrations and seed setup:

```bash
cd ..
uv run --project backend python scripts/dev.py --reload
```

Use the existing learner/mentor demo accounts to exercise `/api/mentors`; verify the additive profile ID/claim fields and existing matching fields. Use an administrator test identity for import and roster operations. Stop the stack with Ctrl-C.

## Hosted Supabase rehearsal

Do not run this step without an explicitly configured isolated Supabase project and an approved deployment owner. Apply the same `backend/migrations/` files using the dedicated migration connection, verify grants and RLS through the restricted runtime role, and confirm no migration file is also being applied by the Supabase CLI. Use a staging project with synthetic data only; never use roster or third-party real-person data before legal/source review.
