# Research: Database schema reconciliation

**Date**: 2026-11-16 | **Spec**: [spec.md](./spec.md) | **Plan**: [plan.md](./plan.md)

All spec clarifications are resolved here. Each entry records the decision, why, and what was rejected.

## R1. Which description is canonical?

- **Decision**: `backend/migrations/001`–`006` are canonical. The supplied ER diagram is treated as evidence about the live Supabase database and is corrected in `spec.md`.
- **Rationale**: The migrations are executable, tested and already drive the API. Treating a hand-drawn snapshot as canonical would let documentation and code diverge again.
- **Alternatives considered**: Canonical = live database (rejected: cannot be reproduced in CI); canonical = diagram (rejected: it names objects no migration creates).

## R2. Diagram-only objects

- **Decision**: Do not create `credentials`, `credential_decisions`, `application_events`, `courses` (table), `oauth_states`, `signup_tickets`, `users.email`, `users.onboarded_at`, `teaching_scope`, `out_of_scope`, `mentor_contact`, `mentor_credential_status`. Mark each `absent today` in the reconciliation table. The existing `claim_mentor_profile` already guards a future `credentials` table, so adding it later stays compatible.
- **Rationale**: No service, test or API reads them. Creating unused auth/credential tables increases attack surface and RLS obligations with zero product value in this feature.
- **Alternatives considered**: Create all (rejected: unused surface, new RLS work); create only `application_events` (deferred: state is already on `class_applications`, and no consumer needs history yet).

## R3. Name reconciliations

- **Decision**: `identities` → `auth_identities`; `mentor_areas` → `mentor_profile_areas`; inline `mentor_profiles.source/source_id/import_batch_id` → `mentor_profile_sources`; `class_private_details.student_info` → `student_context`; `resources.uploaded_by` → `contributor_user_id`; `resources.location` → `r2_object`/`external_url`.
- **Rationale**: These are the names the repository, importer and tests already use. They satisfy the same relationships and allow future multi-source provenance.
- **Alternatives considered**: Rename code to the diagram names (rejected: breaks services and the import tests for no behavioural gain); create compatibility views for every rename (rejected: unnecessary while the old names never existed in code).

## R4. Key types

- **Decision**: Document `areas.id uuid`, `subjects.id uuid`, `teaching_levels.id uuid`, `import_batches.id uuid`, `mentor_profiles.id uuid` (PK) with `user_id text` unique. `users.id`, `slots.id`, `bookings.id`, `workspaces.id` stay `text`.
- **Rationale**: Matches the migrations and the FKs (`class_applications.mentor_id text → mentor_profiles.user_id`).
- **Alternatives considered**: Integer catalogue keys from the old diagram (rejected: no migration produces them).

## R5. Array columns

- **Decision**: Keep `mentor_profiles.courses` and `mentor_profiles.subjects` as documented legacy arrays; the normalized truth is `mentor_profile_subjects`/`mentor_profile_levels` plus catalogue aliases. `teaching_scope`/`out_of_scope` are absent.
- **Rationale**: The current learning API returns `courses`/`subjects`, and the frontend reads them. Normalizing now would change the contract.
- **Alternatives considered**: Add normalized columns and backfill (deferred to a future contract change); drop the arrays (rejected: breaks `/api/mentors`).

## R6. Executable schema catalogue

- **Decision**: Add `backend/tests/test_schema_catalog.py` that asserts the exact `public` table set, key column types, key constraints and "RLS enabled on every table" against the migrated test database. The expected list mirrors `contracts/schema-inventory.md`.
- **Rationale**: A static diagram cannot be trusted; a test makes drift fail in CI on the same commit that introduces it.
- **Alternatives considered**: A docs-only checklist (rejected: rots silently); comparing a generated dump manually (rejected: not enforced).

## R7. Data mapping ownership

- **Decision**: The data-to-schema mapping is implemented by spec 004's importer. This feature records it, verifies the counts and exclusions, and does not duplicate the code.
- **Rationale**: Avoids two importers or a second source of truth.
- **Alternatives considered**: Re-implement mapping here (rejected: duplication and drift).

## R8. Live database evidence

- **Decision**: `scripts/db_ops.py inventory` may read the live project. DDL on live stays behind the spec-004 gate: written owner approval naming the ref, a verified backup, and a rehearsal restore.
- **Rationale**: Inventory is read-only and useful for the reconciliation; writes are irreversible.
- **Alternatives considered**: Apply corrections live now (rejected: no approval and no backup proof in this session).

## R9. Views and absent objects

- **Decision**: `mentor_contact` and `mentor_credential_status` are documented as not created; if the live database has them, they stay until a consumer is named and are excluded from the rebuild's expectations.
- **Rationale**: No code reads them; recreating unknown view logic would be guesswork.
- **Alternatives considered**: Recreate from the diagram (rejected: the diagram lacks their column definitions).

## R10. Privacy notes

- **Decision**: Every entity in `data-model.md` carries an access note derived from actual policies: public, owner/participant, requester, admin-only, server-only.
- **Rationale**: The model is used for review; privacy must be visible next to the entity, and it must match `pg_policies`.
- **Alternatives considered**: A separate security document (rejected: readers miss it).

## R11. Trim four unused tables

- **Decision**: `007_trim_unused_tables.sql` drops `auth_identities`, `mentor_profile_claims`, `class_applications`, `resources` and the `claim_mentor_profile` function. The schema goes from 32 to 28 tables.
- **Rationale**: No route, service or test consumes these entities in this project. `auth_identities` has no OAuth implementation; claims and applications have no wired directory API; resources has no contributor flow. Keeping them adds RLS policies, joins and tests that never run in the product.
- **Alternatives considered**: Keep them for future work (rejected by the owner for a course project); remove the join tables instead (rejected: those are used by the importer and listings).


## R12. Merge class details into classes, expose a public view

- **Decision**: `009_merge_class_details.sql` adds the private columns to `classes`, copies the data from `class_private_details`, drops that table, makes `classes` requester/admin-only, and creates the `class_listings` view with coarse fields and taxonomy arrays for `status='open'`.
- **Rationale**: One table is simpler, but RLS is row-level. Keeping the base table private and reading a view preserves column privacy while removing the extra table.
- **Alternatives considered**: Merge and leave `classes` public (rejected: exposes addresses and student context); merge and rely on the API to select safe columns (rejected: one query mistake leaks personal data).

## R13. Drop source, source_url and origin

- **Decision**: `011_drop_source_columns.sql` removes `mentor_profiles.origin`, `mentor_profile_sources.source/source_url`, `classes.source/source_url`, `import_batches.source`, and the `source` seed marker on the three alias tables.
- **Rationale**: The owner wants a minimal schema. Only one source per dataset is used, so `source_id` and the file checksum are enough for idempotency. Imported profiles are recognised by their `ext-` placeholder owner.
- **Alternatives considered**: Keep `source` for future multi-source imports (rejected for this coursework); keep `import_batches.source` as a dataset label (rejected for consistency; the report keys already carry the dataset name).
