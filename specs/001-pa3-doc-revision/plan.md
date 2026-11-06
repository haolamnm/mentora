# Implementation Plan: PA3 Project Plan and Vision Document Revision

**Branch**: `001-pa3-doc-revision` | **Date**: 2026-11-06 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/001-pa3-doc-revision/spec.md`

## Summary

Produce the PA3 second-submission documentation set for Mentora: `docs/management/project_plan.md` v1.3, `docs/requirements/vision_document.md` v1.3, and a single root-level `Changes.md`. The revision resolves every PA2-2026 TA note, re-baselines the 5-sprint schedule and multi-sprint build milestones from measured Sprint 2 velocity, updates the risk register, preserves all 11 functional groups, and guarantees a named Sprint 5 integration buffer. All three deliverables must compile to clean PDFs through the existing `scripts/md2pdf.py` pipeline with zero Markdown warnings and zero Mermaid failures. This is a documentation-only feature: no application source, prototype, or previously delivered document outside the two targets is modified.

## Technical Context

**Language/Version**: Markdown (CommonMark) with Mermaid diagrams; build tooling in Python 3.12 (run through `uv`); optional PowerShell 7 wrapper for Windows contributors

**Primary Dependencies**: `reportlab` (PDF composition), `mermaid.ink` primary / `kroki.io` fallback Mermaid renderer, `uv` runtime manager, existing `scripts/md2pdf.py` and `scripts/build_docs.sh`

**Storage**: Git-tracked Markdown and PDF files; no database or application storage involved

**Testing**: Documentation validation suite — requirement-to-change traceability check, feedback-closure matrix check, version/metadata consistency check, functional-group count check, `scripts/build_docs.sh` clean-build check, Mermaid render success check, and manual visual review of the compiled PDFs

**Target Platform**: GitHub repository (source of truth) plus PDF readers on Windows, macOS, and Linux; documents are also read directly as Markdown on GitHub

**Project Type**: Documentation and project-governance deliverable (no runtime feature, no API, no UI)

**Performance Goals**: Full three-document PDF build completes in under 3 minutes on a student laptop; every Mermaid diagram renders on the first or first-fallback attempt; a reviewer can resolve any section to its change record in under 30 seconds

**Constraints**: No source-code changes; exactly one `Changes.md` at the repository root; both target documents labelled version 1.3; zero Markdown warnings and zero Mermaid parse errors; all content in English; attribution line immediately after every section header; UTF-8 with existing image and cross-reference paths preserved

**Scale/Scope**: Two target documents (approximately 63 KB plan, 66 KB vision), one change log, 11 functional groups, 5 sprints, approximately 5 build milestones, approximately 20-40 change records, and one TA feedback closure matrix

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

The active project constitution is `src/constitution.md` (version 1.0, effective 2026-10-21). The file at `.specify/memory/constitution.md` is still the unfilled Spec Kit template, so it cannot supply gates; this plan uses the project constitution and records that substitution as a documentation debt to resolve separately.

| Gate | Principle | Status | Evidence / Condition |
|------|-----------|--------|----------------------|
| G1 | Principle 1 — Human peer mentor is the sole instructional authority | PASS | The revision preserves all mentor-authority statements; no AI-replacement language is added |
| G2 | Principle 2 — Meowtor is a learning booster only, never a homework solver | PASS | Vision and plan revisions must retain and, where TA feedback requires, strengthen the non-solving constraints |
| G3 | Principle 3 — Distraction-free two-person workspace with no recording | PASS | Workspace scope, privacy, and latency statements remain unchanged except for clarification |
| G4 | Principle 4 — Universal academic inclusivity | PASS | User-environment and target-audience sections are expanded, not narrowed |
| G5 | Principle 5 — Security, RLS privacy, and zero-cost architecture | PASS | Non-functional requirements keep RLS, privacy, and zero-cost constraints measurable |
| G6 | Technology stack boundaries | PASS | The plan documents the existing stack; it does not introduce or migrate technology |
| G7 | Governance — amendments require unanimous approval and a formal PR | PASS | This feature revises plans and requirements, not the constitution; no constitutional amendment is proposed |
| G8 | PA3 section attribution requirement | PASS | Every section carries author, reviewer, and editor metadata in the established format |

**Gate result**: PASS. No violations require justification. `Complexity Tracking` remains empty.

## Project Structure

### Documentation (this feature)

```text
specs/001-pa3-doc-revision/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/
│   ├── changes-md-contract.md
│   ├── document-metadata-contract.md
│   └── pdf-build-contract.md
├── checklists/
│   └── requirements.md
└── tasks.md             # Created later by /speckit.tasks
```

### Source Code (repository root)

```text
docs/
├── management/
│   ├── project_plan.md          # TARGET — revise to v1.3
│   └── project_plan.pdf         # OUTPUT — rebuild
├── requirements/
│   ├── vision_document.md       # TARGET — revise to v1.3
│   └── vision_document.pdf      # OUTPUT — rebuild
├── pa2/
│   └── pa2-2026.md              # READ-ONLY context (assignment brief)
├── pa3/
│   └── pa3-2026.md              # READ-ONLY requirements source
└── assets/                      # Existing images referenced by documents

Changes.md                       # NEW — mandatory root-level change log
Changes.pdf                      # OUTPUT — rebuild for submission

scripts/
├── build_docs.sh                # Existing build entry point
├── build_docs.ps1               # Existing Windows wrapper
└── md2pdf.py                    # Existing converter (no modification)

src/                             # UNTOUCHED — no source changes permitted
```

**Structure Decision**: Keep the existing documentation layout and add only `Changes.md` at the repository root, as PA3 mandates. Reuse the existing PDF pipeline without modifying it; `Changes.md` is passed explicitly because `md2pdf.py` only auto-discovers files under `docs/`. No new application structure is introduced.

## Phase 0 — Research Output

`research.md` records the decisions for: change-log schema, feedback-closure tracking, velocity source and units, functional-group de-scope policy, Sprint 5 buffer rule, PDF and Mermaid toolchain, attribution format, and versioning. All Technical Context fields are resolved; no `NEEDS CLARIFICATION` markers remain.

## Phase 1 — Design Output

- `data-model.md` defines Feedback Item, Change Record, Document Revision, Sprint, Build Milestone, Risk Entry, and Functional Group, including validation invariants.
- `contracts/changes-md-contract.md` fixes the gradeable structure and columns of `Changes.md`.
- `contracts/document-metadata-contract.md` fixes the document header and per-section attribution format.
- `contracts/pdf-build-contract.md` defines the clean-build command and the zero-warning acceptance test.
- `quickstart.md` provides the end-to-end validation procedure a reviewer or TA can run.

## Post-Design Constitution Re-Check

| Gate | Status | Post-design note |
|------|--------|------------------|
| G1-G5 product invariants | PASS | Design artefacts only describe documentation changes; no invariant is weakened |
| G6 technology boundaries | PASS | Build contract reuses the existing toolchain and changes no stack component |
| G7 governance | PASS | No constitutional amendment path is triggered |
| G8 attribution | PASS | Metadata contract enforces the attribution line at every section |

**Result**: PASS, no complexity exceptions.

## Complexity Tracking

No constitution violations; no exceptions required.
