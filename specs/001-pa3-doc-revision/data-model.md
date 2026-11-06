# Phase 1 Data Model: PA3 Documentation Revision

**Feature**: `001-pa3-doc-revision`
**Date**: 2026-11-06

This is a documentation feature, so the "data model" describes the structured artefacts and their invariants rather than database tables. Every entity below is realised as Markdown tables or metadata blocks in the deliverables.

## Entity: FeedbackItem

A single PA2-2026 TA evaluation note that must be resolved or explicitly deferred.

| Field | Type | Required | Validation |
|-------|------|----------|------------|
| `id` | string | yes | Pattern `TA-PLAN-NN` or `TA-VIS-NN`; unique across the register |
| `document` | enum | yes | `project_plan` or `vision_document` |
| `section` | string | yes | Must match an existing section identifier in the target document |
| `observation` | text | yes | Verbatim or faithful transcription of the TA note |
| `severity` | enum | yes | `blocking`, `major`, `minor` |
| `disposition` | enum | yes | `resolved` or `deferred` |
| `changeRefs` | list of ChangeRecord.id | yes | At least one change ID when `resolved`; a `DEF-n` ID when `deferred` |
| `justification` | text | conditional | Required when `disposition = deferred`; may be empty when resolved |
| `reviewer` | string | yes | A group member other than the author |

**Invariants**
- Every FeedbackItem appears exactly once in the Feedback Closure Matrix.
- A `deferred` item has a non-empty justification and a named owner.
- No FeedbackItem may remain in `open` state at submission time.

## Entity: ChangeRecord

One traceable row in `Changes.md` describing a section-level delta.

| Field | Type | Required | Validation |
|-------|------|----------|------------|
| `id` | string | yes | Pattern `PLAN-CNN` or `VIS-CNN`; unique within the file |
| `document` | enum | yes | `project_plan` or `vision_document` |
| `section` | string | yes | Stable section heading or number |
| `baseline` | text | yes | Short summary or quote of the PA2 v1.2 content; must not be empty |
| `revision` | text | yes | Description of the PA3 v1.3 content; must differ from baseline |
| `rationale` | text | yes | Why the change was made; links to a FeedbackItem ID where applicable |
| `author` | string | yes | A group member |
| `reviewer` | string | yes | A different group member |
| `feedbackRefs` | list of FeedbackItem.id | no | Empty only for changes made without a TA note |
| `status` | enum | yes | `applied` (final state after implementation) |

**Invariants**
- `baseline != revision` for every record; a no-op row is invalid.
- Every changed section in either target document has at least one ChangeRecord.
- `author != reviewer` for every record.
- A ChangeRecord belongs to exactly one document section.

## Entity: DocumentRevision

A versioned target document.

| Field | Type | Required | Validation |
|-------|------|----------|------------|
| `path` | string | yes | `docs/management/project_plan.md` or `docs/requirements/vision_document.md` |
| `version` | string | yes | Must equal `1.3` |
| `date` | ISO date | yes | `2026-11-06` for this revision |
| `author` | string | yes | Document-level author list |
| `reviewer` | string | yes | Document-level reviewer list |
| `editor` | string | yes | Document-level editor list |
| `pdfPath` | string | yes | Sibling `.pdf` file that must exist after build |
| `changeIds` | list of ChangeRecord.id | yes | Non-empty; all IDs resolve to ChangeRecords |

**Invariants**
- Version is identical in the document header, `Changes.md`, and the PDF.
- The PDF file is newer than or equal to the Markdown file's modification time after the final build.

## Entity: Sprint

One PA-aligned delivery window.

| Field | Type | Required | Validation |
|-------|------|----------|------------|
| `id` | string | yes | `Sprint 1` ... `Sprint 5` |
| `pa` | string | yes | `PA1` ... `PA5` |
| `window` | date range | yes | Must match the team contract |
| `goal` | text | yes | One sentence |
| `committedTasks` | integer | yes | >= 0 |
| `completedTasks` | integer | yes | <= committedTasks for closed sprints |
| `velocity` | number | conditional | Required for closed sprints; measured from Jira |
| `bufferDays` | integer | conditional | Required for Sprint 5; >= 1 |
| `exitCriteria` | list | yes | Non-empty |

**Invariants**
- Windows are contiguous and non-overlapping.
- Sprint 5 declares a named integration and defect-fix buffer before the release candidate.
- The velocity figure used in the schedule equals the figure cited in the risk register.

## Entity: BuildMilestone

A testable integration checkpoint derived from a sprint.

| Field | Type | Required | Validation |
|-------|------|----------|------------|
| `id` | string | yes | `Build 0.1` ... `Build 1.0`; unique |
| `sprint` | Sprint.id | yes | Must resolve to an existing sprint |
| `targetDate` | ISO date | yes | Within the sprint window or on its end date |
| `focus` | text | yes | Milestone theme |
| `artifacts` | list | yes | Named deliverables |
| `deploymentTarget` | string | yes | Environment name |
| `exitGate` | text | yes | Verifiable acceptance condition |

**Invariants**
- Every sprint has at least one build milestone.
- Milestone target dates are consistent with the sprint table and the risk register.

## Entity: RiskEntry

A tracked project risk.

| Field | Type | Required | Validation |
|-------|------|----------|------------|
| `id` | string | yes | Pattern `R<number>`; unique |
| `category` | enum | yes | `Process`, `Technology`, `People`, `Tooling`, `External` |
| `probability` | enum | yes | `Low`, `Medium`, `High` |
| `impact` | enum | yes | `Low`, `Medium`, `High` |
| `response` | enum | yes | `Avoid`, `Reduce`, `Transfer`, `Accept` |
| `mitigation` | text | yes | Concrete action |
| `trigger` | text | yes | Observable condition |
| `contingency` | text | yes | Fallback action |
| `owner` | string | yes | One named group member |
| `reviewCadence` | string | yes | When the risk is re-scored |

**Invariants**
- Every risk introduced by the re-plan (velocity shortfall, integration compression, Mermaid/PDF tooling, TA feedback ambiguity) has a row.
- No mitigation is the same generic sentence as another risk; each is specific to its trigger.

## Entity: FunctionalGroup

One of the 11 planned capability areas.

| Field | Type | Required | Validation |
|-------|------|----------|------------|
| `id` | string | yes | WBS reference `1.5.1` ... `1.5.11` |
| `name` | string | yes | Stable name from the WBS |
| `type` | enum | yes | `product` (1-10) or `delivery` (11) |
| `status` | enum | yes | `planned`, `in-progress`, `complete`, `reduced` |
| `depth` | enum | yes | `full` or `reduced` |
| `sprintAllocation` | Spring.id list | yes | At least one sprint |
| `deferredCapabilities` | list | conditional | Required when `depth = reduced` |

**Invariants**
- Exactly 11 FunctionalGroup entries exist: 10 `product` and 1 `delivery`.
- No entry may be deleted; de-scoping only changes `depth` and records deferred capabilities.
- Every group is referenced in both the plan WBS and the vision document feature list.

## Relationships

```text
DocumentRevision 1 ── * ChangeRecord
FeedbackItem     1 ── * ChangeRecord   (many-to-many, via feedbackRefs)
Sprint           1 ── * BuildMilestone
Sprint           * ── * FunctionalGroup (via sprintAllocation)
RiskEntry        * ── 1 FunctionalGroup (optional association by WBS id)
```

## State Transitions

- **FeedbackItem**: `open` → `resolved` (change linked) or `open` → `deferred` (justification and owner linked). No other terminal states.
- **FunctionalGroup**: `planned` → `in-progress` → `complete`, or `planned`/`in-progress` → `reduced` (with deferred capabilities). `reduced` is not the same as deleted.
- **ChangeRecord**: authored → reviewed → `applied`. A record is not `applied` until its reviewer signs off.
- **DocumentRevision**: draft → reviewed → `v1.3` published → PDF built and verified.
