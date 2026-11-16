# Quickstart: verify the as-built schema and reconciliation

This runbook proves that `spec.md` matches the database the migrations produce. It runs locally only; the live project is read-only inventory, and any DDL stays behind the spec-004 gate.

## Prerequisites

- `uv`, `psql` client, and the local PostgreSQL from `compose.yaml` (`docker compose up -d --wait db`).
- The test database is always `mentora_pa3_test`; never point these checks at Supabase or `mentora_s4`.
- `Data/raw/user.csv`, `Data/raw/tutor.csv`, `Data/raw/course.csv`.

## 1. Rebuild the local test schema

```bash
cd backend
DATABASE_URL="postgresql://postgres@127.0.0.1:55440/mentora_pa3_test" MENTORA_DEMO_AUTH=0 \
  uv run python -c "from mentora.core.db import migrate; migrate(); migrate()"
```

Expected: two runs succeed, proving the corrections are idempotent.

## 2. Compare the table set with the contract

```bash
psql "postgresql://postgres@127.0.0.1:55440/mentora_pa3_test" -Atc \
  "select tablename from pg_tables where schemaname='public' order by 1"
```

Compare with `contracts/schema-inventory.md`. Expected: 27 tables, no extras, no missing names (007/008/009 trim tables and columns; `class_private_details` is merged into `classes`).

## 3. Check RLS and privacy

```bash
psql "postgresql://postgres@127.0.0.1:55440/mentora_pa3_test" -c \
  "select tablename from pg_tables where schemaname='public' and rowsecurity=false"
psql "postgresql://postgres@127.0.0.1:55440/mentora_pa3_test" -c \
  "select tablename,policyname,roles from pg_policies where schemaname='public' and tablename in ('student_directory','class_private_details')"
```

Expected: zero tables without RLS; policies for the roster and private details are admin/requester-only (no `mentora_app` public read).

## 4. Check key types and absent objects

```bash
psql "postgresql://postgres@127.0.0.1:55440/mentora_pa3_test" -c \
  "select table_name,column_name,data_type from information_schema.columns
   where table_schema='public' and (table_name,column_name) in
   (('mentor_profiles','id'),('mentor_profiles','user_id'),('classes','area_id'),
    ('bookings','class_id'),('class_applications','mentor_id'),('areas','id'))"
psql "postgresql://postgres@127.0.0.1:55440/mentora_pa3_test" -c \
  "select tablename from pg_tables where schemaname='public'
   and tablename in ('credentials','credential_decisions','application_events',
     'courses','oauth_states','signup_tickets','identities','mentor_areas',
     'auth_identities','mentor_profile_claims','class_applications','resources')"
```

Expected: the key columns match `contracts/schema-inventory.md`; the second query returns zero rows (those objects are documented as absent).

## 5. Check the no-salary rule

```bash
psql "postgresql://postgres@127.0.0.1:55440/mentora_pa3_test" -c \
  "select table_name,column_name from information_schema.columns
   where table_schema='public'
     and (column_name ilike '%lương%' or column_name ilike '%salary%')"
```

Expected: zero rows.

## 6. Run the catalogue test and the contract suites

```bash
cd backend
uv run pytest tests/test_schema_catalog.py -q
uv run pytest tests/test_booking.py tests/test_learning.py tests/test_data_foundation.py -q
```

Expected: the catalogue test fails on any table/type/RLS drift; the contract suites pass.

## 7. Verify the data mapping with a dry-run

```bash
uv run --project backend python scripts/import_data_foundation.py --dry-run \
  --roster Data/raw/user.csv --tutors Data/raw/tutor.csv --classes Data/raw/course.csv
```

Expected: 1,811 roster; 420 tutors with 11 unknown graduation years; 518 classes with `{open: 248, assigned: 270}`; issues contain row numbers and codes only, with no names, emails, addresses or salaries.

## 8. Read-only live inventory (optional)

```bash
export MENTORA_DATABASE_URL='postgresql://…:5432/postgres?sslmode=require'
export MENTORA_SUPABASE_REF='<ref>'
uv run --project backend python scripts/db_ops.py inventory --confirm-ref "$MENTORA_SUPABASE_REF"
```

Compare the live object list with `contracts/schema-inventory.md`. Differences are evidence for the reconciliation table, not permission to change anything.

## 9. Live corrections (gated)

If step 8 reveals a defect that the migrations do not cover:

1. Record the decision with `contracts/reconciliation-record.md`.
2. Rehearse the correction on a non-production database, twice, and rerun steps 2–6.
3. Take a verified backup and prove restore.
4. Obtain written owner approval naming the project ref and affected objects.
5. Only then apply, under the gate in `specs/004-supabase-schema-reset/quickstart.md`.

## 10. Final checks

```bash
git diff --stat frontend/
```

Expected: empty.

## Evidence (2026-11-16, local `mentora_pa3_test`)

| Check | Result |
|---|---|
| `migrate()` twice | both runs succeed; catalogue snapshot identical |
| Public table set | 27 tables, matches `contracts/schema-inventory.md` (4 tables trimmed by 007, class details merged by 009) |
| RLS | 0 tables without `rowsecurity` |
| Key types | `mentor_profiles.id` uuid, `user_id` text, `classes.area_id` uuid, `bookings.class_id` uuid, `class_applications.mentor_id` text, `areas.id` uuid |
| Absent objects | `credentials`, `credential_decisions`, `application_events`, `courses`, `oauth_states`, `signup_tickets`, `identities`, `mentor_areas`, `mentor_contact`, `mentor_credential_status` → 0 rows |
| Salary columns | 0 |
| `Data/raw` dry-run | roster 1811/1811; tutors 420/420 with 11 unknown years; classes 518/518; `{open: 248, assigned: 270}`; issues contain only `row_number`, `entity`, `field`, `code` |
| Local apply | 1,811 roster, 420 external profiles, 420 placeholder accounts, 420 mentor role rows, 0 roster-created accounts, 248 open / 270 assigned, 0 published imports |
| RLS probes as `learner-tri` | roster 0, provenance 0, draft/unapproved profiles 0; a temporarily published+approved import is visible (probe rolled back) |
| Catalogue test | `uv run pytest tests/test_schema_catalog.py tests/test_migrate.py -q` → 14 passed |
| Contract suites | booking, learning, data-foundation pass |
| Live inventory | not run — no Supabase credentials in this session; step 8 remains unticked |
| Known red tests | `backend/tests/test_directory_api.py` (5) belong to spec 003's unwired directory router; unchanged by spec 005 |
| Frontend | `git diff --stat frontend/` empty |

## Final command evidence

```text
cd backend
uv run ruff check .            → All checks passed!
uv run ruff format --check .   → 46 files already formatted
uv run pytest tests/test_schema_catalog.py tests/test_migrate.py \
  tests/test_booking.py tests/test_learning.py tests/test_data_foundation.py \
  tests/test_data_import.py tests/test_claims_applications.py \
  tests/test_schema_rebuild.py tests/test_db_ops.py -q
  → 93 passed
uv run pytest -q               → 93 passed, 5 failed (all in tests/test_directory_api.py)
git diff --stat frontend/      → empty
```

The five failures are the spec-003 directory router tests; the router is not wired in `backend/mentora/main.py`, so they are out of scope here and were red before this feature.

## Local wipe + rebuild rehearsal (2026-11-16)

Executed against the disposable `mentora_pa3_test` only, never Supabase:

```text
db_ops wipe --confirm-ref local-test        → preview: 27 tables + 1 view + 2 routines
db_ops wipe --confirm-ref local-test --apply → "wipe complete: public schema is empty"
db_ops inventory                             → "public objects: 0"
migrate()                                    → applied 001–006
db_ops inventory                             → 30 objects: 27 tables + 1 view + 2 routines
pytest test_schema_catalog.py test_migrate.py → 14 passed
```

Catalogue seed after rebuild: subjects 29, teaching_levels 27, areas 34, subject_aliases 37, level_aliases 27, area_aliases 38. User data: 0 rows (reset).

## Supabase live rebuild (2026-11-16, project `kidjaysagpuczvapgiiw`)

Owner approved wiping the current data as disposable.

```text
inventory before → 30 objects (incl. live-only courses, credentials,
                   credential_decisions, identities, oauth_states,
                   signup_tickets, mentor_contact, mentor_credential_status)
backup           → ~/mentora-backups/supabase-pre-wipe.dump (79K, 26 table-data entries)
wipe --apply     → "wipe complete: public schema is empty"
migrate()        → 001–006 applied
inventory after  → 27 tables + 1 view + 2 routines
checks           → 0 tables without RLS; 0 salary columns;
                   subjects 29, levels 27, areas 34;
                   pg_has_role('postgres','mentora_app','SET') = true
user data        → 0 rows (intentional reset)
```

The live-only objects from the supplied diagram were dropped because spec 005 records them as absent. The pre-wipe dump remains available if they are ever needed.

## Supabase data load (2026-11-16)

The direct importer takes ~200 ms per round trip (≈10k statements) over the pooler, so the load was done as: apply locally into a disposable `mentora_import` database, then copy the non-empty tables data-only in FK order.

```text
local apply: roster 1811, tutors 420, classes 518, {open: 248, assigned: 270}
copy order: catalogues → import_batches/issues → users/roles → profiles/provenance
            → taxonomy joins → roster → classes/private details → class joins
Supabase after copy:
  roster 1811, external profiles 420, placeholder users 420, mentor roles 420
  classes 518 (open 248, assigned 270), published imports 0
  batches 3, issues 532
  roster-created accounts 0, salary columns 0, tables without RLS 0
  external profiles without provenance 0, classes without private details 0
```

## Column trim (2026-11-16)

`008_trim_unused_columns.sql` drops three columns no code reads:

```text
student_directory.verified_user_id  (no verification flow)
import_issues.resolved              (never updated)
teaching_levels.sort_order          (never read)
```

After applying to Supabase: 28 tables, 0 without RLS, roster 1.811, profiles 420,
classes 518 (248 open / 270 assigned), issues 532. The three columns are absent.

## Class details merge (2026-11-16)

`009_merge_class_details.sql` merges `class_private_details` into `classes` and adds the `class_listings` view.

```text
Supabase after 009:
  tables 27, views 1, RLS gaps 0
  roster 1811, external profiles 420
  classes 518 (248 open / 270 assigned)
  class_private_details absent
  class_listings columns: id, status, area_id, delivery_mode, sessions_per_week,
    minutes_per_session, schedule_summary, created_at, updated_at, subjects, levels
  as mentora_app learner: base classes = 0, class_listings open = 248
```

## Mentor profile contact columns (2026-11-16)

`010_mentor_profile_contact.sql`:

```text
source_note -> bio (merged, then dropped)
dropped: school_level, subjects[], delivery_mode
kept:    courses[] (legacy API field)
added:   email text, generated as <name-slug>@gmail.com
```

Supabase after 010: 420 profiles, 420 non-empty `bio`, 420 `@gmail.com` emails,
0 removed columns, `courses` still present. Roster 1.811 and classes 518
(248 open / 270 assigned) unchanged. Roles stay learner/mentor/admin.

## Source columns removed (2026-11-16)

`011_drop_source_columns.sql` drops:

```text
mentor_profiles.origin
mentor_profile_sources.source, source_url
classes.source, source_url
import_batches.source
subject_aliases.source, level_aliases.source, area_aliases.source
```

Idempotency is now `mentor_profile_sources.source_id` (unique),
`classes.source_id` (unique) and `import_batches.file_checksum`.

Supabase after 011: 0 source/source_url/origin columns; 420 profiles and
provenance rows; 518 classes (248 open / 270 assigned); 1,811 roster;
`class_listings` still returns 248 open rows.

## Class context columns removed (2026-11-16)

`012_drop_class_context.sql` drops `classes.student_context` and
`classes.source_status`. The coarse `classes.status` still holds
`open|assigned`; the raw scraped label and student information are no longer
stored.

Supabase after 012: both columns absent; classes 518 (248 open / 270 assigned);
`class_listings` still returns 248 open rows; roster 1,811 unchanged.

## Class delivery columns removed (2026-11-16)

`013_drop_class_delivery.sql` drops `classes.delivery_mode` and
`classes.minutes_per_session`, then recreates `class_listings` without them.

Supabase after 013: both columns absent; classes 518 (248 open / 270 assigned);
`class_listings` columns are `id, status, area_id, sessions_per_week,
schedule_summary, created_at, updated_at, subjects, levels`; it returns 248
open rows. The schedule summary still carries "N buổi/tuần · M phút/buổi".


## Ordered mentor view (2026-11-16)

`014_mentor_profiles_ordered_view.sql` adds `mentor_profiles_ordered` with column
order `id, name, email, user_id, bio, courses, published, occupation, school,
major, graduation_year, publication_state, review_state, first/last batch,
created_at, updated_at`. `security_invoker=true` keeps RLS: privileged owner
sees 420 rows, a learner sees 0 (all imported profiles are draft).
