# Implementation Plan: Supabase-ready mentorship data foundation

**Branch**: `main` (feature slug: `003-supabase-data-model`; no ticket branch was created) | **Date**: 2026-11-15 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/003-supabase-data-model/spec.md`

## Summary

Add the tutor directory, class-request, application, roster, taxonomy, resource-metadata, and import-audit data model while preserving Mentora's existing FastAPI/PostgreSQL boundary. Supabase PostgreSQL is the target host, but the browser will not access the Supabase Data API directly. FastAPI remains the only application data path, resolves the authenticated principal, performs authorization and transactions, and sets the existing transaction-local `mentora.user_id` context before using RLS. Supabase Auth is the production login provider required by the constitution; its subject maps to the existing internal user. The synthetic cookie remains local/demo-only.

The current `users` table remains the canonical application-account table; do not add a parallel UUID `app_users` table or convert existing text IDs. Normalize permissions into `user_roles`, mapping existing scalar roles before updating service checks and RLS. Evolve the existing `mentor_profiles` table into the one profile entity for internal and imported tutors by adding a stable profile ID and optional owner, rather than creating a competing tutor table. Keep migration SQL in `backend/migrations/` as the single source of truth. Store reviewed resource files in a private Cloudflare R2 bucket, with metadata and object keys in PostgreSQL.

The initial import targets 1,811 roster rows, 420 tutor profiles, and 518 class requests. Study-file metadata covers 240 PDFs and one HTML file. No salary values, login secrets, raw CSV rows, or public roster data are stored.

## Technical Context

**Language/Version**: Python >=3.11, SQL for PostgreSQL 17; existing frontend is TypeScript/Next.js.

**Primary Dependencies**: FastAPI, psycopg 3, PostgreSQL 17, existing service/repository/RLS patterns; Supabase PostgreSQL and Supabase Auth for the production target; Cloudflare R2 for private resource files. Auth-provider token verification is an explicit production dependency before real user data is enabled; this feature defines the mapping schema but does not replace the sign-in UI.

**Storage**: Relational data in PostgreSQL. Resource bytes in a private R2 bucket or an approved external source URL. No file blobs or signed download URLs in PostgreSQL.

**Testing**: pytest against the isolated PostgreSQL test database `mentora_pa3_test`; direct RLS tests under `mentora_app`; importer dry-run and repeat-import tests. External R2 signing is faked at the service seam. Never run these tests against `mentora_s4` or a production Supabase project.

**Target Platform**: Current local PostgreSQL 17 stack and, after deployment approval, Supabase-hosted PostgreSQL. Next.js calls FastAPI; FastAPI connects to Postgres over psycopg.

**Project Type**: Client-server web application with a relational data foundation and a server-side CSV import command.

**Performance Goals**: Filtered mentor and class discovery under one second for the initial imported dataset in the project reference test environment.

**Constraints**: Keep FastAPI as the sole app-data boundary; use `mentora_app` plus transaction-local `mentora.user_id` for RLS; separate migration and runtime credentials for hosted use; keep migrations idempotent; do not persist salaries or provider credentials; isolate roster and class details; do not publish unreviewed imported records; keep intentional 3NF exceptions documented; do not exceed the approved zero-cost operating budget.

**Scale/Scope**: Initial dataset of 1,811 roster entries, 420 tutor profiles, 518 class requests, 241 study files, and small lookup/alias catalogues. Booking, payment, messaging, reviews, progress analytics, and live collaboration remain out of scope.

## Constitution Check

*Gate before Phase 0 research; re-checked after Phase 1 design.*

| Constitutional gate | Result | Plan decision |
|---|---|---|
| Client–Server; FastAPI owns identity, authorization, transactions, and database access | PASS | Browser → Next.js → FastAPI → PostgreSQL. No browser-to-Data-API path. FastAPI continues to provide the verified internal user ID to RLS. |
| PostgreSQL RLS on private academic and account data | PASS | Enable RLS and least-privilege grants for roster, claims, applications, class-private details, and resources. Test as `mentora_app`, not as table owner. |
| No credentials in app data or frontend | PASS | `auth_identities` stores only provider and provider subject mapped to the existing user; no tokens/passwords. Database/storage secrets remain server-side. |
| Human mentor primacy; no AI tutor or public-training use | PASS | This feature adds human profiles and resources only; it does not add AI generation or send student information to a model. |
| Zero-cost architecture | PASS WITH RELEASE GATE | Use private R2 in line with the constitution. Measure asset size/usage and verify provider quotas before hosting; no cost or production-tier claim is made by this plan. |
| Idempotent, additive migrations; do not edit history | PASS | Add new numbered files to `backend/migrations/`; retain that runner as the only migration authority. |
| Privacy and third-party source review | PASS WITH RELEASE GATE | Roster is admin-only; exact addresses/student notes are separated from public rows; source licensing and personal-data review are required before publication. |
| One source of truth for identity and authorization | PASS WITH RELEASE GATE | Existing `users.id` remains the app principal; `user_roles` is the role source. Supabase Auth is the production authentication authority and maps to that user through `auth_identities`; the FastAPI token-validation adapter must be live before real user data is enabled. |

**Post-Phase 1 re-check: PASS.** The selected model keeps application data behind FastAPI, applies RLS on the hosted PostgreSQL target, uses one migration authority, preserves the human mentor as instructional authority, and uses the constitution-designated private asset store. The source-rights, status-owner, Auth-adapter, and zero-cost checks remain release gates before real data is imported or published.

No constitutional violation requires a complexity exception. Publication and real-data import remain gated on source-rights and data-owner review.

## Architecture and migration decisions

1. **Migration authority**: `backend/migrations/` remains canonical. Add `003_data_foundation.sql` and subsequent numbered files as needed. Local/tests use the existing Python runner. Hosted releases run that same runner as a controlled migration job with migration credentials; the app runtime remains least-privilege. Do not create duplicate production migrations under `supabase/migrations/` or run `supabase db push` for this feature.
2. **Identity and roles**: Preserve `users.id text` and existing foreign keys. Supabase Auth is the production authentication authority; FastAPI will validate its identity and map the verified subject through `auth_identities` to the internal user. The current synthetic cookie remains available only for local/demo use. Add `user_roles`, backfill from `users.role`, update `current_user`, `require_role`, demo seeding, profile queries, and RLS, then remove the legacy scalar role only after every consumer has migrated. No email-based auto-linking is allowed. Production data remains gated until the Auth token-validation adapter is available.
3. **Profile compatibility**: Evolve `mentor_profiles` into the canonical tutor profile with independent `id`, nullable unique `user_id`, display name, import/provenance details, review/publication states, and normalized taxonomy links. Preserve existing mentor rows and API fields during the transition. The proposal to create a second `tutor_profiles` table is rejected because existing discovery and profile ownership already use `mentor_profiles`.
4. **Sensitive class data**: Keep searchable coarse area and approved schedule summary on `classes`; place exact address, raw schedule, student context, and detailed requirements in `class_private_details`. Keep source URL/provenance out of public API projections. This is stricter than placing all source text in one public-row note.
5. **Import behavior**: CSV ingestion is a server-side CLI with dry-run as the default. It uses source-scoped IDs, preserves source-controlled text, reports unresolved taxonomy terms, and never stages or logs salary columns. An identical checksum is a no-op; re-imports must not overwrite ownership or user-managed profile state.
6. **Resource storage**: Postgres stores resource metadata and the R2 object key or approved external URL. R2 remains private; FastAPI checks publication/access before generating a short-lived download URL. Do not use Supabase Storage for this release because the constitution already selects R2 and the aggregate asset size is not yet measured.
7. **Taxonomy**: School names remain free text for the first release. Subjects, teaching levels, and hierarchical areas use canonical catalogues and unique normalized aliases. Ambiguous area/subject mappings are reported and stay unpublished rather than being guessed.
8. **Status mapping**: The selected import mapping is `LỚP CHƯA GIAO` and `Lớp đang cần Gia Sư.` → `open`; `LỚP ĐÃ GIAO` → `assigned`. The importer must require a recorded data-owner approval before applying this mapping to a publishable dataset.

## Project Structure

### Documentation (this feature)

```text
specs/003-supabase-data-model/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── api.md
│   └── import.md
└── tasks.md                 # Phase 2 output; not created by /speckit-plan
```

### Source Code (repository root)

```text
backend/
├── migrations/
│   ├── 003_data_foundation.sql
│   ├── 004_tutor_directory_classes.sql
│   ├── 005_claims_applications.sql
│   ├── 006_resources.sql
│   └── 007_role_cleanup.sql           # removes transitional users.role after code migration
├── mentora/
│   ├── core/security.py                 # role-set checks and identity mapping seam
│   ├── features/learning/               # preserve /api/mentors; query normalized links
│   ├── features/directory/              # tutor claims, class listings/applications
│   ├── features/resources/              # resource metadata and authorized access
│   └── features/admin/                  # import service, report and alias-review routes
└── tests/
    ├── test_data_foundation.py
    ├── test_data_import.py
    └── test_data_rls.py
frontend/src/lib/
├── learning-api.ts                      # additive mentor-result contract update
├── directory-api.ts
└── resources-api.ts
scripts/import_data_foundation.py        # dry-run/apply entry point, server-side only
scripts/import_resources.py              # reviewed resource inventory and R2 transfer
```

**Structure Decision**: Reuse `features/learning` for the existing mentor-discovery API and matching consumers. Add `features/directory` for imported/claimed profiles, class requests and applications; add `features/resources` for resource metadata/access; keep import orchestration behind an admin use case and a server-side CLI. Repositories contain parameterized SQL, services own authorization and transactions, and routes remain thin. Migrations are split by dependency order but share the existing single migration runner.

The initial shared schema is `backend/migrations/003_data_foundation.sql`; tutor/class, claim/application, and resource DDL follow in `004`, `005`, and `006`, ordered by dependency and user-story value.

## Complexity Tracking

No constitution violations are introduced. R2 is the project's designated object store and this feature adds its authorization/signing adapter; no second database or browser data path is added. The only deliberate data-model exceptions are listed in [data-model.md](data-model.md) with their consistency safeguards.
