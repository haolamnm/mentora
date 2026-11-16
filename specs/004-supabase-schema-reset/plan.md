# Implementation Plan: Supabase schema reset and rebuild

**Branch**: `design_data` | **Date**: 2026-11-16 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `specs/004-supabase-schema-reset/spec.md`

## Summary

One-time, rehearsed, destructive rebuild of the `public` schema on the managed Supabase project, followed by a controlled reload of the three supplied CSVs. The rebuild keeps every table, column and response the current FastAPI service reads (frontend untouched) and represents the merged data design as additive tables plus nullable columns. Existing migrations `001`–`004` are completed and reconciled; `005`–`006` are added; `007` role cleanup stays unapplied. Imported tutors share `mentor_profiles`, each backed by a placeholder `users` row that a real account can claim atomically. All work is additive in the repository; the live wipe is a separate gate after a verified rehearsal.

## Technical Context

**Language/Version**: Python 3.14 (pinned by `backend/.python-version`; project requires >=3.11)

**Primary Dependencies**: FastAPI, psycopg 3, PostgreSQL 15+ (Supabase), uv, pytest, ruff; host tools `psql`, `pg_dump`, `pg_restore`

**Storage**: Managed Supabase PostgreSQL, schema `public`; object storage is not touched by this feature

**Testing**: pytest against the disposable local `mentora_pa3_test` database (`backend/tests/conftest.py`, compose PostgreSQL on `127.0.0.1:55440`); rehearsal checks against a second managed project

**Target Platform**: Linux/macOS/Windows operator host talking to Supabase over the session pooler (port 5432, `sslmode=require`); FastAPI on Vercel

**Project Type**: Web service (Next.js client + FastAPI API) plus operational CLI scripts

**Performance Goals**: Import 2,749 source rows in one run; discovery queries keep the existing under-one-second target from `specs/003-supabase-data-model`

**Constraints**: No Docker for the Supabase reset path; no frontend change; no transaction-mode pooler for migration/import; RLS enabled on every `public` table; single migration runner (`mentora.core.db.migrate`); `mentora_app` least privilege; legacy `users.role` retained; no salary, roster identifiers, addresses or connection strings in reports

**Scale/Scope**: 1,811 roster rows, 420 tutor rows (420 profiles + 420 placeholder accounts), 518 classes; one-time operation

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Check | Result |
|---|---|---|
| 1. Human peer mentor is the instructional authority | Imported data is listing/profile data only; no AI tutor behaviour is added | PASS |
| 2. Meowtor AI is a booster/logistics assistant | No AI feature or prompt is introduced | PASS |
| 3. Two-person private workspace | Workspace tables are rebuilt unchanged and remain RLS-protected; no recording or new sharing | PASS |
| 4. Universal academic inclusivity | Catalogues cover grades 1–12, preschool, exam prep and languages from the supplied data | PASS |
| 5.1 RLS protects private data | Every `public` table gets RLS; roster, private class details and source provenance have no client policy | PASS (enforced by FR-015, FR-028–FR-030) |
| 5.2 No personal data in public training corpora | No corpus or AI export is added | PASS |
| 5.3 Zero-cost architecture | Supabase Free tier, private R2 for later materials, no paid tooling | PASS |
| Stack boundaries | Backend/Supabase only; `frontend/` is not modified | PASS |
| Amendment protocol | No constitutional change proposed | PASS |

No violations; Complexity Tracking stays empty.

## Project Structure

### Documentation (this feature)

```text
specs/004-supabase-schema-reset/
├── plan.md              # this file
├── research.md          # Phase 0 decisions
├── data-model.md        # Phase 1 entity/relationship design
├── quickstart.md        # Phase 1 rehearsal and verification runbook
├── contracts/
│   ├── import-cli.md    # import command + report contract
│   ├── access-control.md# role/RLS access matrix
│   └── api-compat.md    # endpoints that must keep working
└── tasks.md             # Phase 2 output (not created here)
```

### Source Code (repository root)

```text
backend/
├── migrations/
│   ├── 001_baseline.sql                  # unchanged: users, sessions, slots, bookings, role
│   ├── 002_learning.sql                  # unchanged: mentor_profiles, workspace, revision
│   ├── 003_data_foundation.sql           # unmerged: identity, catalogues, aliases, import audit
│   ├── 004_tutor_directory_classes.sql   # unmerged: provenance, roster, classes, taxonomy joins
│   ├── 005_claims_applications.sql       # NEW: claims, applications, bookings.class_id
│   └── 006_resources.sql                 # NEW: resource metadata
├── mentora/
│   ├── core/db.py                        # migration runner (unchanged)
│   ├── features/admin/imports.py         # import service (edit: placeholders, splitting, area)
│   ├── features/directory/repository.py  # import SQL (edit: placeholders, claims, classes)
│   └── features/directory/                # read models for discovery (kept compatible)
├── tests/
│   ├── test_data_foundation.py           # catalogue/role/RLS foundation
│   ├── test_data_import.py               # import, provenance, privacy, idempotency
│   ├── test_claims_applications.py       # NEW: claim + application concurrency
│   └── fixtures/data_foundation/         # small synthetic CSV fixtures
scripts/
├── db_ops.py                             # NEW: inventory/backup/write-guard helpers (no Docker)
└── import_data_foundation.py             # existing CLI (unchanged interface)
frontend/                                 # UNCHANGED — verified by git diff
```

**Structure Decision**: Keep the existing Client–Server, Service Layer and Repository layout. Schema work lives only in `backend/migrations/`; operator tooling lives in `scripts/`; no new service or router is introduced by this feature except what `005`/`006` already require.

## Complexity Tracking

No constitution violations.

## Phase 0: Research decisions

See [research.md](./research.md). Key decisions:

1. **Two execution gates** — Phase A (repo + rehearsal) is the default; Phase B (live wipe) needs written owner approval, a data classification, and a verified restore rehearsal.
2. **Backup-first tooling on the host** — `pg_dump`/`pg_restore`/`psql` via `scripts/db_ops.py`, never through Docker; refusals for the demo database and for a missing project-ref guard.
3. **Wipe by object enumeration** — drop views, materialized views, tables, routines and user types owned by `public`, excluding extension-owned objects; no `DROP SCHEMA public CASCADE`.
4. **Keep the repo's data-foundation naming** — `mentor_profile_sources` (not source columns on the profile), `origin`/`occupation`/`public_name` (name is a read projection of `users.name`, authoritative source is `users.name`), `class_private_details`, `mentor_profile_areas`; this supersedes the older draft naming while satisfying the same requirements.
5. **Placeholder accounts** — every imported tutor gets a deterministic placeholder `users` row (`ext-<source>-<source_id>`) plus a `user_roles` mentor row; `mentor_profiles.user_id` points at it; `published=false`, `publication_state='draft'`, `review_state='pending'`.
6. **Claim as an audited request plus one atomic transfer** — `mentor_profile_claims` records the request lifecycle; `claim_mentor_profile(placeholder, claimant)` performs the ownership move and placeholder deletion in one transaction, refusing when the placeholder has identities, slots, bookings or credentials, or the claimant already owns a profile. The `credentials` table does not exist today; the check is written against a guarded presence test so it extends when that table lands.
7. **Applications** — `class_applications.mentor_id text` references `mentor_profiles(user_id)`, `UNIQUE (class_id, mentor_id)`, a partial unique index for accepted rows, and `bookings.class_id uuid` nullable referencing `classes(id)`.
8. **Resources** — metadata only, `location_kind in (r2_object, external_url)` with exactly one location, nullable subject/level, `review_state`/`publication_state`, RLS and no client write before review.
9. **Role cleanup stays unapplied** — no `007_role_cleanup.sql` is added; `users.role` remains until consumers move to `user_roles`.
10. **Catalogue completeness driven by the report** — keep the seed in `003` (unmerged), extend aliases for observed synonyms and `TPHCM` variants, split multi-value cells on comma, `+` and spaced `-`, and re-run the dry-run until unmapped labels are approved.
11. **Idempotency with audit honesty** — a batch short-circuits only when the same checksum previously completed with no issues; a `partial` batch re-runs so added aliases can resolve it.
12. **Data API stays off** — public-key exposure is prevented at the project level (Data API disabled) and proven by RLS as `mentora_app`; the verification step documents both.

## Phase 1: Design artifacts

- [data-model.md](./data-model.md) — entities, columns, constraints, state transitions, import mapping.
- [contracts/import-cli.md](./contracts/import-cli.md) — command surface, JSON report shape, exit codes, privacy rules.
- [contracts/access-control.md](./contracts/access-control.md) — table-by-role matrix, RLS policy intent, public projection rules.
- [contracts/api-compat.md](./contracts/api-compat.md) — endpoints and response fields that must not change.
- [quickstart.md](./quickstart.md) — rehearsal, wipe, rebuild, import, verification.

## Post-design Constitution re-check

| Gate | Post-design result |
|---|---|
| Human mentor authority | PASS — no AI behaviour added |
| Workspace privacy | PASS — workspace tables reshaped identically and keep RLS |
| RLS on all `public` tables | PASS — `004` + `005` + catalogue policies close the gaps found in `001`–`003` |
| Frontend contract | PASS — `frontend/` diff must be empty; compatibility covered by `contracts/api-compat.md` |
| Zero cost / no Docker | PASS — host client tools and Free-tier Supabase only |

## Risks and mitigations

| Risk | Mitigation |
|---|---|
| Backup is unreadable after deletion | `pg_restore --list` plus a full restore into the rehearsal project before Phase B |
| Placeholder accounts counted as real users | Deterministic `ext-` prefix and an explicit “real accounts” filter in statistics and admin views |
| Missing column or retyped column breaks the API | Existing test suites plus `contracts/api-compat.md` smoke checks on the rebuilt rehearsal |
| Alias gaps leave listings unclassified | Report-driven alias additions; import refuses to invent catalogue entries |
| RLS gap exposes roster or private details | Table-by-role matrix, `mentora_app` probes, Data API disabled |
| Live project confused with rehearsal | `scripts/db_ops.py` requires an explicit project-ref confirmation and refuses `mentora_s4` |
