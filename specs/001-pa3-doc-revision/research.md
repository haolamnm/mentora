# Phase 0 Research: PA3 Documentation Revision

**Feature**: `001-pa3-doc-revision`
**Date**: 2026-11-06

All Technical Context unknowns are resolved below. There are no remaining `NEEDS CLARIFICATION` markers.

## R1 — Change-log schema that maximizes TA grading efficiency

- **Decision**: Use a single root `Changes.md` with two top-level document sections. Each section opens with a compact metadata block, then a table with columns `ID | Section | PA2 Baseline | PA3 Revision | Rationale | Author | Reviewer`. Add a separate cross-document "Feedback Closure Matrix" with columns `TA Note ID | Document | Section | Disposition (Resolved / Deferred) | Change ID | Justification`.
- **Rationale**: A TA can grade one document at a time, see the baseline and revision side by side, and never needs to open the source document to understand the delta. The closure matrix proves that no TA note was ignored without duplicating prose. One row per changed section keeps the log short enough to scan in a few minutes.
- **Alternatives considered**:
  - Per-document `Changes.md` files — rejected because PA3 explicitly requires one file per submission.
  - Prose narrative instead of tables — rejected because it hides deltas and slows grading.
  - One row per individual edit — rejected because it inflates the log and obscures section-level intent.
  - Including full baseline text in every row — rejected as unreadable; use a short quoted or summarised baseline instead.

## R2 — Tracking TA feedback when no separate feedback artefact exists

- **Decision**: Create a transcribed feedback register inside `Changes.md` (the Feedback Closure Matrix). If the team holds the TA notes in a chat, email, or LMS comment, transcribe each observation into one row with a stable ID before revising. If a note is ambiguous, record the chosen interpretation and the reviewer who approved it.
- **Rationale**: The repository currently contains the PA2/PA3 assignment briefs but no machine-readable TA feedback file. Without a transcribed register, FR-001/FR-002 and SC-001 cannot be verified. Keeping the register in `Changes.md` also gives the TA an immediate audit trail.
- **Alternatives considered**:
  - A separate `docs/pa2/feedback.md` — rejected because PA3 asks for one change file and splitting evidence increases grade risk.
  - Reconstructing feedback from memory — rejected as unverifiable.

## R3 — Velocity source and units for re-planning

- **Decision**: Measure Sprint 2 velocity as completed Jira issues at Sprint Review divided by committed issues, plus the completed-task count and the Sprint 2 window duration. Use completed task count (not story points) as the primary capacity unit because the existing plan already expresses backlogs as task rows. State the measured value, the source (Jira board export and Sprint Review notes), and the resulting Sprint 3-5 allocation in the plan.
- **Rationale**: The existing project plan uses task rows with owners and due dates, not story points, so introducing story points now would break comparability. Jira is already declared the source of truth for task status. Task-count velocity is easy for a TA to audit.
- **Alternatives considered**:
  - Story-point velocity — rejected because the PA2 backlog was never estimated in points, so there is no baseline.
  - Calendar-time estimates — rejected because they hide throughput differences between members.
  - Git commit counts — rejected because documentation commits do not represent feature throughput.

## R4 — Updating the 5-sprint schedule, build plan, and risk register consistently

- **Decision**: Keep the existing five-sprint mapping (Sprint 1 = PA1 through Sprint 5 = PA5) and the current windows. Recompute only the remaining capacity for Sprints 3-5. Derive build milestones from the same sprint table so that dates, scope, and exit gates cannot drift. Add the measured velocity and the resulting reserve to the risk register as explicit inputs. Cross-check every date against `docs/management/team_contract.md`.
- **Rationale**: A single source of truth for dates prevents the current inconsistency where the plan states both a 10-group and an 11-group scope and lists overlapping build descriptions. The risk register must consume the same velocity figure used by the schedule or the plan is internally contradictory.
- **Alternatives considered**:
  - Rewriting the sprint windows — rejected because they are already agreed in the team contract and PA windows.
  - Leaving old estimates in place and adding a note — rejected because PA3 requires the schedule to be updated, not merely annotated.

## R5 — Protecting Sprint 5 while keeping all 11 functional groups

- **Decision**: Adopt a "preserve the group, reduce the depth" de-scope rule. When capacity is short, a secondary feature keeps its functional-group ID and its place in the vision document but is delivered at reduced depth, with the reduction recorded as `Depth: Reduced`, the deferred capability named, and the reason linked to a risk entry. Protect Sprint 5 by (a) starting workspace, AI, storage, and admin enablers in Sprint 4, (b) keeping the feature-freeze date of 2026-12-25, and (c) reserving 2026-12-26 to 2026-12-29 as a named integration and defect-fix buffer before the release candidate on 2026-12-29.
- **Rationale**: PA3 requires all 11 functional groups to remain represented; deleting a group would create a requirements traceability gap. Reducing depth is reversible and keeps the vision document honest. A named buffer converts an optimistic plan into a defensible one and gives the TA a concrete integration window to grade.
- **Alternatives considered**:
  - Removing a secondary group — rejected because it breaks the 11-group invariant and the downstream use-case coverage.
  - Extending the Sprint 5 end date — rejected because the PA5 deadline is fixed.
  - Parallelising all seven Sprint 5 groups with no buffer — rejected as the highest-risk plan and the most likely to fail the release candidate.

## R6 — Resolving the 10-group versus 11-group discrepancy

- **Decision**: State explicitly that Mentora has 11 functional groups: 10 product capability groups (WBS 1.5.1-1.5.10) plus 1 documentation, quality-assurance, and delivery group (WBS 1.5.11). Use "11 functional groups" in the plan summary and show the split in the work breakdown structure.
- **Rationale**: The plan currently mixes "10 functional groups" in several places with an 11-item WBS. The PA3 brief and the team brief refer to 11. Making the split explicit removes the contradiction without inventing a new product feature.
- **Alternatives considered**:
  - Standardising on 10 and dropping the documentation group — rejected because documentation and QA are real delivery work.
  - Redefining the documentation group as a non-group — rejected because it would require renumbering downstream references.

## R7 — Clean PDF and Mermaid build

- **Decision**: Use the existing `scripts/build_docs.sh` (or `scripts/build_docs.ps1` on Windows) and `scripts/md2pdf.py` without modification. Build the two target documents through the automatic `docs/` walk, and build `Changes.md` by passing it explicitly as an argument. Treat "zero warnings" as: process exits 0, no Mermaid render failure, and no missing image or unresolved link message. If mermaid.ink is unavailable, allow the built-in kroki.io fallback and record the fallback in the build note.
- **Rationale**: The converter already fails the build when a Mermaid diagram cannot be rendered, so a successful exit is a strong signal. Reusing the pipeline avoids toolchain drift and keeps the previously delivered PDF styling consistent. `Changes.md` lives at the root and is therefore outside the automatic `docs/` walk, which is why it must be passed explicitly.
- **Alternatives considered**:
  - Introducing Pandoc or a new Node-based toolchain — rejected as unnecessary churn that could change existing PDF appearance.
  - Removing Mermaid diagrams that fail — rejected because PA3 requires Mermaid diagrams and diagrams are content, not decoration.
  - Committing rendered PNGs instead of live Mermaid — rejected because the requirement is Mermaid source embedded in Markdown.

## R8 — Section attribution format

- **Decision**: Follow the existing convention exactly: a document-level metadata block with `Course`, `Author`, `Review`, `Edit`, `Version`, and `Date`, and a per-section italic line immediately after each section header in the form `*Author: <names> | Review: <names> | Edit: <names>*`. Use the same names and roles already recorded in `README.md` and the project plan, unless the team records a reassignment.
- **Rationale**: Consistency with PA1/PA2 documents preserves the established grading format and avoids a document-wide reformat that could introduce noise into the change log.
- **Alternatives considered**:
  - A table per section — rejected as visually heavy and inconsistent with existing documents.
  - Attribution only at the document level — rejected because PA3 requires it immediately after each section header.

## R9 — Versioning and change-record identifiers

- **Decision**: Set both documents to `Version: 1.3` with a revision date of 2026-11-06. Use change-record IDs of the form `PLAN-C01`, `PLAN-C02`, ... and `VIS-C01`, `VIS-C02`, ... and feedback IDs of the form `TA-PLAN-01`, `TA-VIS-01`, ... Use `DEF-<n>` for justified deferrals.
- **Rationale**: Stable, prefixed IDs make grep-based traceability checks trivial and let the TA cite a specific change in feedback. Sequential numbering survives insertion without renumbering existing rows.
- **Alternatives considered**:
  - Auto-incrementing database-style IDs — rejected because the log is a hand-edited Markdown file.
  - Section-number-based IDs — rejected because section numbers can change during restructuring.

## R10 — Scope guard against unintended code changes

- **Decision**: Restrict all edits to `docs/management/project_plan.md`, `docs/requirements/vision_document.md`, `Changes.md`, and their regenerated PDFs. Treat `src/`, `ui-prototype/`, `scripts/`, and all other documents as read-only. Verify with `git status --short` before submission that only the allowed paths changed.
- **Rationale**: The user explicitly requested that previous code not be fixed or modified, and PA3 Section E is the only place where implementation is expected. Coupling documentation changes to code changes would also invalidate the PA2 baseline used to grade the delta.
- **Alternatives considered**:
  - Opportunistic code cleanup — rejected because it violates the user constraint and contaminates the change log.
  - Editing `scripts/md2pdf.py` to support root-level `Changes.md` — rejected because passing the file as an argument already works.

## Resolved Unknowns Summary

| Technical Context field | Resolution |
|-------------------------|------------|
| Language/Version | Markdown + Mermaid; Python 3.12 build tooling via `uv` |
| Primary Dependencies | `reportlab`, mermaid.ink/kroki.io, `uv` |
| Storage | Git-tracked Markdown and PDF files |
| Testing | Traceability checks, metadata checks, clean PDF build, visual review |
| Target Platform | GitHub plus PDF readers on Windows/macOS/Linux |
| Project Type | Documentation and governance deliverable |
| Performance Goals | Full build under 3 minutes; all Mermaid renders succeed |
| Constraints | Docs-only, one `Changes.md`, v1.3, zero warnings, 11 groups, Sprint 5 buffer |
| Scale/Scope | 2 documents + 1 change log, 5 sprints, ~5 milestones, ~20-40 change rows |
