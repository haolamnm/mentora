# Tasks: Supabase-ready mentorship data foundation

**Input**: Design documents from `/specs/003-supabase-data-model/`  
**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/`, `quickstart.md`

**Organization**: Tasks follow the five user stories in `spec.md`. Tests are included because `AGENTS.md` requires test-first development and database behavior verification. Each user-story phase defines an independent acceptance check.

## Format: `[ID] [P?] [Story?] Description`

- **[P]** means the task edits separate files and can run in parallel after its listed dependencies.
- **[USn]** maps a task to the numbered user story in `spec.md`.
- Every task includes the concrete file path(s) to create or change.

## Phase 1: Setup

**Purpose**: Prepare synthetic test inputs without copying real-person data into automated fixtures.

- [X] T001 [P] Add synthetic CSV fixtures with Vietnamese text, quoted commas, an eight-character student number, graduation year `0`, blank delivery mode, source statuses, and an unmapped label in `backend/tests/fixtures/data_foundation/user.csv`, `backend/tests/fixtures/data_foundation/tutor.csv`, and `backend/tests/fixtures/data_foundation/course.csv`.
- [X] T002 [P] Add a synthetic HTML resource and a minimal valid PDF fixture, with no real student names or third-party content, in `backend/tests/fixtures/data_foundation/materials/sample.html` and `backend/tests/fixtures/data_foundation/materials/sample.pdf`.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Establish shared identity, role, taxonomy, import-batch, and RLS foundations before any user-story implementation.

**⚠️ CRITICAL**: Complete this phase before starting user-story implementation.

- [X] T003 Write failing migration/integration tests for role backfill, identity uniqueness, catalogue/alias uniqueness, import-batch states, grants, and `mentora_app` RLS behavior in `backend/tests/test_data_foundation.py`.
- [X] T004 Create `backend/migrations/003_data_foundation.sql` with `user_roles` roles exactly `learner`, `mentor`, `admin`; `users.status` exactly `active`, `suspended`, `deleted` with existing users backfilled to `active`; `auth_identities` unique on `(provider, provider_subject)`; `teaching_levels.category` exactly `grade`, `preschool`, `exam_prep`, `special`; parent-scoped area names; unique normalized aliases; and `import_batches.state` exactly `running`, `completed`, `partial`, `failed`, `rolled_back`. Backfill `user_roles` from `users.role` without dropping the legacy column yet, enable RLS, and set explicit least-privilege grants.
- [X] T005 Update role resolution and seed compatibility in `backend/mentora/core/security.py`, `backend/mentora/features/auth/demo.py`, and `backend/mentora/features/auth/api.py`: authorization checks MUST use membership in `user_roles`; keep the current synthetic cookie local/demo-only; never accept an actor ID from request data; and do not store provider credentials in `auth_identities`.
- [X] T006 Update the mentor-role discovery/write predicates and RLS helper in `backend/mentora/features/learning/repository.py` and `backend/migrations/003_data_foundation.sql` to use `user_roles`, then run regression tests in `backend/tests/test_booking.py`, `backend/tests/test_learning.py`, and `backend/tests/test_data_foundation.py`.

**Checkpoint**: Existing booking/learning role behavior still passes, and the shared schema/RLS foundation is ready.

---

## Phase 3: User Story 1 - Import the three source datasets safely and repeatably (Priority: P1) 🎯 MVP

**Goal**: Import roster, tutor, and class CSV data idempotently, preserving all approved source attributes and reporting unresolved mappings without storing salary or creating accounts.

**Independent Test**: Import the synthetic fixtures into an empty disposable database, verify the expected stored records and issue report, rerun the same checksums, and confirm zero duplicate records and zero salary values.

### Tests for User Story 1 (write first)

- [X] T007 [US1] Write failing integration tests in `backend/tests/test_data_import.py` for CSV BOM/quoting, source-scoped IDs, the user/tutor/class mappings, graduation year `0` → null, the approved status mapping, unmapped labels, partial failure reporting, idempotent reruns, and proof that salary values never reach persisted rows or reports.

### Implementation for User Story 1

- [X] T008 [US1] Create `backend/migrations/004_tutor_directory_classes.sql` for `student_directory`, the evolved `mentor_profiles`, `mentor_profile_sources`, `classes`, `class_private_details`, and profile/class taxonomy joins. Enforce non-empty unique text `student_number`; lowercase unique roster email; nullable unique `verified_user_id`; nullable unique profile owner; `origin` exactly `mentora` or `external`; occupation exactly `student`, `teacher`, or `graduate`; delivery mode exactly `online`, `offline`, `both` or null; graduation year null or `1900..2100`; `bio` length `0..2000`; publication state `draft|published|hidden`; review state `pending|approved|rejected`; class state `open|assigned`; positive-or-null session counts/duration; and source/source-ID paired nullability with unique `(source, source_id)`. Add first/last import-batch references and RLS/grants for roster and private class details.
- [X] T009 [US1] Implement parameterized, transaction-scoped insert/upsert and issue-report methods in `backend/mentora/features/directory/repository.py`; source identity MUST be `(source, source_id)`, and re-imports MUST preserve profile ownership, claims, moderation state, and user-managed fields.
- [X] T010 [US1] Implement CSV parsing and source normalization in `backend/mentora/features/admin/imports.py`: use `csv.DictReader` before splitting list cells; map aliases without guessing; store exact address, source URL, raw status, schedule, student context, and requirements only in protected details; drop both salary columns before staging/logging/persistence; do not create `users` rows or match accounts by email/name.
- [X] T011 [US1] Add the server-side CLI in `scripts/import_data_foundation.py` with dry-run as default, explicit `--apply`, aggregate-only reports, and `MENTORA_IMPORT_DATABASE_URL` supplied through environment configuration. Refuse the demo database name `mentora_s4` and never accept a connection secret on the command line.
- [X] T012 [US1] Run the dry-run against `Data/raw/user.csv`, `Data/raw/tutor.csv`, and `Data/raw/course.csv`; verify aggregate counts of 1,811 / 420 / 518, the proposed 248 `open` / 270 `assigned` mapping, 11 unknown graduation years, and no names/emails/addresses/salary in the report; record the aggregate result in `specs/003-supabase-data-model/quickstart.md`.
- [ ] T013 [US1] After data-owner approval of the status mapping and source/privacy review, apply the three CSVs to a fresh isolated non-production database using `scripts/import_data_foundation.py`; rerun the same files and verify stable counts, no duplicates, and no changes to claimed/user-edited records in `specs/003-supabase-data-model/quickstart.md`.

**Checkpoint**: The three CSV datasets are importable and auditable without publishing unreviewed records or persisting salaries.

---

## Phase 4: User Story 2 - Discover mentors and open classes without exposing private data (Priority: P2)

**Goal**: Let learners search approved tutor profiles and open classes while limiting public responses to reviewed fields and coarse location.

**Independent Test**: As a learner, search approved profiles/classes and verify unclaimed profiles are labeled external/unverified; verify hidden records, roster data, source URLs, exact addresses, and student details are not returned.

### Tests for User Story 2 (write first)

- [ ] T014 [US2] Write failing API/RLS tests in `backend/tests/test_directory_api.py` for published/review-approved mentors, unclaimed `user_id: null`, open-only class discovery, empty results, private class details, and 404 behavior for unauthorized access; assert the public projection omits roster and source/private fields.

### Implementation for User Story 2

- [ ] T015 [US2] Update mentor discovery and profile projections in `backend/mentora/features/learning/models.py`, `backend/mentora/features/learning/repository.py`, `backend/mentora/features/learning/service.py`, and `backend/mentora/features/learning/matching.py`: use normalized subject/level/area links; retain `course` as a subject-filter alias; add stable `profile_id`, nullable `user_id`, `origin`, `is_imported`, and `is_verified`; preserve the existing `match` shape and use canonical subject labels for legacy `courses` output.
- [ ] T016 [US2] Implement class list/private-detail schemas and use cases in `backend/mentora/features/directory/models.py`, `backend/mentora/features/directory/repository.py`, `backend/mentora/features/directory/service.py`, and `backend/mentora/features/directory/api.py`; public `GET /api/classes` returns only open records, coarse area, approved schedule summary, and safe taxonomy labels; private details require admin, requester, or accepted tutor.
- [ ] T017 [P] [US2] Update `frontend/src/lib/learning-api.ts` and `frontend/src/app/learn/page.tsx` to key cards by `profile_id`, accept nullable `user_id`, and visibly label imported/unclaimed profiles without implying verification.
- [ ] T018 [P] [US2] Add `frontend/src/lib/directory-api.ts` and `frontend/src/app/classes/page.tsx` for subject/level/area filters, open-class results, coarse-area display, and an explicit empty state with a clear-filters action.
- [ ] T019 [US2] Wire the directory router in `backend/mentora/main.py` and verify the story with `backend/tests/test_directory_api.py`, the existing `/learn` client, and the local `/classes` journey; record any API compatibility change in `specs/003-supabase-data-model/contracts/api.md`.

**Checkpoint**: Learners can discover approved records; private roster/class fields remain inaccessible.

---

## Phase 5: User Story 3 - A tutor claims an imported profile and applies to a class (Priority: P3)

**Goal**: Verify imported profile ownership and support one current application per tutor/class with at most one accepted tutor.

**Independent Test**: Claim an unowned profile, reject a duplicate claim, apply to an open class, accept competing applications concurrently, and verify one accepted application and an assigned class with an event history.

### Tests for User Story 3 (write first)

- [ ] T020 [US3] Write failing integration/concurrency tests in `backend/tests/test_claims_applications.py` for claim approval/rejection, one profile owner, one profile per account, application states, reapplication history, assigned-class rejection, and simultaneous acceptance attempts.

### Implementation for User Story 3

- [ ] T021 [US3] Create `backend/migrations/005_claims_applications.sql` with `mentor_profile_claims.state` exactly `pending|approved|rejected|withdrawn`, at most one pending claim per profile, and unique profile ownership; create `class_applications.state` exactly `pending|accepted|rejected|withdrawn`, unique `(class_id, tutor_profile_id)`, application note length `0..2000`, immutable `application_events`, and a partial unique index allowing at most one accepted application per class.
- [ ] T022 [US3] Implement profile-claim submission and administrator review in `backend/mentora/features/directory/service.py`; on approval, set the owner and claim state in one transaction, store no proof document, and return a non-disclosing error for already-owned profiles.
- [ ] T023 [US3] Implement application submission/decision in `backend/mentora/features/directory/service.py`; lock the class before decisions, require the caller to own the claimed tutor profile, atomically set the accepted application and class state, close other pending applications, and append event history.
- [ ] T024 [US3] Add claim/application routes and response models in `backend/mentora/features/directory/api.py` and wire any admin router in `backend/mentora/main.py`; actor IDs come only from `current_user`, and unauthorized private resources retain 404 behavior.
- [ ] T025 [P] [US3] Add claim and application actions/statuses to `frontend/src/lib/directory-api.ts`, `frontend/src/app/classes/page.tsx`, and `frontend/src/app/learn/page.tsx`; disable actions for unclaimed/non-owned profiles and assigned classes.
- [ ] T026 [US3] Run `backend/tests/test_claims_applications.py` and verify races, rejected/withdrawn reapplication, and RLS behavior under `mentora_app` without relying only on service-level checks.

**Checkpoint**: A verified tutor can claim one profile and apply; the class assignment invariant holds under concurrent decisions.

---

## Phase 6: User Story 4 - A student contributes a study resource (Priority: P4)

**Goal**: Allow contributors to add reviewed resource metadata and let learners find approved resources by subject/level, with hosted files private in R2.

**Independent Test**: Add an external-link resource as a contributor, verify an unclassified/unreviewed resource is unpublished, publish an approved classified resource, and validate authorized download behavior using a fake R2 signer.

### Tests for User Story 4 (write first)

- [ ] T027 [US4] Write failing resource API/RLS tests in `backend/tests/test_resources.py` for required title/contributor/time, one-and-only-one location (`r2_object` or `external_url`), optional subject/level, unreviewed/unclassified invisibility, duplicate URL/checksum reporting, and owner/admin-only edits.

### Implementation for User Story 4

- [ ] T028 [P] [US4] Create `backend/migrations/006_resources.sql` for `resources.location_kind` exactly `r2_object|external_url`, exactly one matching location, nullable subject/level references, `review_state` exactly `pending|approved|rejected`, `publication_state` exactly `draft|published|hidden`, and RLS/grants/indexes; publication requires review approval and at least one subject or level.
- [ ] T029 [P] [US4] Add private R2 settings and storage signing adapter in `backend/mentora/core/config.py` and `backend/mentora/features/resources/storage.py`; keep credentials server-side, issue short-lived GET URLs only, and never persist/log signed URLs.
- [ ] T030 [US4] Implement resource metadata repository/service/routes in `backend/mentora/features/resources/repository.py`, `backend/mentora/features/resources/service.py`, `backend/mentora/features/resources/api.py`, and `backend/mentora/main.py`; client contributions accept reviewed external URLs, while R2 object keys can only be assigned by the server-side ingestion workflow.
- [ ] T031 [US4] Add a reviewed-material inventory/transfer command in `scripts/import_resources.py` that inventories `Data/raw/materials/`, reports 240 PDFs and one HTML file plus checksums, and uploads only approved files to a private R2 bucket; default to dry-run and do not upload/publish before rights review.
- [ ] T032 [P] [US4] Add resource types and contributor flows in `frontend/src/lib/resources-api.ts` and `frontend/src/app/resources/page.tsx`; new resources remain pending and the client cannot set uploader, review state, publication state, or arbitrary R2 object keys.
- [ ] T033 [US4] Run `backend/tests/test_resources.py` with the fake storage adapter and verify the local inventory against `Data/raw/materials/`; do not upload the source materials during automated tests.

**Checkpoint**: Learners can find approved resources; file access is authorized and source material stays private until reviewed.

---

## Phase 7: User Story 5 - An administrator audits provenance and reverses a bad import (Priority: P5)

**Goal**: Provide aggregate batch reports, safe rollback, and alias resolution without deleting records linked to real users or later imports.

**Independent Test**: Import two batches, re-import a changed source record, claim/edit one row, roll back each batch, and verify only untouched records first created and last seen in the target batch are removed; conflicts remain and are flagged.

### Tests for User Story 5 (write first)

- [ ] T034 [US5] Write failing batch audit/rollback tests in `backend/tests/test_import_rollback.py` for first/last batch references, created-vs-updated rows, later-batch sightings, claimed/edited records, sanitized summaries, and alias resolution affecting future imports only.

### Implementation for User Story 5

- [ ] T035 [US5] Implement batch summaries and rollback in `backend/mentora/features/admin/imports.py` and `backend/mentora/features/directory/repository.py`: remove only rows whose first and last import batch equal the target and which have no owner/user edits; preserve and flag all later-seen, claimed, or edited rows; mark the batch `rolled_back` atomically.
- [ ] T036 [US5] Add `--rollback <batch-id>` preview and explicit `--apply` behavior to `scripts/import_data_foundation.py`; reports include counts and row numbers only, never names, IDs from the roster, salaries, addresses, or raw student notes.
- [ ] T037 [US5] Implement administrator alias resolution at `POST /api/admin/catalogue-aliases` in `backend/mentora/features/admin/api.py`, `backend/mentora/features/admin/imports.py`, and `backend/mentora/main.py`; reject normalized aliases already mapped to a different subject, level, or area.
- [ ] T038 [US5] Run `backend/tests/test_import_rollback.py` and verify the admin alias flow maps a previously unresolved synthetic label on the next import without modifying past records.

**Checkpoint**: Administrators can audit and reverse imports safely, with conflicts preserved for review.

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Complete compatibility cleanup, documentation, query validation, and deployment gates.

- [ ] T039 Create `backend/migrations/007_role_cleanup.sql` to remove the transitional `users.role` column only after `backend/mentora/core/security.py`, `backend/mentora/features/auth/`, `backend/mentora/features/learning/`, demo seed data, RLS policies, and frontend role projections use `user_roles`; update existing tests to prove no consumer reads the old column.
- [ ] T040 [P] Update `docs/analysis-and-design/software_architecture_document.md` and `specs/003-supabase-data-model/quickstart.md` with the finalized identity mapping, migration ownership, RLS/private-data split, R2 access flow, import commands, and release gates.
- [ ] T041 Verify discovery indexes and the under-one-second target using the full synthetic dataset in `backend/tests/test_data_performance.py`; adjust only the planned indexes in `backend/migrations/004_tutor_directory_classes.sql` and `backend/migrations/006_resources.sql` when measurements justify it.
- [ ] T042 Run required backend checks from `backend/` (`uv run ruff check .`, `uv run ruff format --check .`, `uv run pytest -q`) and frontend checks from `frontend/` (`bun run lint`, `bun run build`); record actual results in `specs/003-supabase-data-model/quickstart.md`.
- [ ] T043 After a human approves an isolated Supabase staging target, rehearse migrations with the dedicated migration connection, verify grants/RLS as the restricted runtime role, verify the Supabase Auth subject mapping, and check R2 quota/cost using synthetic data only; record evidence in `specs/003-supabase-data-model/quickstart.md` and do not import real roster/listing data until source and privacy approvals are recorded.

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies; synthetic fixtures can be prepared first.
- **Foundational (Phase 2)**: Depends on Setup; establishes role, identity, catalogue, import-batch, grants, and RLS primitives. Blocks every story.
- **User Story 1 (Phase 3)**: Depends on Foundational; creates/imports the roster, tutor profiles, and class requests.
- **User Story 2 (Phase 4)**: Depends on the profile/class schema and seeded/imported fixture rows from US1.
- **User Story 3 (Phase 5)**: Depends on US1 profile/class entities; shares `features/directory/` files with US2, so avoid simultaneous edits to those same files.
- **User Story 4 (Phase 6)**: Depends only on Foundational catalogues and account/RLS primitives; can be developed in parallel with US1–US3 by reserving migration `006` and separate resource files. Actual R2 upload remains rights-gated.
- **User Story 5 (Phase 7)**: Depends on US1 importer and on US4 only for resource-batch rollback coverage.
- **Polish (Phase 8)**: Depends on all selected stories, especially role consumer migration before dropping `users.role`.

### User Story Dependencies

- **US1 (P1)**: First functional MVP after Foundational; no dependency on later stories.
- **US2 (P2)**: Requires US1 schema/fixtures; its read-only endpoint and privacy tests can be independently validated.
- **US3 (P3)**: Requires US1 profile/class records; claim and application lifecycle is independently tested with synthetic records.
- **US4 (P4)**: Can proceed after Foundational in parallel with US1–US3 if migration numbering and file ownership are reserved.
- **US5 (P5)**: Requires imported entities from US1; include US4 only when resource batches are included in rollback.

### Within Each User Story

- Write the story's failing database/API tests before implementation (per `AGENTS.md` test-first workflow).
- Apply the story migration before its repository/service code; preserve the single migration runner.
- Keep route handlers thin; services own authorization, lock ordering, transactions, and `act_as`; repositories use the caller's connection.
- Run the independent test at each story checkpoint before starting dependent stories.

### Parallel Opportunities

- `T001` and `T002` create different synthetic fixture files and can run in parallel.
- After Foundational, US4's resource schema/storage/UI work can proceed separately from directory stories if migration numbers and shared files are reserved.
- In US2, `T017`/`T018` frontend work can run alongside backend work after the response contract is agreed; their files are separate.
- In US3, `T025` frontend actions can run alongside backend endpoints after the claim/application contract is stable.
- In US4, `T028` schema migration and `T029` R2 adapter/config can run in parallel after resource test cases/API contract are agreed.
- Do not parallelize tasks that edit the same migration, `features/directory/service.py`, `main.py`, or the same frontend page.

## Parallel Example: User Story 2

```text
After T014 acceptance tests define the API shape:
- T015: update the mentor discovery backend in backend/mentora/features/learning/.
- T016: implement class-list/private-detail backend in backend/mentora/features/directory/.
- T017: update frontend/src/lib/learning-api.ts and frontend/src/app/learn/page.tsx.
- T018: add frontend/src/lib/directory-api.ts and frontend/src/app/classes/page.tsx.
```

## Implementation Strategy

### MVP First (US1)

1. Complete Setup and Foundational phases.
2. Implement US1 with synthetic fixtures and the P1 import tests.
3. Run the CSV dry-run and verify aggregate mappings without printing personal or salary data.
4. Apply only to a fresh isolated non-production database after status/source review; rerun to prove idempotency.
5. Stop and validate US1 before exposing discovery endpoints.

### Incremental Delivery

1. Deliver the import/data foundation with sensitive data private.
2. Add learner discovery (US2) and verify public projections/RLS.
3. Add claims/applications (US3) with concurrency safeguards.
4. Add resources (US4) with private R2 and legal/source review.
5. Add batch rollback and alias resolution (US5), then complete polish and staging gates.

### Notes

- `[P]` tasks touch separate files and have no incomplete dependency; all other tasks are sequential within their listed phase.
- Story labels map directly to the five stories in `spec.md`.
- Automated fixtures must be synthetic; the actual `Data/raw/` files are used only in controlled dry-run/staging steps with aggregate-only reports.
- Keep migrations additive/idempotent and never run tests/imports against `mentora_s4`.
- Production data stays disabled until Supabase Auth-to-FastAPI mapping, source rights, status mapping, and zero-cost quotas are approved.
