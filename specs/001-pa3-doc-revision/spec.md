# Feature Specification: PA3 Project Plan and Vision Document Revision

**Feature Branch**: `001-pa3-doc-revision`

**Created**: 2026-11-06

**Status**: Draft

**Input**: User description: "Update Project Plan and Vision Document based on TA feedback from PA2-2026. Author the mandatory standalone Changes.md file detailing every document modification. Revise docs/management/project_plan.md and docs/requirements/vision_document.md to resolve all TA evaluation notes. Create Changes.md at repository root detailing all section deltas, justification, and author/reviewer tags. Update 5-Sprint schedule, multi-sprint build plan milestones, and risk register with actual velocity. Definition of Done: project_plan.md v1.3, vision_document.md v1.3, and Changes.md fully compiled to clean PDFs with zero Markdown/Mermaid warnings."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Revise the Project Plan Against PA2 TA Feedback (Priority: P1)

The team product owner takes every TA evaluation note recorded for the PA2-2026 project plan, updates the affected sections in `docs/management/project_plan.md`, and publishes the document as version 1.3. The revision must visibly close each note rather than silently rewriting sections.

**Why this priority**: Section A of PA3 is worth 5 points and cannot be awarded without a traceable revised plan. The plan is also the schedule baseline used by every later sprint.

**Independent Test**: A reviewer opens project_plan.md v1.3, compares it with the PA2 baseline and the TA feedback list, and can point to a specific revised passage for every TA note.

**Acceptance Scenarios**:

1. **Given** a PA2 TA note about an incomplete section, **When** the revision is complete, **Then** the matching section contains the missing detail and the document version reads 1.3.
2. **Given** a PA2 TA note the team chooses to defer, **When** the revision is complete, **Then** the deferral is recorded with a rationale and an owner instead of being ignored.
3. **Given** the revised plan, **When** a reader checks the 5-sprint schedule, build milestones, and risk register, **Then** all three reflect the same dates, scope, and velocity evidence.

---

### User Story 2 - Revise the Vision Document Against PA2 TA Feedback (Priority: P1)

The team updates `docs/requirements/vision_document.md` so that the product functional requirements, non-functional requirements, alternatives and competitors, and user environments meet the PA3 detail expectations, then publishes version 1.3.

**Why this priority**: Section B of PA3 is worth 5 points, and the vision document is the requirement source for the use-case model and use-case specification that follow in the same assignment.

**Independent Test**: A reviewer can map every PA2 vision note to a revised passage and can confirm that every functional requirement is uniquely identified and testable.

**Acceptance Scenarios**:

1. **Given** the PA2 vision document, **When** version 1.3 is reviewed, **Then** duplicated or contradictory sections are removed or reconciled.
2. **Given** the functional requirements list, **When** a requirement is read, **Then** it has a stable identifier and a verifiable expected behaviour.
3. **Given** the non-functional requirements, **When** they are reviewed, **Then** each one states a measurable target or an explicit verification method.

---

### User Story 3 - Provide a Complete, Gradeable Changes Log (Priority: P1)

The team authors a single `Changes.md` file at the repository root that lists, for every revised section in both documents, the PA2 baseline, the PA3 revision, the pedagogical or corrective rationale, and the author and reviewer.

**Why this priority**: PA3 explicitly awards zero points for Sections A and B when `Changes.md` is missing or incomplete. This is the highest-risk deliverable of the feature.

**Independent Test**: A TA can open `Changes.md` alone and reconstruct what changed between PA2 and PA3 without opening the underlying documents.

**Acceptance Scenarios**:

1. **Given** the completed revisions, **When** `Changes.md` is read, **Then** it contains one clearly labelled section per revised document and no revised section is missing.
2. **Given** a change row, **When** it is inspected, **Then** it contains the section identifier, baseline text or summary, revision summary, rationale, author, and reviewer.
3. **Given** a TA note from PA2, **When** the change log is searched, **Then** the note can be traced to at least one change entry or to a justified deferral.

---

### User Story 4 - Replan Schedule, Milestones, and Risks with Actual Velocity (Priority: P2)

The team replaces estimated Sprint 2 outcomes with observed velocity and re-baselines the remaining 5-sprint schedule, the multi-sprint build plan milestones, and the risk register without cutting any of the 11 functional groups.

**Why this priority**: PA3 requires the schedule and risk sections to be updated with new information. An unrealistic plan undermines the credibility of Sections A and B even when the prose is improved.

**Independent Test**: A reviewer compares recorded Sprint 2 velocity with the revised Sprint 3-5 allocations and confirms that the plan is arithmetically consistent and that Sprint 5 retains an explicit integration buffer.

**Acceptance Scenarios**:

1. **Given** recorded Sprint 2 velocity, **When** Sprint 3-5 capacity is recalculated, **Then** the revised plan states the velocity figure, its source, and the resulting allocation.
2. **Given** a de-scoped or deferred secondary feature, **When** the functional group list is reviewed, **Then** all 11 functional groups remain represented, with reduced depth explicitly labelled rather than removed.
3. **Given** the Sprint 5 plan, **When** the buffer is reviewed, **Then** a named integration and defect-fix buffer remains before the release candidate milestone.

---

### User Story 5 - Produce Clean Review PDFs (Priority: P2)

The team compiles both revised documents and `Changes.md` to PDF and confirms that the Markdown renders without warnings and that every Mermaid diagram is valid.

**Why this priority**: The PA3 definition of done requires clean PDFs. Broken diagrams or conversion warnings make the submission look unfinished and can hide content from graders.

**Independent Test**: The PDF build completes with no Markdown or Mermaid warnings, and every diagram referenced in the documents appears in the PDF.

**Acceptance Scenarios**:

1. **Given** the Markdown sources, **When** the PDF build runs, **Then** it reports zero Markdown warnings and zero Mermaid parse errors.
2. **Given** the compiled PDFs, **When** they are opened, **Then** the version line, section attribution, tables, and diagrams are all visible and correctly ordered.

---

### Edge Cases

- A PA2 TA note is ambiguous or conflicts with another note: record the interpretation chosen and the reviewer who approved it rather than dropping the note.
- A TA note requires a change to a section that also changed for another reason: record both rationales in one change row to avoid double counting.
- The recorded Sprint 2 velocity is lower than planned: reduce optional depth and preserve integration buffers instead of removing a functional group.
- The same section is revised in both the plan and the vision document: keep separate change-log sections so the TA can grade each document independently.
- A Mermaid diagram fails to render: fix the diagram source in the documentation rather than deleting the diagram.
- A PDF tool is unavailable in the local environment: record the fallback build method and confirm the same clean-output criterion.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST revise `docs/management/project_plan.md` to version 1.3 with an explicit resolution for every PA2-2026 TA evaluation note.
- **FR-002**: The system MUST revise `docs/requirements/vision_document.md` to version 1.3 with an explicit resolution for every PA2-2026 TA evaluation note.
- **FR-003**: The revision MUST preserve the existing document structure and section numbering unless a TA note explicitly requires restructuring.
- **FR-004**: Every document section MUST carry an attribution line immediately after its header stating who authored, reviewed, and edited it.
- **FR-005**: The team MUST create exactly one `Changes.md` file at the repository root covering both revised documents.
- **FR-006**: `Changes.md` MUST contain a separate, clearly labelled section for `project_plan.md` and for `vision_document.md`.
- **FR-007**: Each change entry MUST include the section identifier, the PA2 baseline, the PA3 revision, the rationale, the author, and the reviewer.
- **FR-008**: `Changes.md` MUST map every PA2 TA feedback item to a change entry or to an explicitly justified deferral.
- **FR-009**: The revised project plan MUST update the 5-sprint schedule using recorded Sprint 2 velocity, including the velocity value, its source, and its effect on Sprint 3-5 capacity.
- **FR-010**: The revised project plan MUST update the multi-sprint build plan so that build milestones, dates, scope, and exit criteria remain consistent with the 5-sprint schedule.
- **FR-011**: The revised project plan MUST update the risk register with current probability, impact, mitigation, trigger, and owner information, including risks introduced by the re-plan.
- **FR-012**: The revision MUST keep all 11 functional groups traceable; if a secondary feature is de-scoped, the reduction MUST be limited to depth or timing and MUST be labelled as such.
- **FR-013**: The revised Sprint 5 plan MUST reserve a named integration and defect-fix buffer before the release candidate milestone.
- **FR-014**: The revised vision document MUST provide uniquely identified, testable functional requirements covering all planned functional groups.
- **FR-015**: The revised vision document MUST provide measurable non-functional requirements for usability, reliability, performance, security and AI safety, cost, and platform compatibility.
- **FR-016**: The revised vision document MUST maintain detailed coverage of alternatives and competitors, user environments, stakeholders, and assumptions.
- **FR-017**: The team MUST remove or reconcile duplicated and contradictory content identified during the PA2 review.
- **FR-018**: Both revised documents and `Changes.md` MUST compile to PDF with zero Markdown warnings and zero Mermaid parse errors.
- **FR-019**: The revision MUST NOT modify application source code, existing prototypes, or other non-documentation artefacts.
- **FR-020**: The final document set MUST use consistent version labels, dates, terminology, and functional-group counts across both documents and `Changes.md`.

### Key Entities *(include if data involved)*

- **Feedback Item**: A single TA evaluation note from PA2-2026, with an identifier, the quoted observation, the affected document and section, severity, and resolution status.
- **Change Record**: One traceable row in `Changes.md`, linking a section, its PA2 baseline, its PA3 revision, its rationale, and its author and reviewer.
- **Document Revision**: A versioned document (project plan or vision document) with a version number, date, attribution metadata, and a set of changed sections.
- **Sprint**: One of the five PA-aligned delivery windows, with goal, duration, committed scope, actual velocity, and exit criteria.
- **Build Milestone**: A testable increment with a target date, scope, deployment target, and exit gate criterion.
- **Risk Entry**: A tracked risk with identifier, category, probability, impact, response, mitigation, trigger, contingency, owner, and review cadence.
- **Functional Group**: One of the 11 planned capability areas that must remain traceable through the plan, the vision document, and subsequent PA3 artefacts.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of PA2-2026 TA feedback items are linked to a resolution or an approved deferral in `Changes.md`.
- **SC-002**: 100% of revised sections in both documents appear as change entries in `Changes.md`.
- **SC-003**: A reviewer can locate any change from its document section to its change-log entry in under 30 seconds.
- **SC-004**: Both documents display version 1.3 and a consistent revision date on every version reference.
- **SC-005**: The PDF build completes with zero Markdown warnings and zero Mermaid parse errors for all three deliverables.
- **SC-006**: 100% of Mermaid diagrams in the revised documents render in the compiled PDFs.
- **SC-007**: All 11 functional groups remain traceable in the revised plan and vision document, with no group silently removed.
- **SC-008**: The Sprint 5 plan reserves at least one named integration and defect-fix buffer before the release candidate milestone.
- **SC-009**: The revised schedule states the measured Sprint 2 velocity and derives Sprint 3-5 capacity from it, with no unexplained deviation greater than one working day per sprint.
- **SC-010**: No application source file, prototype asset, or previously authored non-target document is modified by this feature.

## Assumptions

- The PA2-2026 TA feedback is available to the team as a separate written artefact; if it is not yet transcribed, the team will transcribe it before revising so that FR-001 and FR-002 can be verified.
- The scope of this feature covers PA3 Sections A and B plus the mandatory `Changes.md`; Sections C, D, E, and F are separate PA3 workstreams and are out of scope here.
- "11 functional groups" means the 10 product capability groups plus the documentation and quality-assurance group already listed in the plan's work breakdown structure; the revision will make this counting explicit.
- The existing Markdown-to-PDF toolchain used for PA2 remains available and is the reference compiler; a different tool is acceptable only if it meets the same zero-warning criterion.
- Author, reviewer, and editor assignments follow the existing team allocation unless the team records a change.
- Sprint 2 velocity is derived from the team's Jira board and completed task log rather than from subjective estimates.
- No new functional requirements are introduced beyond those already approved in PA2 and the PA3 assignment brief.
- The repository's current documentation layout, links, and image paths are preserved so that existing cross-references continue to resolve.
