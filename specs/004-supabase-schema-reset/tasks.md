---

description: "Task list for the Supabase schema reset and rebuild feature"
---

# Tasks: Supabase schema reset and rebuild

**Input**: Design documents from `specs/004-supabase-schema-reset/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

**Tests**: Included because spec FR-031 requires the existing backend suites to pass and this repo works test-first (`.agents/skills/tdd`). New behaviour gets a failing test before implementation.

**Organization**: Tasks are grouped by user story so each can be implemented and validated independently.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies on incomplete tasks)
- **[Story]**: US1–US5, matching spec.md
- Every task names the exact file path to change or the artifact to produce

## Path Conventions

Web app: `backend/mentora/`, `backend/migrations/`, `backend/tests/`, `scripts/`, `frontend/` (read-only), `specs/004-supabase-schema-reset/`.

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Guard the source data and document the environment before any operation.

- [ ] T001 Add `Data/`, `*.dump`, `*.backup` and `backup_*.dump` to `.gitignore` so supplied CSVs and database dumps can never be committed (FR-017).
- [ ] T002 [P] Document `MENTORA_DATABASE_URL`, `MENTORA_IMPORT_DATABASE_URL` and `MENTORA_SUPABASE_REF` (names and purpose only, no values) in `backend/.env.example`.
- [ ] T003 [P] Record the verified host tool versions (`psql`, `pg_dump`, `pg_restore`, `uv`) and the “no Docker” rule in the Prerequisites section of `specs/004-supabase-schema-reset/quickstart.md`.
- [ ] T004 Record the pre-flight baseline in `specs/004-supabase-schema-reset/quickstart.md`: `git diff --stat frontend/` is empty and `cd backend && uv run pytest -q` passes on `mentora_pa3_test` before any change.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Shared operator tooling and test seams used by several stories.

**⚠️ CRITICAL**: T005–T008 must finish before US1 work starts.

- [ ] T005 [P] Create `scripts/db_ops.py` with the command surface `inventory | backup | restore-check | wipe`, a `--confirm-ref` guard, refusal of database name `mentora_s4`, and a refusal when `MENTORA_DATABASE_URL` lacks `sslmode=require` (FR-001, FR-007).
- [ ] T006 [P] Write failing tests for the guards in `backend/tests/test_db_ops.py`: demo database refused, missing `--confirm-ref` refused, non-TLS URL refused, and no credential echoed.
- [ ] T007 [P] Add a reusable `as_app(conn, user_id)` helper (sets `mentora_app` and `mentora.user_id`) to `backend/tests/conftest.py` for RLS probes in later stories.
- [ ] T008 [P] Link this feature's runbook from `docs/deployment.md` under the Supabase section, stating that migrations and imports use the session pooler (5432), never the transaction pooler (6543).

**Checkpoint**: Operator guards and test seams exist; US1 can start.

---

## Phase 3: User Story 1 - Reversible destructive reset (Priority: P1) 🎯 MVP

**Goal**: Inventory, back up, prove the backup restores, then empty `public` on the rehearsal project without touching Supabase-managed schemas or roles.

**Independent Test**: On the rehearsal project, inventory and backup succeed, `pg_restore --list` lists every table, a restore into a clean database reproduces the counts, and after the wipe the `public` inventory is empty while `auth`, `storage`, `extensions` and `realtime` and the `mentora_app` role remain.

### Tests for User Story 1

- [ ] T009 [P] [US1] Extend `backend/tests/test_db_ops.py` with failing tests for the inventory table list, custom-format backup invocation, restore-check parsing and the wipe preview output.
- [ ] T010 [P] [US1] Add a failing test in `backend/tests/test_db_ops.py` asserting extension-owned objects in `public` are excluded from the wipe list.

### Implementation for User Story 1

- [ ] T011 [US1] Create `scripts/wipe_public_schema.sql`: drop views, materialized views, tables, routines and user-defined types owned by `public` inside one transaction, excluding objects with an extension dependency; never use `DROP SCHEMA public CASCADE` (FR-004, FR-005, FR-006).
- [ ] T012 [US1] Implement `inventory` in `scripts/db_ops.py`: per-table row counts plus a saved inventory file outside the repository (FR-002).
- [ ] T013 [US1] Implement `backup` in `scripts/db_ops.py`: call `pg_dump --format=custom --schema=public --no-owner --no-privileges` and write the dump outside the repository (FR-002).
- [ ] T014 [US1] Implement `restore-check` in `scripts/db_ops.py`: run `pg_restore --list` and a restore into a clean database, then compare table counts with the inventory; fail non-zero on mismatch (FR-003).
- [ ] T015 [US1] Implement `wipe` in `scripts/db_ops.py`: default preview, `--apply` executes `scripts/wipe_public_schema.sql` in one transaction, and the post-wipe inventory assertion fails if any `public` object remains (FR-004, FR-005).
- [ ] T016 [US1] On the rehearsal project, run T012–T015 end to end and record the commands and outputs in `specs/004-supabase-schema-reset/quickstart.md` (Steps 1–4), including confirmation that `auth`, `storage`, `extensions`, `realtime` and `mentora_app` survive.

**Checkpoint**: A verified backup exists and `public` is empty on the rehearsal project.

---

## Phase 4: User Story 2 - Rebuild a schema that keeps the existing client contract (Priority: P2)

**Goal**: Rebuild every existing table/column plus the merged design (placeholder-owned profiles, claims, applications, `bookings.class_id`, resources, RLS) with no client change.

**Independent Test**: Apply migrations to the emptied rehearsal database; all tables/columns from `data-model.md` exist, `users.role` remains, every `public` table has RLS, `mentora_app` has only the intended grants, and the existing booking/learning/data-foundation tests pass.

### Tests for User Story 2

- [ ] T017 [P] [US2] Write failing schema tests in `backend/tests/test_schema_rebuild.py` covering: `bookings.class_id uuid NULL`; `mentor_profile_claims` states `pending|approved|rejected|withdrawn`; `class_applications.mentor_id text` with `UNIQUE(class_id, mentor_id)`; `users.role` still present; `007_role_cleanup.sql` absent; `resources.location_kind in (r2_object, external_url)`.
- [ ] T018 [P] [US2] Write a failing RLS inventory test in `backend/tests/test_schema_rebuild.py`: `select tablename from pg_tables where schemaname='public' and rowsecurity=false` returns zero rows.
- [ ] T019 [P] [US2] Write failing claim tests in `backend/tests/test_claims_applications.py`: approval moves ownership and deletes the placeholder; refusal when the placeholder has `auth_identities`, `slots` or `bookings`; refusal when the claimant already has a profile; no partial change.

### Implementation for User Story 2

- [ ] T020 [US2] Reconcile `backend/migrations/004_tutor_directory_classes.sql` with placeholder accounts: keep `mentor_profiles.user_id` nullable for legacy rows but require imported profiles to point at the `ext-…` placeholder; keep `public_name` as the read projection of `users.name`; keep `UNIQUE(source, source_id)` on `mentor_profile_sources`; keep the `CHECK ((source IS NULL AND source_id IS NULL) OR (source IS NOT NULL AND source_id IS NOT NULL))` shape on `classes`.
- [ ] T021 [US2] Create `backend/migrations/005_claims_applications.sql`: `mentor_profile_claims` (`state text CHECK IN ('pending','approved','rejected','withdrawn')`, partial unique index for one `pending` per profile), `class_applications` (`mentor_id text REFERENCES mentor_profiles(user_id)`, `UNIQUE(class_id, mentor_id)`, partial unique index for one `accepted` per class, `note` length 0..2000), and `ALTER TABLE bookings ADD COLUMN IF NOT EXISTS class_id uuid REFERENCES classes(id) ON DELETE SET NULL`.
- [ ] T022 [US2] Add the `claim_mentor_profile(placeholder_user_id, claimant_user_id)` function to `backend/migrations/005_claims_applications.sql`: succeeds only when the placeholder has no `auth_identities`, `slots`, `bookings` and no `credentials` row when that table exists, and the claimant owns no `mentor_profiles`; moves the profile, deletes the placeholder's `user_roles` and `users` row in one transaction; `SECURITY DEFINER`, `REVOKE ALL ... FROM PUBLIC, mentora_app`.
- [ ] T023 [US2] Add missing RLS and least-privilege grants to `backend/migrations/005_claims_applications.sql` for `users`, `sessions`, `slots`, `user_roles`, `auth_identities`, the catalogue tables, and the taxonomy join tables, following `contracts/access-control.md`: catalogue read-only for `mentora_app`; `sessions` and `auth_identities` server-only; join tables follow parent visibility.
- [ ] T024 [US2] Create `backend/migrations/006_resources.sql`: `resources` with `location_kind text CHECK IN ('r2_object','external_url')`, exactly one matching location enforced by `CHECK`, nullable `subject_id`/`level_id`, `review_state in (pending, approved, rejected)`, `publication_state in (draft, published, hidden)`, publication requires approval and at least one classification, plus RLS and grants.
- [ ] T025 [US2] Apply migrations `001`–`006` to the emptied rehearsal database via `mentora.core.db.migrate()` and record the table/column evidence in `specs/004-supabase-schema-reset/quickstart.md` (Step 5), including `bookings.class_id`, `users.role`, and zero tables without RLS.
- [ ] T026 [US2] Run `cd backend && uv run pytest -q` (booking, learning, data-foundation, schema tests) against `mentora_pa3_test` and fix any compatibility failure in `backend/mentora/` without touching `frontend/` (FR-009, FR-031).
- [ ] T027 [US2] Verify `mentora_app` privileges with `has_table_privilege` on the rehearsal database and record the result in `specs/004-supabase-schema-reset/quickstart.md`; confirm no `mentora_app` grant on `sessions`, `auth_identities`, `student_directory`, `import_batches` or `import_issues`.

**Checkpoint**: The rebuilt schema satisfies both the old API and the merged design, with tests green.

---

## Phase 5: User Story 3 - Load catalogues and scraped data idempotently (Priority: P3)

**Goal**: Complete the catalogues from the observed labels and import the three CSVs with placeholders, privacy rules and re-run safety.

**Independent Test**: Dry-run reports 1,811 / 420 / 518, 248 open / 270 assigned, 11 unknown years and no personal values; apply creates 420 placeholder accounts and unpublished profiles; re-running the same files reports `unchanged: true` and leaves counts identical.

### Tests for User Story 3

- [ ] T028 [P] [US3] Update failing expectations in `backend/tests/test_data_import.py`: each imported tutor now has a non-null `user_id` matching `ext-trungtamdaykem-<source_id>`, a `users.role='mentor'` row, a `user_roles` mentor row, `publication_state='draft'`, `review_state='pending'`, `published=false`; `student_directory` still creates zero accounts.
- [ ] T029 [P] [US3] Add failing parser tests in `backend/tests/test_data_import.py` for multi-value splitting on comma, `+` and spaced `-`; `Online` routed to `delivery_mode` and never to levels; blank `Hình thức` → `NULL`; source status `LỚP ĐÃ GIAO` → `assigned` and `Lớp đang cần Gia Sư.` / `LỚP CHƯA GIAO` → `open`.
- [ ] T030 [P] [US3] Add a failing idempotency test in `backend/tests/test_data_import.py`: a second `apply` of identical fixtures returns `unchanged: true`, `inserted: 0`, `updated: 0`; a `partial` batch re-runs instead of short-circuiting.
- [ ] T031 [P] [US3] Add a failing area test in `backend/tests/test_data_import.py`: a class address containing a known district resolves `classes.area_id`; an address with no known district leaves it `NULL` and reports `unmapped_area` without storing the exact address publicly.

### Implementation for User Story 3

- [ ] T032 [P] [US3] Extend the catalogue seed in `backend/migrations/003_data_foundation.sql` with observed aliases: `TPHCM`, `Hồ Chí Minh`, `TP.HCM` → `TP. Hồ Chí Minh`; `Vật Lý`, `Hoá`, `Lịch Sử`, `Địa Lý`, `Sinh Học`, `Tiếng Hoa` → their canonical subjects; keep every insert idempotent with `ON CONFLICT ... DO NOTHING`.
- [ ] T033 [US3] Update `backend/mentora/features/directory/repository.py` `insert_external_profile` to create the deterministic placeholder `users` row `ext-trungtamdaykem-<source_id>`, its `user_roles` mentor row, and the profile with `user_id` set, `origin='external'`, `publication_state='draft'`, `review_state='pending'`, `published=false`; keep `profile_by_source` idempotent.
- [ ] T034 [US3] Update `backend/mentora/features/directory/repository.py` rollback queries to treat a placeholder-owned imported profile as deletable only when its placeholder has no `auth_identities`, `slots` or `bookings`, replacing the `mentor_profile_claims` ownership assumption where it no longer applies.
- [ ] T035 [US3] Update `backend/mentora/features/admin/imports.py` `_split` to split on comma, `+` and spaced `-`, trimming empties, without splitting hyphenated words such as `Trần Đại Nghĩa`.
- [ ] T036 [US3] Add coarse area derivation in `backend/mentora/features/admin/imports.py` for classes: longest matching area alias from the address, `NULL` when ambiguous or absent, and an `unmapped_area` issue; never copy the exact address into `classes`.
- [ ] T037 [US3] Change `batch_by_checksum` in `backend/mentora/features/directory/repository.py` to short-circuit only `state='completed'` batches with zero issues, so `partial` batches re-run after aliases are added.
- [ ] T038 [US3] Run the dry-run on `Data/raw/user.csv`, `Data/raw/tutor.csv`, `Data/raw/course.csv` and record the report in `specs/004-supabase-schema-reset/quickstart.md` (Step 6): 1,811 / 420 / 518, `{open: 248, assigned: 270}`, 11 unknown years, no names/emails/addresses/salaries.
- [ ] T039 [US3] Review every `unmapped_*` issue from T038, add only evidence-backed aliases in `backend/migrations/003_data_foundation.sql`, and repeat T038 until the remaining issues are approved (FR-018, FR-019).
- [ ] T040 [US3] Apply on the rehearsal project with `--apply --approve-status-mapping` and record stored counts in `specs/004-supabase-schema-reset/quickstart.md` (Step 7): 1,811 roster, 420 profiles, 420 `ext-` accounts, 248 open, 270 assigned, 0 stored salary.
- [ ] T041 [US3] Re-run the same three files and record `unchanged: true` with identical counts in `specs/004-supabase-schema-reset/quickstart.md` (Step 8); confirm `UNIQUE(source, source_id)` prevents duplicates (FR-025).
- [ ] T042 [US3] Keep every imported profile unpublished and verify `published=false` for all `origin='external'` rows; record that publishing is a separate human gate in `specs/004-supabase-schema-reset/quickstart.md` (FR-026).

**Checkpoint**: The rehearsal database holds the full dataset, idempotently and privately.

---

## Phase 6: User Story 4 - Private data stays private after the rebuild (Priority: P4)

**Goal**: Prove roster, private class details, provenance and unapproved profiles are unreachable through the app role and the public key.

**Independent Test**: As `mentora_app` with a learner actor, roster/provenance/draft-profile queries return zero rows; private class details return zero rows for a non-requester; only open classes and published+approved profiles are discoverable.

### Tests for User Story 4

- [ ] T043 [P] [US4] Write failing RLS tests in `backend/tests/test_rls_privacy.py` using `as_app`: `student_directory` → 0; `mentor_profile_sources` → 0; draft/pending `mentor_profiles` → 0; non-requester `class_private_details` → 0; non-open `classes` → 0.
- [ ] T044 [P] [US4] Write a failing discovery test in `backend/tests/test_rls_privacy.py`: a published+approved external profile is visible with the externally-sourced/unverified marker, and a draft external profile is absent, with the existing `/api/mentors` response keys unchanged.

### Implementation for User Story 4

- [ ] T045 [US4] Fix any failing policy or grant in `backend/migrations/005_claims_applications.sql` (or `004` if the policy belongs there) until T043–T044 pass; do not widen access to make a test pass.
- [ ] T046 [US4] Run the `mentora_app` probes from `specs/004-supabase-schema-reset/contracts/access-control.md` on the rehearsal database and record the zero-row evidence in `specs/004-supabase-schema-reset/quickstart.md` (Step 9).
- [ ] T047 [US4] Attempt a read of `student_directory` and a draft profile with the Supabase publishable key against `/rest/v1/...` and record that the Data API is disabled and returns no data in `specs/004-supabase-schema-reset/quickstart.md` (FR-028–FR-030).
- [ ] T048 [US4] Verify no unapproved `origin='external'` profile and no non-open class is reachable through the app's public projections; fix any leak in `backend/mentora/features/learning/repository.py` or `backend/mentora/features/directory/repository.py`.

**Checkpoint**: Privacy is proven at both the database and API layers.

---

## Phase 7: User Story 5 - Prove recovery and leave a recoverable state (Priority: P5)

**Goal**: Take a post-rebuild backup, prove both restore paths on the rehearsal project, and leave an operator-ready runbook.

**Independent Test**: Restoring the pre-wipe dump reproduces the original counts; restoring the post-rebuild dump reproduces the rebuilt counts; both dumps are stored outside the repository.

### Implementation for User Story 5

- [ ] T049 [US5] Take a post-rebuild backup of the rehearsal database with `scripts/db_ops.py backup` and store it beside the pre-wipe dump; record the path in `specs/004-supabase-schema-reset/quickstart.md` (Step 11).
- [ ] T050 [US5] Restore the pre-wipe dump into a clean rehearsal database and verify the pre-wipe inventory counts; record the result in `specs/004-supabase-schema-reset/quickstart.md`.
- [ ] T051 [US5] Restore the post-rebuild dump into a clean rehearsal database and verify the rebuilt counts (1,811 / 420 / 518 / 248 open / 270 assigned); record the result in `specs/004-supabase-schema-reset/quickstart.md`.
- [ ] T052 [US5] Add a "Backups and recovery" subsection to `docs/deployment.md` covering where dumps live, restore order, the Free-tier pause-after-inactivity behaviour, and the manual backup schedule.
- [ ] T053 [US5] Write the Phase B live gate into `specs/004-supabase-schema-reset/quickstart.md`: step 11 requires written owner approval naming the project ref, the demo-vs-real classification, and a passed rehearsal; it also states that a real-data classification needs a restore-back plan.

**Checkpoint**: Recovery is demonstrated, not assumed.

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Final proof and cleanup across stories.

- [ ] T054 Run `cd backend && uv run ruff check . && uv run ruff format --check . && uv run pytest -q` and record the actual output in `specs/004-supabase-schema-reset/quickstart.md` (Step 10).
- [ ] T055 [P] Confirm `git diff --stat frontend/` is empty and record it in `specs/004-supabase-schema-reset/quickstart.md` (Step 12).
- [ ] T056 [P] Confirm `git status --short` shows no `Data/`, `*.dump`, `.env` or backup files, verify the `Data/` rule in `.gitignore` works, and record the result in `specs/004-supabase-schema-reset/quickstart.md` (FR-017, SC-009).
- [ ] T057 Remove temporary dumps and note the database-password rotation step in `docs/deployment.md`, stating when rotation is required (FR-033).
- [ ] T058 Run the complete `specs/004-supabase-schema-reset/quickstart.md` top to bottom on the rehearsal project and mark every expected outcome that passed; leave any Phase B item unticked.

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies.
- **Foundational (Phase 2)**: Depends on Setup; blocks US1–US5.
- **US1 (Phase 3)**: Depends on Foundational. Produces the empty rehearsal schema.
- **US2 (Phase 4)**: Depends on US1 (needs the emptied database). Schema work can be written in parallel with US1 tooling, but verification needs US1 complete.
- **US3 (Phase 5)**: Depends on US2 (needs `mentor_profiles`, `classes`, catalogues and claims schema).
- **US4 (Phase 6)**: Depends on US2 and US3 (needs data to probe).
- **US5 (Phase 7)**: Depends on US3 (post-rebuild state to back up).
- **Polish (Phase 8)**: Depends on all desired stories.

### User Story Dependencies

- **US1 (P1)**: independent after Foundational.
- **US2 (P2)**: schema changes can start but are only verified after US1 empties the rehearsal database.
- **US3 (P3)**: requires US2.
- **US4 (P4)**: requires US2+US3 for realistic probes.
- **US5 (P5)**: requires US3.

### Within Each User Story

- Tests first and red before implementation.
- Migration before importer code that depends on it.
- Implement → run → record evidence in `quickstart.md`.

### Parallel Opportunities

- T001–T004 (different files, except the two quickstart edits T003/T004 which must be sequential).
- T005–T008 across four different files.
- US1 tests T009/T010 and SQL T011 can start together.
- US2 tests T017–T019 are three different files.
- US3 test tasks T028–T031 and the alias seed T032 touch different files.
- US4 tests T043/T044 touch one file, so run sequentially.

---

## Parallel Example: User Story 2

```bash
# Write the three failing test groups together:
Task: "schema/column/RLS tests in backend/tests/test_schema_rebuild.py"
Task: "claim and application tests in backend/tests/test_claims_applications.py"

# Then implement migrations in order:
Task: "reconcile backend/migrations/004_tutor_directory_classes.sql"
Task: "create backend/migrations/005_claims_applications.sql"
Task: "create backend/migrations/006_resources.sql"
```

## Parallel Example: User Story 3

```bash
# Different files, no shared writes:
Task: "update backend/tests/test_data_import.py"
Task: "extend aliases in backend/migrations/003_data_foundation.sql"
```

---

## Implementation Strategy

### MVP First (User Story 1 only)

1. Finish Setup + Foundational.
2. Run US1 on the rehearsal project: inventory → backup → restore-check → wipe → verify empty `public`.
3. Stop and validate the restore proof. This alone makes the operation safe.

### Incremental Delivery

1. US1: verified backup and empty rehearsal schema.
2. US2: migrations rebuilt; existing tests green.
3. US3: catalogues and 2,749 rows loaded idempotently.
4. US4: privacy proven.
5. US5: recovery proven and documented.
6. Phase B (live project) remains owner-gated and is not part of the default delivery.

## Notes

- Never run the destructive step against the live project without the Phase B written gate.
- Never use Docker for this runbook; never use the transaction pooler for migrations or imports.
- Tests always target `mentora_pa3_test`, never Supabase.
- Report counts, not personal values.
