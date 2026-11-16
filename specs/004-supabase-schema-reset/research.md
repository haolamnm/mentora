# Research: Supabase schema reset and rebuild

**Date**: 2026-11-16 | **Spec**: [spec.md](./spec.md) | **Plan**: [plan.md](./plan.md)

All specification clarifications are resolved here. Each entry records the decision, why it was chosen, and what was rejected.

## R1. Execution scope and live-reset gate

- **Decision**: Split the work into Phase A (repository changes plus a full rehearsal on a second managed project) and Phase B (live wipe, only after written owner approval naming the project and database, the owner's demo-vs-real classification, and a verified rehearsal restore). Phase A is the default deliverable.
- **Rationale**: The operation destroys non-regenerable rows (workspaces, revisions, credentials-equivalent data). A written gate and rehearsal remove the single largest irreversible risk while letting implementation start now.
- **Alternatives considered**: Running live immediately (rejected: no owner confirmation and no restore proof); assuming the data is demo (rejected: unsafe if wrong, and not needed because the gate is cheap).

## R2. Backup and inventory tooling without Docker

- **Decision**: Use host `pg_dump`, `pg_restore` and `psql` through a new small `scripts/db_ops.py` wrapper with subcommands `inventory`, `backup`, `restore-check`, `wipe`. The wrapper refuses the demo database `mentora_s4`, refuses a missing `--confirm-ref`, and refuses a connection that is not TLS-required. The raw SQL wipe lives in a reviewed `.sql` file loaded by the wrapper.
- **Rationale**: The repository's existing operational scripts are cross-platform Python (`scripts/dev.py`, `scripts/setup.py`). A wrapper keeps the exact `pg_dump`/`psql` behaviour the plan requires while preventing "wrong project" mistakes and keeping credentials out of shell history.
- **Alternatives considered**: Bare shell commands in the runbook (rejected: easy to target the wrong project, hard on Windows); `supabase` CLI (rejected: it needs Docker for these operations); a Python-only dump implementation (rejected: reinvents `pg_dump` and omits ownership/ACL semantics).

## R3. How to empty `public`

- **Decision**: Enumerate and drop views, materialized views, tables, routines and user-defined types owned by `public` inside one transaction, excluding objects with an extension dependency. Do not use `DROP SCHEMA public CASCADE`. Log the pre-wipe inventory and assert the post-wipe inventory is empty.
- **Rationale**: `DROP SCHEMA` removes Supabase's default grants on `public`; enumerating objects keeps Supabase-managed behaviour intact. The exclusion rule prevents breaking extensions that install into `public`.
- **Alternatives considered**: `DROP SCHEMA ... CASCADE` (rejected: destroys default privileges); dropping only known tables (rejected: leaves functions/types behind and fails the zero-object criterion).

## R4. Merged design vs the repository's existing data-foundation migration

- **Decision**: Treat `backend/migrations/003_data_foundation.sql` and `004_tutor_directory_classes.sql` (both unmerged on `design_data`) as the current design of record, and reconcile the older plan vocabulary into it:
  - provenance stays in `mentor_profile_sources(profile_id, source, source_id, source_url, import_batch_id, UNIQUE(source, source_id))`, not new `mentor_profiles.source/source_id` columns;
  - `mentor_profiles` keeps `id uuid` as PK and `user_id text` as a unique optional owner;
  - `public_name` is retained as a read projection, with `users.name` authoritative for placeholder accounts;
  - `class_private_details` remains the private half of a class;
  - no `external_mentors` table is created.
- **Rationale**: The spec requires the contract and behaviour, not a particular column layout. Keeping the drafted names avoids a second redesign and matches the untracked importer, directory repository and tests. A separate provenance table also allows a future profile to have more than one source record, which inline columns cannot.
- **Alternatives considered**: Rewriting `004` to the older inline-column plan (rejected: more churn, no behavioural gain, breaks drafted tests); creating `external_mentors` (rejected by the spec and by the one-entity rule).

## R5. Placeholder accounts for imported tutors

- **Decision**: Each `tutor.csv` row creates a deterministic placeholder `users` row `ext-<source-slug>-<source_id>` (for example `ext-trungtamdaykem-48950`) with `role='mentor'`, plus a `user_roles` mentor row, plus one `mentor_profiles` row pointing `user_id` at the placeholder. Placeholders have no `auth_identities`, and imported profiles start `published=false`, `publication_state='draft'`, `review_state='pending'`.
- **Rationale**: This is the owner-approved merged design: one profile entity, one owner slot, and a claim is a move rather than a backfill. Deterministic IDs make re-import idempotent and make placeholders obvious.
- **Alternatives considered**: Leaving `user_id` null and claiming later by inserting an owner (the drafted `003` shape; rejected because the owner explicitly chose placeholder rows); separate `external_mentors` (rejected by the spec).

## R6. Claim mechanism

- **Decision**: Use a separate `mentor_profile_claims` table with `state in (pending, approved, rejected, withdrawn)` and at most one pending claim per profile. Approval calls `claim_mentor_profile(placeholder_user_id, claimant_user_id)`, which in one transaction: checks the placeholder has no `auth_identities`, `slots`, `bookings` and (when the table exists) `credentials`; checks the claimant has no `mentor_profiles`; moves `mentor_profiles.user_id` to the claimant; deletes the placeholder's `user_roles` and `users` row. The function is `SECURITY DEFINER`, owned by the migration role, and revoked from `PUBLIC` and `mentora_app`; only the privileged service connection calls it.
- **Rationale**: Audited requests answer "who asked to claim what" without overloading `credentials`. One atomic function prevents a half-moved profile. The `credentials` table does not exist yet, so the check uses a guarded existence test that becomes active when that table lands.
- **Alternatives considered**: Reusing `credentials` with a new `kind` (rejected: mixes proof-of-identity with account take-over and has no request lifecycle); doing the transfer in Python without a function (rejected: harder to guarantee one transaction and to revoke direct calls).

## R7. Classes, applications and booking link

- **Decision**: `class_applications.mentor_id text` references `mentor_profiles(user_id)`, `UNIQUE (class_id, mentor_id)`, a partial unique index allowing one `accepted` row per class, and `bookings.class_id uuid` nullable referencing `classes(id) ON DELETE SET NULL`. Class states stay `open|assigned`; blank delivery form imports as unknown.
- **Rationale**: The owner's plan and the spec both want an application tied to the claimed profile owner, not to a profile UUID, and an optional booking-to-class link. `ON DELETE SET NULL` keeps historical bookings if a class is removed.
- **Alternatives considered**: `tutor_profile_id uuid` (rejected by the owner's plan; also makes the claimed-owner check indirect); a non-null `class_id` (rejected: existing booking flows must keep working).

## R8. Resources

- **Decision**: `resources` stores metadata only. `location_kind in (r2_object, external_url)` with a check that exactly the matching location field is present; nullable `subject_id`/`level_id`; `review_state in (pending, approved, rejected)`; `publication_state in (draft, published, hidden)`; publication requires approval and at least one classification; RLS with contributor/admin write and public read only when published and approved.
- **Rationale**: Matches the constitution's zero-egress R2 stance and the drafted data-foundation task set. No file bytes live in PostgreSQL.
- **Alternatives considered**: Supabase Storage (rejected for now: the owner has not approved a storage provider and the constitution prefers R2); storing file blobs in the database (rejected by the constitution and the spec).

## R9. Role cleanup timing

- **Decision**: Do not create `007_role_cleanup.sql`. `users.role` remains because current services and demo seed still read it.
- **Rationale**: The reset must not change behaviour. Dropping a column the running code reads would break sign-in and profile publishing immediately.
- **Alternatives considered**: Dropping it as part of the reset (rejected: guaranteed API break); keeping both indefinitely (not decided here; a later migration owns it).

## R10. Catalogue seeding and alias coverage

- **Decision**: Keep the starter taxonomy seed inside `003` (unmerged) and extend it there with the labels observed in the supplied data: area aliases for `TP.HCM`, `TPHCM`, `Hồ Chí Minh`; subject aliases such as `Vật Lý`, `Hoá`, `Lịch Sử`, `Địa Lý`, `Sinh Học`, `Tiếng Hoa` → `Tiếng Trung`; level aliases for the observed `Lớp N` and exam-prep spellings. Extend `_split` to handle comma, `+`, and spaced ` - ` separators. Unmapped labels are reported and never auto-created.
- **Rationale**: The seed already exists in `003`; splitting it into a second file would let the catalogue diverge. Observed-label additions are evidence-based and keep the review loop short.
- **Alternatives considered**: A new `00x_taxonomy_seed.sql` (rejected: two sources of truth for the same catalogue); fuzzy matching in code (rejected: hides ambiguity instead of reviewing it).

## R11. Idempotency and re-import after alias changes

- **Decision**: `batch_by_checksum` may short-circuit only a batch that ended `completed` with zero issues. A batch that ended `partial` re-runs, so aliases added after a partial run can resolve the remaining labels. Re-running a clean import leaves every count unchanged and writes nothing.
- **Rationale**: File-checksum idempotency must not freeze a batch in a known-bad state. Re-running a partial batch is the documented workflow for alias review.
- **Alternatives considered**: Always re-run (rejected: slower, and writes audit noise); never re-run (rejected: a partial batch could never be fixed without a new file).

## R12. Public exposure and verification

- **Decision**: Keep the Supabase Data API disabled (per `docs/deployment.md`) and verify RLS by running discovery, roster and private-detail queries as `mentora_app` with a test actor. Document a one-time attempt with the publishable key that must not return rows if the Data API is ever turned on.
- **Rationale**: The app's contract is FastAPI-only; the Data API is disabled on the deployed project. Verifying both layers makes the privacy claim testable without weakening the architecture.
- **Alternatives considered**: Exposing PostgREST as the public path (rejected: contradicts the Client–Server architecture document); relying only on the disabled setting (rejected: no regression signal if someone turns it on).

## R13. RLS gaps found in the current migrations

- **Decision**: Add missing RLS and least-privilege grants as part of the rebuild:
  - enable RLS on `users`, `sessions`, `slots`, `user_roles`, `auth_identities` and all catalogue/alias tables;
  - catalogue tables get a read-only policy for `mentora_app` (they are public lookup data);
  - `users` gets self-or-participant read plus admin read, with no client write beyond profile publishing already covered by existing policies;
  - `sessions` and `auth_identities` get no `mentora_app` policy (server-only, privileged connection);
  - taxonomy join tables (`mentor_profile_subjects/levels/areas`, `class_subjects/levels`) get read policies that follow their parent row's visibility.
- **Rationale**: The spec and the constitution require RLS on every `public` table. `001`–`004` currently leave several tables without it.
- **Alternatives considered**: Relying on grants alone (rejected: grants are coarse and do not survive accidental `GRANT ALL`); enabling RLS without policies (rejected: would break mentor discovery for `mentora_app`).

## R14. Materials directory

- **Decision**: No material inventory or upload. `Data/` currently contains only the three CSVs; the later materials phase keeps its own gate and bucket decision.
- **Rationale**: There is nothing to inventory, and the rights review is a separate human decision.
- **Alternatives considered**: Creating an empty private bucket now (rejected: unnecessary resource and an unapproved storage choice).
