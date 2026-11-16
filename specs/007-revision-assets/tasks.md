---
description: "Task list for Revision Assets"
---

# Tasks: Revision Assets

**Input**: Design documents from `specs/007-revision-assets/`

**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/revision-assets.md`, `quickstart.md`

**Tests**: Included because the specification defines independent test criteria and the plan/quickstart require executed API, database and browser evidence. The feature already exists in the learning core; these tasks close, verify and document the contract rather than rebuild a second subsystem.

**Organization**: Tasks are grouped by user story. The feature reuses `backend/mentora/features/learning/` and the existing `/learn` view.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependency on an incomplete task)
- **[Story]**: `[US1]`, `[US2]` or `[US3]` for user-story phases only
- Every task includes an exact file path

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Establish the baseline and confirm the existing revision lifecycle is the correct seam.

- [X] T001 Start the disposable database and run the existing learning baseline: `docker compose up -d --wait db`, then `cd backend && uv run pytest -q tests/test_learning.py && uv run ruff check .`; record exact revision, commands and result in `docs/test/evidence/S4-29/README.md`
- [X] T002 [P] Confirm the existing schema already provides workspaces, versions, consents, requests and assets in `backend/migrations/002_learning.sql`; record that no new migration is planned in `specs/007-revision-assets/data-model.md`
- [X] T003 [P] Compare `GET /openapi.json` with `docs/pa4-implementation/api-contracts.md` and list any mismatch for revision routes in `specs/007-revision-assets/gap-analysis.md`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Turn the specification into a concrete gap list and shared test seams before story work.

**⚠️ CRITICAL**: Complete this phase before starting any user story.

- [X] T004 Create `specs/007-revision-assets/gap-analysis.md` mapping FR-001 through FR-020 and SC-001 through SC-009 to existing code, tests, UI and evidence; mark each row `covered`, `gap` or `deferred`
- [X] T005 [P] Add reusable test helpers for a completed workspace and two-party consent in `backend/tests/helpers.py`; keep existing PA3 helpers unchanged
- [X] T006 [P] Add named deterministic provider failure helpers for timeout, malformed output and refusal in `backend/tests/fakes.py`; never import them from application code
- [X] T007 [P] Confirm participant RLS and consent/request/asset constraints in `backend/migrations/002_learning.sql`; record the check in `specs/007-revision-assets/gap-analysis.md`

**Checkpoint**: The gap list and shared fixtures are ready; user stories can proceed.

---

## Phase 3: User Story 1 - Generate revision assets after a completed session (Priority: P1) 🎯 MVP

**Goal**: A participant can generate a persisted asset set from the selected saved notes after both participants consent.

**Independent Test**: Complete a session with saved notes, record both consents, request assets and verify every required component plus source linkage.

### Tests for User Story 1

- [X] T008 [P] [US1] Add a contract test for `POST /api/workspaces/{workspace_id}/revisions` success and `SavedRevision` shape in `backend/tests/test_revision_contract.py`; assert `summary` has 1–8 entries, `plan` has exactly three days numbered 1, 2 and 3, `quiz` has 3–5 four-distinct-choice items with a matching answer, and `flashcards` has 3–10 items with difficulty `easy`, `medium` or `hard`
- [X] T009 [US1] Add an integration test for both-consent, selected `source_version`, `source_sha256`, persistence after restart and participant-only reads in `backend/tests/test_learning.py`
- [X] T010 [US1] Add an integration test that a repeated successful `request_id` returns the saved asset without a second provider call and that a second successful request appends a second immutable set in `backend/tests/test_learning.py`
- [X] T011 [US1] Add an integration test that an outsider cannot read the workspace or generate assets, and receives 404 rather than a leaky 403, in `backend/tests/test_learning.py`

### Implementation for User Story 1

- [X] T012 [US1] Verify and adjust `RevisionContent` validation in `backend/mentora/features/learning/models.py` against the exact component bounds and source rules
- [X] T013 [US1] Verify and adjust consent, completion, source-version locking, idempotency and asset insertion in `backend/mentora/features/learning/service.py`
- [X] T014 [US1] Verify and adjust typed responses and error envelopes for workspace, consent, completion and revision routes in `backend/mentora/features/learning/api.py`
- [X] T015 [US1] Verify and adjust version/request/asset queries and RLS-safe access in `backend/mentora/features/learning/repository.py` and `backend/migrations/002_learning.sql`

**Checkpoint**: User Story 1 is independently testable: generation, persistence and source linkage work.

---

## Phase 4: User Story 2 - Study with the generated assets (Priority: P2)

**Goal**: A learner can read the saved summary, plan, questions and flashcards, see the source label and understand the AI limitation.

**Independent Test**: Open a saved asset set, reveal every question/flashcard, reload, and verify the same set and source labels remain.

### Tests for User Story 2

- [X] T016 [US2] Extend `backend/tests/e2e/browser_learning.py` to assert the rendered summary, three-day plan, 3–5 quiz items, 3–10 flashcards, source version/provider/model/prompt metadata, shortened source identity and “not proof of mastery” disclosure
- [X] T017 [US2] Extend `backend/tests/e2e/browser_learning.py` to generate a second asset set and assert both sets remain visible after reload with their own source labels

### Implementation for User Story 2

- [X] T018 [P] [US2] Adjust `RevisionView` in `frontend/src/app/learn/page.tsx` to render all components as plain text, expose accessible answer/flashcard disclosures, keep the source label and show the AI-suggestion limitation
- [X] T019 [P] [US2] Update `Revision` and `Workspace` types in `frontend/src/lib/learning-api.ts` if the contract test changes any response shape
- [X] T020 [US2] Ensure `/learn` reloads the workspace snapshot from `GET /api/workspaces/{id}` and never generates assets client-side in `frontend/src/app/learn/page.tsx`

**Checkpoint**: User Story 2 is independently testable: saved assets render completely and survive refresh.

---

## Phase 5: User Story 3 - Recover safely from a failed or stale request (Priority: P3)

**Goal**: Provider/consent/source failures preserve notes and completion, never save partial assets, and allow a safe retry.

**Independent Test**: Force timeout, malformed output, stale source, consent change and request-ID reuse; verify notes/completion are unchanged and a fresh request succeeds.

### Tests for User Story 3

- [X] T021 [P] [US3] Integrate and align timeout, malformed-output and refusal cases in `backend/tests/test_ai_failure_paths.py`; assert no asset is saved and the provider is called only with the selected saved notes
- [X] T022 [P] [US3] Add stale source, consent-revocation and completion-retry cases in `backend/tests/test_learning.py`; assert notes, completion and stored assets remain coherent
- [X] T023 [US3] Add a case that a failed `request_id` cannot be reused, while a fresh UUID retries successfully, in `backend/tests/test_ai_failure_paths.py`

### Implementation for User Story 3

- [X] T024 [US3] Verify and adjust failure status/code mapping (403, 409, 422, 429, 502, 503) and user-safe messages in `backend/mentora/features/learning/service.py` and `backend/mentora/ai/adapter.py`
- [X] T025 [US3] Verify and adjust one-pending-request enforcement, the three-attempts-per-minute limit and the no-automatic-retry rule in `backend/mentora/features/learning/service.py`
- [X] T026 [US3] Verify and adjust the post-call check that discards output when source, completion, consent or request state changed in `backend/mentora/features/learning/service.py` and `backend/mentora/features/learning/repository.py`
- [X] T027 [US3] Add clear failure, retry and “saved notes are safe” copy to `frontend/src/app/learn/page.tsx` without exposing provider internals

**Checkpoint**: User Story 3 is independently testable: failure recovery is safe and no partial content is shown.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Documentation, security review, end-to-end validation and delivery evidence.

- [X] T028 [P] Update `docs/pa4-implementation/api-contracts.md` with the revision asset contract, source labels, idempotency, error codes and “no live provider in regression” rule
- [X] T029 [P] Perform a privacy/security review of `backend/mentora/features/learning/service.py`, `backend/mentora/ai/adapter.py` and `frontend/src/app/learn/page.tsx`; confirm participant RLS, consent, no HTML injection, no secret logging and no audio/video capture
- [X] T030 Run the `specs/007-revision-assets/quickstart.md` API, frontend and browser checks; record exact commands and results in `docs/test/evidence/S4-29/README.md`
- [X] T031 Run the full backend and frontend verification (`cd backend && uv run ruff check . && uv run ruff format --check . && uv run pytest -q`; `cd frontend && bun run lint && bun run build`) and record actual results, including skipped/live-provider checks, in `docs/test/evidence/S4-29/README.md`
- [ ] T032 Prepare a Conventional Commit branch and PR with the exact revision, commands, results and evidence in `docs/test/evidence/S4-29/README.md`; tick the completed `specs/007-revision-assets/tasks.md` items, request review from Hao Lam and update Jira evidence before Done

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies; start immediately.
- **Foundational (Phase 2)**: Depends on Setup; blocks all user stories.
- **User Stories (Phase 3–5)**: Depend on Foundational. They may run in parallel, but the priority order is US1 → US2 → US3.
- **Polish (Phase 6)**: Depends on the desired user stories being complete.

### User Story Dependencies

- **US1 (P1)**: No dependency on other stories; this is the MVP.
- **US2 (P2)**: Depends on US1’s saved-asset contract; independently testable through the `/learn` view.
- **US3 (P3)**: Depends on US1’s generation lifecycle; independently testable through forced failures.

### Within Each User Story

- Tests before implementation changes; the new tests must fail first only where behaviour is actually missing.
- Models before services; services before routes; routes before UI integration.
- Run the story checkpoint before moving to the next priority.

### Parallel Opportunities

- T002 and T003 can run together after T001.
- T005, T006 and T007 are different files and can run together after T004.
- T008 (new contract file) can run alongside T009–T011 (same learning test file, sequential).
- T018 and T019 are different files and can run together; T020 follows them.
- T021 and T022 are different files and can run together; T023 follows T021.
- T028 and T029 are independent documentation/review tasks.

---

## Parallel Example: User Story 1

```bash
# Contract test and the first integration test touch different files:
Task: "T008 contract test in backend/tests/test_revision_contract.py"
Task: "T009 consent/source/persistence test in backend/tests/test_learning.py"
```

## Parallel Example: User Story 2

```bash
# UI component and shared client types are separate files:
Task: "T018 adjust RevisionView in frontend/src/app/learn/page.tsx"
Task: "T019 update Revision/Workspace types in frontend/src/lib/learning-api.ts"
```

## Parallel Example: User Story 3

```bash
# Provider failure cases and stale/consent cases are separate files:
Task: "T021 timeout/malformed/refusal cases in backend/tests/test_ai_failure_paths.py"
Task: "T022 stale source/consent/retry cases in backend/tests/test_learning.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1 and Phase 2.
2. Complete Phase 3 (US1).
3. Stop and validate generation, persistence, consent and source linkage independently.
4. Do not add US2/US3 UI or recovery polish until the US1 checkpoint passes.

### Incremental Delivery

1. Setup + Foundational → gap list and fixtures ready.
2. US1 → generation and persistence are demonstrable.
3. US2 → the saved set is readable and survives refresh.
4. US3 → failure recovery is safe and retryable.
5. Polish → contracts, evidence and PR.

### Parallel Team Strategy

- One developer owns the backend generation lifecycle (US1/T012–T015).
- One developer owns the `/learn` rendering and types (US2/T018–T019).
- One developer owns failure-path tests and recovery copy (US3/T021–T027) after US1.
- Keep `backend/tests/test_learning.py` and `browser_learning.py` single-owner to avoid merge conflicts.

---

## Notes

- [P] means different files and no dependency on an incomplete task.
- The existing PA3 booking slice and unmodified learning tests must remain green.
- Do not add a second revision subsystem or a new asset table.
- Do not use a live provider in regression; keep live checks opt-in and separately labelled.
- A skipped or blocked check stays visible in evidence; it is never counted as a pass.
- Human PR approval by a different teammate is required before Done.
