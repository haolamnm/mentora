---

description: "Task list for the schema reconciliation and as-built diagram feature"
---

# Tasks: Database schema reconciliation and as-built diagram

**Input**: Design documents from `specs/005-schema-reconciliation/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

**Tests**: Included. The spec requires the diagram to be verified against the database (FR-020), and this repo works test-first, so the catalogue and access-note checks are executable tests.

**Organization**: Tasks are grouped by user story. The feature is documentation plus one verification test suite; no runtime behaviour changes.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: US1–US5 from spec.md
- Every task names the exact file path to change or the artifact to produce

## Path Conventions

Web app: `backend/migrations/`, `backend/tests/`, `scripts/`, `docs/`, `specs/005-schema-reconciliation/`, `Data/raw/` (read-only), `frontend/` (read-only).

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Confirm the verification environment and the expected inventory before writing tests.

- [X] T001 [P] Confirm the local test database and tooling in `backend/tests/conftest.py` (uses `mentora_pa3_test`, refuses any other database) and record the check in `specs/005-schema-reconciliation/quickstart.md`.
- [X] T002 [P] Re-derive the exact `public` object list from `backend/migrations/001`–`006` and confirm `specs/005-schema-reconciliation/contracts/schema-inventory.md` lists 32 tables with no extras (28 after the 007 trim).
- [X] T003 [P] Record the spec-005 baseline in `specs/005-schema-reconciliation/quickstart.md`: current `uv run pytest -q` result and the known red directory-API tests that belong to spec 003.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Shared manifest and query helper used by every verification task.

**⚠️ CRITICAL**: T004–T005 must finish before US1 tests.

- [X] T004 [P] Create `backend/tests/schema_manifest.py` with the expected 32 table names, key columns/types from `contracts/schema-inventory.md`, allowed state domains, and the absent-object list (`credentials`, `credential_decisions`, `application_events`, `courses`, `oauth_states`, `signup_tickets`, `identities`, `mentor_areas`).
- [X] T005 [P] Add a `catalog_snapshot(conn)` helper to `backend/tests/helpers.py` that returns `{table: {column: data_type}}` plus the RLS flag for every `public` table.

**Checkpoint**: The manifest and snapshot helper exist; US1 can write the catalogue test.

---

## Phase 3: User Story 1 - One as-built schema reference (Priority: P1) 🎯 MVP

**Goal**: The diagrams in `spec.md` and the catalogue in `data-model.md` match the database the migrations produce, and no absent object is drawn as real.

**Independent Test**: Apply `001`–`006` to `mentora_pa3_test`, run the catalogue test, and confirm the table set, key types and RLS flags match the manifest with zero missing or invented objects.

### Tests for User Story 1

- [X] T006 [P] [US1] Write the failing catalogue test in `backend/tests/test_schema_catalog.py`: the `public` table set equals `schema_manifest.EXPECTED_TABLES`, every expected key column has the expected `data_type`, and every table has `relrowsecurity = true`.
- [X] T007 [P] [US1] Add a failing absent-object test in `backend/tests/test_schema_catalog.py`: `credentials`, `credential_decisions`, `application_events`, `courses`, `oauth_states`, `signup_tickets`, `identities`, `mentor_areas` do not exist in `public`.
- [X] T008 [P] [US1] Add a failing diagram-coverage test in `backend/tests/test_schema_catalog.py`: every table in `schema_manifest.EXPECTED_TABLES` appears in a mermaid block in `specs/005-schema-reconciliation/spec.md`.

### Implementation for User Story 1

- [X] T009 [US1] Fix any drift found by T006–T008 in `specs/005-schema-reconciliation/spec.md` and `specs/005-schema-reconciliation/data-model.md`; if the migration itself is wrong, record the correction in `specs/005-schema-reconciliation/research.md` instead of editing a merged migration.
- [X] T010 [US1] Confirm `backend/migrations/007_role_cleanup.sql` is absent and `users.role` is present, and record both in `specs/005-schema-reconciliation/quickstart.md` (Step 4).
- [X] T011 [US1] Run `cd backend && uv run pytest tests/test_schema_catalog.py -q` until green and record the output in `specs/005-schema-reconciliation/quickstart.md` (Step 6).

**Checkpoint**: The diagram is executable, not aspirational.

---

## Phase 4: User Story 2 - Reconcile drift without breaking the client (Priority: P2)

**Goal**: Every difference between the supplied diagram and the repository has a complete decision, and no retained or renamed object breaks an existing reader.

**Independent Test**: Walk the reconciliation table and confirm every row has a status, consumer and resolution; then run the booking, learning and data-foundation suites and confirm they pass.

### Tests for User Story 2

- [X] T012 [P] [US2] Add a failing test in `backend/tests/test_schema_catalog.py` that every object in `schema_manifest.ABSENT_OBJECTS` is either absent from `public` or listed with status `scheduled` in the reconciliation table in `specs/005-schema-reconciliation/spec.md`.
- [X] T013 [P] [US2] Add a failing test in `backend/tests/test_schema_catalog.py` that the canonical names `auth_identities`, `mentor_profile_sources`, `mentor_profile_areas`, `class_private_details` exist and the old names `identities`, `mentor_areas` do not.

### Implementation for User Story 2

- [X] T014 [US2] Complete every row in the reconciliation table in `specs/005-schema-reconciliation/spec.md` with all fields from `contracts/reconciliation-record.md`: object, repository reality, canonical name, status, reason, consumer, resolution, live action.
- [X] T015 [US2] For each `renamed`/`moved`/`retained-exception` row, name the reading code (route, service or test) in `specs/005-schema-reconciliation/spec.md`; record `none` only for absent objects (FR-009).
- [X] T016 [US2] Run `cd backend && uv run pytest tests/test_booking.py tests/test_learning.py tests/test_data_foundation.py -q` and record the result in `specs/005-schema-reconciliation/quickstart.md` (Step 6).
- [X] T017 [US2] Confirm no API response shape changed by diffing the models in `backend/mentora/features/learning/models.py` against the current routes and record the check in `specs/005-schema-reconciliation/contracts/schema-inventory.md`.

**Checkpoint**: The reconciliation is complete and the client contract is intact.

---

## Phase 5: User Story 3 - Every supplied data field has a destination (Priority: P3)

**Goal**: Each column of the three CSVs is mapped, derived or explicitly excluded, and the verified counts still hold.

**Independent Test**: Compare every source header with the mapping tables in `spec.md`; dry-run the three files and confirm 1,811 / 420 / 518, 248 open / 270 assigned, 11 unknown years, no salary and no roster accounts.

- [X] T018 [P] [US3] Audit the mapping tables in `specs/005-schema-reconciliation/spec.md` against the real headers of `Data/raw/user.csv`, `Data/raw/tutor.csv`, `Data/raw/course.csv` and add any missing row, including `STT` as excluded.
- [X] T019 [US3] Run the dry-run in `specs/005-schema-reconciliation/quickstart.md` (Step 7) and record the counts: 1,811 roster; 420 tutors with 11 unknown years; 518 classes with `{open: 248, assigned: 270}`; issues contain no personal values.
- [X] T020 [US3] Run the no-salary and no-roster-account checks from `specs/005-schema-reconciliation/quickstart.md` (Steps 5 and 7) and record the zero-row results.
- [X] T021 [US3] Confirm the mapping text states that roster rows never create accounts and imported tutors start unpublished/unreviewed; update `specs/005-schema-reconciliation/spec.md` if either sentence is missing.

**Checkpoint**: The data story is auditable from the spec alone.

---

## Phase 6: User Story 4 - Corrections land safely (Priority: P4)

**Goal**: Any correction is idempotent, rehearsed, and blocked from live application until the spec-004 gate is satisfied.

**Independent Test**: Apply the migrations twice to a disposable database and confirm the second run is a no-op; read the live inventory without writing; confirm no live DDL was executed.

- [X] T022 [P] [US4] Extend `backend/tests/test_migrate.py` with a failing test that running `migrate()` twice leaves the catalogue snapshot identical (idempotency).
- [X] T023 [US4] Run the double migration from `specs/005-schema-reconciliation/quickstart.md` (Step 1) and record the success in the same file.
- [X] T024 [US4] Run the read-only live inventory from `specs/005-schema-reconciliation/quickstart.md` (Step 8) if a project ref is available; otherwise record "not run — no credentials" and leave it unticked. Never run DDL.
- [X] T025 [US4] Confirm the gated-correction procedure in `specs/005-schema-reconciliation/quickstart.md` (Step 9) names written approval, verified backup, rehearsal and the spec-004 gate (FR-010, FR-011).

**Checkpoint**: A correction cannot reach production by accident.

---

## Phase 7: User Story 5 - Privacy is visible in the model (Priority: P5)

**Goal**: Each entity's access note matches the actual RLS policy, and the roster/private details are visibly admin-only.

**Independent Test**: Query `pg_policies` for every table and compare with the access-note table in `spec.md`; confirm the roster and private details have no `mentora_app` public read.

- [X] T026 [P] [US5] Write a failing access-note test in `backend/tests/test_schema_catalog.py`: for every table in `schema_manifest.EXPECTED_TABLES`, an access note exists in `data-model.md` and matches the policy expectation (`public`, `owner`, `requester`, `admin`, `server-only`).
- [X] T027 [US5] Add failing assertions in `backend/tests/test_schema_catalog.py` that `student_directory` and `class_private_details` have no policy granting `mentora_app` a public read, and that `sessions`/`auth_identities` have no `mentora_app` policy at all.
- [X] T028 [US5] Fix any mismatch between `specs/005-schema-reconciliation/data-model.md` and `backend/migrations/005_claims_applications.sql` / `006_resources.sql`; record the corrected policy in the same files.
- [X] T029 [US5] Verify with `psql` on `mentora_pa3_test` that an imported draft profile is invisible and a published+approved profile is visible, and record the result in `specs/005-schema-reconciliation/quickstart.md` (Step 3).

**Checkpoint**: Privacy is part of the map and the map is true.

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Final proof and consistency.

- [X] T030 Run `cd backend && uv run ruff check . && uv run ruff format --check . && uv run pytest -q` and record the actual output in `specs/005-schema-reconciliation/quickstart.md` (Step 6).
- [X] T031 [P] Confirm `git diff --stat frontend/` is empty and record it in `specs/005-schema-reconciliation/quickstart.md` (Step 10).
- [X] T032 [P] Cross-check the three descriptions for consistency: table sets in `spec.md` diagrams, `data-model.md`, `contracts/schema-inventory.md` and `backend/tests/schema_manifest.py` must be identical.
- [X] T033 Run `specs/005-schema-reconciliation/quickstart.md` top to bottom, tick every passed step, and leave live-gated steps unticked.

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: no dependencies.
- **Foundational (Phase 2)**: depends on Setup; blocks every user story test.
- **US1 (Phase 3)**: depends on Foundational. Produces the executable catalogue.
- **US2 (Phase 4)**: depends on US1 (uses the manifest and test file).
- **US3 (Phase 5)**: depends on Setup only; can be worked in parallel with US1/US2.
- **US4 (Phase 6)**: depends on US1 (catalogue snapshot) and is independent of US3.
- **US5 (Phase 7)**: depends on US1 and US2 (access notes and canonical names).
- **Polish (Phase 8)**: depends on all stories.

### User Story Dependencies

- **US1 (P1)**: MVP; no other story needed.
- **US2 (P2)**: requires US1's manifest.
- **US3 (P3)**: independent of US1/US2 except for the shared spec file.
- **US4 (P4)**: requires US1's snapshot.
- **US5 (P5)**: requires US1 and US2.

### Parallel Opportunities

- T001–T003 (three different files).
- T004 and T005 (manifest vs helper).
- T006–T008 (one file each: tests + spec).
- T012/T013 and T018 can run while US1 tests are being written.
- T022 and T026 are separate test files/targets.

---

## Parallel Example: User Story 1

```bash
# Write the three verification groups together:
Task: "catalogue test in backend/tests/test_schema_catalog.py"
Task: "absent-object test in backend/tests/test_schema_catalog.py"
Task: "diagram coverage test in backend/tests/test_schema_catalog.py"
```

One file, so run them sequentially inside that file, but the spec edits (T009) touch a different file and can proceed in parallel.

## Parallel Example: US2 + US3

```bash
Task: "complete reconciliation rows in specs/005-schema-reconciliation/spec.md"
Task: "audit data mapping tables in specs/005-schema-reconciliation/spec.md"
```

Both edit the same spec file; run sequentially. The dry-run (T019) is independent and can run meanwhile.

---

## Implementation Strategy

### MVP First (User Story 1 only)

1. Finish Setup + Foundational.
2. Write and pass the catalogue, absent-object and diagram-coverage tests.
3. Stop: the diagram now provably matches the database.

### Incremental Delivery

1. US1: executable as-built reference.
2. US2: complete reconciliation with consumers named.
3. US3: verified data mapping and counts.
4. US4: idempotency and gated corrections.
5. US5: privacy notes matched to real policies.
6. Polish: full check evidence.

## Notes

- This feature changes documentation and tests; it must not change runtime behaviour or `frontend/`.
- Never apply DDL to the live project without the spec-004 gate.
- The catalogue test is the guard against future diagram drift; keep it in CI.
