---
description: "Task list for PA3 project plan and vision document revision"
---

# Tasks: PA3 Project Plan and Vision Document Revision

**Input**: Design documents from `/specs/001-pa3-doc-revision/`

**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/`, `quickstart.md`

**Tests**: No automated test suite was requested. Validation tasks are included in the final Polish phase and follow `quickstart.md`.

**Organization**: Tasks are grouped by user story so each story can be reviewed and delivered independently. This is a documentation-only feature; no task may modify `src/`, `ui-prototype/`, `scripts/`, or any document other than the two targets and `Changes.md`.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1-US5)
- Every task includes an exact repository-relative file path

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Freeze the PA2 baseline and establish the evidence and attribution inputs that every story needs.

- [ ] T001 [P] Record the PA2 baseline commit hash, the SHA-256 hashes of `docs/management/project_plan.md` and `docs/requirements/vision_document.md`, and the allowed-path list (`docs/management/project_plan.md`, `docs/requirements/vision_document.md`, `Changes.md`, plus their PDFs) in `specs/001-pa3-doc-revision/baseline.md`
- [ ] T002 [P] Verify that `docs/pa2/pa2-2026.md` and `docs/pa3/pa3-2026.md` are treated as read-only, and record the exact PA3 Section A/B requirements (one `Changes.md` per submission, dated per-section attribution, PDF submission) in `specs/001-pa3-doc-revision/requirements-source.md`
- [ ] T003 [P] Build the author/reviewer/editor name map for all five Group 09 members from `README.md` and record it, with the rule that author and reviewer must differ, in `specs/001-pa3-doc-revision/attribution-map.md`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Create the root change-log skeleton and the transcribed TA feedback register. Every story writes into or reads from these artefacts.

**⚠️ CRITICAL**: No user story work may begin until this phase is complete.

- [ ] T004 Create `Changes.md` at the repository root with the exact skeleton from `specs/001-pa3-doc-revision/contracts/changes-md-contract.md`: title, metadata block (Version 1.3, Date 2026-11-06), "How to Read This Log", section 1 for `project_plan.md`, section 2 for `vision_document.md`, section 3 Feedback Closure Matrix, and section 4 Verification Summary
- [ ] T005 Transcribe every PA2-2026 TA note about the plan and the vision document into the Feedback Closure Matrix in `Changes.md` with IDs `TA-PLAN-NN` and `TA-VIS-NN`; include document, section, observation, and severity; if no written feedback artefact exists, reconstruct from the team's recorded TA meeting notes and flag any reconstruction in the row
- [ ] T006 Document the ID conventions (`PLAN-CNN`, `VIS-CNN`, `TA-PLAN-NN`, `TA-VIS-NN`, `DEF-NN`), the version/date values, and the resolved-versus-deferred distinction in the "How to Read This Log" section of `Changes.md`
- [ ] T007 Confirm that every section in `docs/management/project_plan.md` and `docs/requirements/vision_document.md` either has an attribution line immediately after its header or is listed for repair in a section inventory appended to `specs/001-pa3-doc-revision/baseline.md`

**Checkpoint**: `Changes.md` exists with a complete feedback register; the baseline and attribution inputs are recorded. All stories can now start.

---

## Phase 3: User Story 1 - Revise the Project Plan Against PA2 TA Feedback (Priority: P1) 🎯 MVP

**Goal**: Publish `docs/management/project_plan.md` v1.3 with every PA2 plan note visibly resolved, all 11 functional groups traceable, and consistent attribution.

**Independent Test**: A reviewer compares `docs/management/project_plan.md` v1.3 with the PA2 baseline and the plan rows of the Feedback Closure Matrix and can point to a revised passage for every plan note.

- [ ] T008 [US1] Update the header block of `docs/management/project_plan.md` to `Version: 1.3`, `Date: 2026-11-06`, and the confirmed author/reviewer/editor names from `specs/001-pa3-doc-revision/attribution-map.md`
- [ ] T009 [US1] Resolve every `TA-PLAN-NN` note by editing the affected sections of `docs/management/project_plan.md`; for each note, make the missing detail explicit rather than paraphrasing the existing text
- [ ] T010 [US1] Reconcile the 10-group versus 11-group discrepancy throughout `docs/management/project_plan.md` (WBS 1.5.1-1.5.11, Section 1.5, Section 1.11 summary, and any schedule text) by stating 10 product groups plus 1 documentation/QA/delivery group
- [ ] T011 [US1] Add or repair the per-section attribution line immediately after every graded section header in `docs/management/project_plan.md`, using `*Author: ... | Review: ... | Edit: ...*` per `specs/001-pa3-doc-revision/contracts/document-metadata-contract.md`
- [ ] T012 [US1] Add one `PLAN-CNN` row per revised section to the `project_plan.md` table in `Changes.md`, with a non-empty PA2 baseline, a differing PA3 revision, a grading rationale, author, and a different reviewer
- [ ] T013 [US1] Link each resolved plan note in the Feedback Closure Matrix of `Changes.md` to its `PLAN-CNN` row, and change the disposition from open to `Resolved`; record any deferred note as `Deferred` with a justification and an owner

**Checkpoint**: The project plan is v1.3, every plan note is closed in the matrix, and the plan change rows exist.

---

## Phase 4: User Story 2 - Revise the Vision Document Against PA2 TA Feedback (Priority: P1) 🎯 MVP

**Goal**: Publish `docs/requirements/vision_document.md` v1.3 with testable functional requirements, measurable non-functional requirements, refreshed alternatives/competitors and user environments, and no duplicated sections.

**Independent Test**: A reviewer maps every `TA-VIS-NN` note to a revised passage and confirms that every functional requirement has a stable identifier and a verifiable expected behaviour.

- [ ] T014 [US2] Update the header block of `docs/requirements/vision_document.md` to `Version: 1.3`, `Date: 2026-11-06`, and the confirmed author/reviewer/editor names
- [ ] T015 [US2] Remove or reconcile the duplicated "Product Perspective", "Assumptions and Dependencies", and "Product Features & User Workflows" blocks in `docs/requirements/vision_document.md` so each section appears exactly once with a single continuous numbering scheme
- [ ] T016 [US2] Resolve every `TA-VIS-NN` note by editing the affected sections of `docs/requirements/vision_document.md`, making the added detail explicit and verifiable
- [ ] T017 [US2] Rewrite the functional requirements in `docs/requirements/vision_document.md` so each requirement has a stable `FR-XXX` identifier, a single testable behaviour, and coverage of all 11 functional groups
- [ ] T018 [US2] Make each non-functional requirement in `docs/requirements/vision_document.md` measurable for usability (WCAG 2.2 AA), reliability/availability, performance efficiency, security and AI safety, zero-cost operation, and platform compatibility
- [ ] T019 [US2] Refresh the alternatives and competitors subsection, the user environment narrative, the stakeholder/user summaries, and the assumptions in `docs/requirements/vision_document.md` so they reflect the PA3 scope and the current technology baseline
- [ ] T020 [US2] Add or repair the per-section attribution line immediately after every graded section header in `docs/requirements/vision_document.md`
- [ ] T021 [US2] Add one `VIS-CNN` row per revised section to the `vision_document.md` table in `Changes.md`, with baseline, revision, rationale, author, and a different reviewer
- [ ] T022 [US2] Link each resolved vision note in the Feedback Closure Matrix of `Changes.md` to its `VIS-CNN` row and set the disposition to `Resolved`; record deferrals with justification and owner

**Checkpoint**: The vision document is v1.3, both P1 document stories are complete, and all TA notes have a linked change.

---

## Phase 5: User Story 3 - Provide a Complete, Gradeable Changes Log (Priority: P1) 🎯 MVP

**Goal**: Finalize `Changes.md` as a standalone, gradeable log that a TA can use without opening the source documents.

**Independent Test**: A TA opens `Changes.md` alone and, for any section, can state the PA2 baseline, the PA3 revision, the rationale, the author, and the reviewer.

- [ ] T023 [US3] Validate the structure of `Changes.md` against `specs/001-pa3-doc-revision/contracts/changes-md-contract.md`: all required headings, column order, table formatting, and one file at the repository root
- [ ] T024 [US3] Complete the Feedback Closure Matrix in `Changes.md` so every `TA-PLAN-NN` and `TA-VIS-NN` row has a disposition, a change ID or `DEF-NN`, and a justification for any deferral
- [ ] T025 [US3] Audit every changed section in both target documents with `git diff` and add any missing `PLAN-CNN` or `VIS-CNN` row to `Changes.md`; remove rows that describe no actual change
- [ ] T026 [US3] Enforce ID uniqueness, ordering by section number within each document section, and the rule that author and reviewer are different people in `Changes.md`
- [ ] T027 [US3] Write the Verification Summary in `Changes.md` with checkboxes and evidence references for version consistency, change coverage, feedback closure, 11-group traceability, and PDF build results

**Checkpoint**: `Changes.md` satisfies the contract and proves closure of every PA2 note.

---

## Phase 6: User Story 4 - Replan Schedule, Milestones, and Risks with Actual Velocity (Priority: P2)

**Goal**: Re-baseline the 5-sprint schedule, the multi-sprint build plan, and the risk register from measured Sprint 2 velocity without removing any of the 11 functional groups and while reserving a Sprint 5 integration buffer.

**Independent Test**: A reviewer compares the measured Sprint 2 velocity with the revised Sprint 3-5 allocations, confirms the arithmetic, confirms all 11 groups remain, and confirms a named buffer before the release candidate.

- [ ] T028 [US4] Measure Sprint 2 velocity from the Jira board export and `git_log.txt` as completed tasks over committed tasks, record the raw counts, the source, and the computation in the schedule section of `docs/management/project_plan.md`
- [ ] T029 [US4] Rewrite both schedule representations in `docs/management/project_plan.md` — the Sprint Calendar in Section 1.6 and the Five-Sprint Scrum Schedule in Section 2.3 — so they use the measured velocity, state the resulting Sprint 3-5 capacity, and keep the team-contract windows
- [ ] T030 [US4] Re-baseline the Multi-Sprint Software Build Plan in Section 2.5 of `docs/management/project_plan.md` so every build milestone date, scope, deployment target, and exit gate matches the revised sprint schedule
- [ ] T031 [US4] Update the Risk Management Matrix in Section 1.10 and the expanded risk register in Section 2.6 of `docs/management/project_plan.md` with current probability, impact, mitigation, trigger, contingency, owner, and review cadence, including velocity shortfall, Sprint 5 integration compression, and Mermaid/PDF tooling risk
- [ ] T032 [US4] Apply the preserve-the-group de-scope rule in `docs/management/project_plan.md`: keep all 11 WBS identifiers, mark any reduced capability as `Depth: Reduced` with the deferred capability named, and do not delete a group
- [ ] T033 [US4] Add the named Sprint 5 integration and defect-fix buffer to `docs/management/project_plan.md`, with the feature freeze on 2026-12-25, the buffer window 2026-12-26 to 2026-12-29, and the release candidate on 2026-12-29
- [ ] T034 [US4] Add `PLAN-CNN` rows for every schedule, build-plan, risk, de-scope, and buffer change to `Changes.md`, citing the measured velocity figure so the change log and the plan agree

**Checkpoint**: The plan is arithmetically consistent, the risk register uses the same velocity figure, all 11 groups remain, and the Sprint 5 buffer is explicit.

---

## Phase 7: User Story 5 - Produce Clean Review PDFs (Priority: P2)

**Goal**: Compile all three deliverables to PDF with zero Markdown warnings and zero Mermaid parse errors, and verify the rendered output.

**Independent Test**: `bash scripts/build_docs.sh` and the explicit `Changes.md` build both exit 0, no Mermaid or missing-image failure appears, and every PDF shows version 1.3, attribution lines, tables, and diagrams.

- [ ] T035 [US5] Run `bash scripts/build_docs.sh` from the repository root to rebuild `docs/management/project_plan.pdf` and `docs/requirements/vision_document.pdf`
- [ ] T036 [US5] Build the root change log with `uv run --with reportlab python scripts/md2pdf.py Changes.md`, producing `Changes.pdf`
- [ ] T037 [US5] Fix any `Mermaid rendering failed` or `Markdown image not found` error by correcting the diagram or link inside the target Markdown files only; do not edit `scripts/md2pdf.py` and do not delete a required diagram
- [ ] T038 [US5] Confirm that `docs/management/project_plan.pdf`, `docs/requirements/vision_document.pdf`, and `Changes.pdf` are non-zero, newer than their Markdown sources, and contain no literal Mermaid code
- [ ] T039 [US5] Visually inspect all three PDFs for the version line, per-section attribution, unclipped tables, resolved cross-references, and rendered diagrams; record the inspection result in the Verification Summary of `Changes.md`

**Checkpoint**: All three PDFs build cleanly and render correctly.

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: End-to-end validation, consistency, and scope enforcement across all deliverables.

- [ ] T040 Run steps 1-10 of `specs/001-pa3-doc-revision/quickstart.md` and record the pass/fail evidence in the Verification Summary of `Changes.md`
- [ ] T041 Cross-check version, date, terminology, and functional-group counts across `docs/management/project_plan.md`, `docs/requirements/vision_document.md`, and `Changes.md`; align any mismatch
- [ ] T042 Run `git status --short` and confirm that only `docs/management/project_plan.md`, `docs/requirements/vision_document.md`, `Changes.md`, and their PDFs changed; revert any incidental change under `src/`, `ui-prototype/`, or `scripts/`
- [ ] T043 Conduct the final reviewer pass on `Changes.md` and both target documents, confirm that every `PLAN-CNN` and `VIS-CNN` row has a different named reviewer, and mark the review evidence in the Verification Summary
- [ ] T044 Confirm that the Feedback Closure Matrix in `Changes.md` contains no open items and that every `DEF-NN` deferral has an owner, a rationale, and an approved disposition

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies; T001-T003 can run in parallel.
- **Foundational (Phase 2)**: Depends on Setup; T004-T007 are sequential because they all write `Changes.md` or its inputs; this phase blocks all stories.
- **User Stories (Phases 3-7)**: Depend on Foundational completion.
  - US1 and US2 edit different target documents and may run in parallel, but their `Changes.md`-writing tasks (T012/T013 and T021/T022) must be serialized.
  - US3 depends on US1 and US2 because the log finalizes their rows.
  - US4 depends on US1 because it edits `docs/management/project_plan.md`; it may start after T009-T011.
  - US5 depends on US1, US2, US3, and US4 because it builds the final PDFs.
- **Polish (Phase 8)**: Depends on all stories; T040 and T041 are sequential because both may update `Changes.md` evidence.

### User Story Dependencies

- **US1 (P1)**: Independent of US2; edits only `docs/management/project_plan.md` and its change rows.
- **US2 (P1)**: Independent of US1; edits only `docs/requirements/vision_document.md` and its change rows.
- **US3 (P1)**: Depends on US1 and US2; owns final `Changes.md` quality.
- **US4 (P2)**: Depends on US1 because it edits the same plan file; independent of US2.
- **US5 (P2)**: Depends on all content stories.

### Within Each User Story

- Update document metadata before section content.
- Resolve TA notes before adding attribution or change rows.
- Add change rows after the section content is final so the baseline/revision pair is accurate.
- Build PDFs only after all Markdown edits are complete.

### Parallel Opportunities

- Setup: T001, T002, T003 in parallel.
- US1 and US2 document edits can be split between two team members (different files).
- Within US1, content edits are sequential on `docs/management/project_plan.md`; do not run T009-T011 concurrently.
- Within US2, content edits are sequential on `docs/requirements/vision_document.md`; do not run T015-T020 concurrently.
- `Changes.md` writes from any story must be serialized to avoid table conflicts.

---

## Parallel Example: User Story 1 and User Story 2

```text
Team member A: T008 -> T009 -> T010 -> T011 on docs/management/project_plan.md
Team member B: T014 -> T015 -> T016 -> T017 -> T018 -> T019 -> T020 on docs/requirements/vision_document.md

After both content edits finish:
Team member A: T012 -> T013 in Changes.md
Team member B: T021 -> T022 in Changes.md
```

`Changes.md` edits are serialized even though the underlying document edits are parallel.

---

## Implementation Strategy

### MVP First

1. Complete Phase 1: Setup.
2. Complete Phase 2: Foundational (`Changes.md` skeleton and feedback register).
3. Complete US1 and US2 (the two graded documents).
4. Complete US3 (the mandatory change log).
5. **STOP and VALIDATE**: Both documents are v1.3 and `Changes.md` closes every note. This is the gradeable Sections A and B increment.

### Incremental Delivery

1. Setup + Foundational → evidence baseline ready.
2. US1 → project plan v1.3, independently reviewable.
3. US2 → vision document v1.3, independently reviewable.
4. US3 → `Changes.md` finalized; Sections A and B are submittable.
5. US4 → schedule, milestones, and risks re-baselined from velocity.
6. US5 → clean PDFs.
7. Polish → end-to-end validation and scope enforcement.

### Notes

- This feature is documentation-only; any task that touches application code is out of scope.
- Do not edit `scripts/md2pdf.py`; pass `Changes.md` explicitly to the existing converter.
- A `mermaid.ink` to `kroki.io` fallback info line is acceptable; a Mermaid failure is not.
- De-scoping is limited to depth and timing; the 11 functional groups must remain traceable.
