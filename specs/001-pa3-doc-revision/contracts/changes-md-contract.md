# Contract: `Changes.md`

**Feature**: `001-pa3-doc-revision`
**Consumers**: PA3 teaching assistants, team reviewers, future maintainers

## Location and cardinality

- Exactly one file: `Changes.md` at the repository root.
- It must not be placed under `docs/` and must not be duplicated per document.

## Required document skeleton

```markdown
# PA3-2026 Changes Log

**Course:** ...
**Author:** ...
**Review:** ...
**Edit:** ...
**Version:** 1.3
**Date:** 2026-11-06

## How to Read This Log

Short paragraph explaining the ID scheme and the difference between a resolved and deferred item.

## 1. project_plan.md

*Author: ... | Review: ... | Edit: ...*

**Baseline:** PA2-2026, v1.2
**Revised:** PA3-2026, v1.3
**File:** `docs/management/project_plan.md`

| ID | Section | PA2 Baseline | PA3 Revision | Rationale | Author | Reviewer |
|----|---------|--------------|--------------|-----------|--------|----------|
| PLAN-C01 | 1.6 Schedule and Build Plan | ... | ... | ... | ... | ... |

## 2. vision_document.md

*Author: ... | Review: ... | Edit: ...*

**Baseline:** PA2-2026, v1.2
**Revised:** PA3-2026, v1.3
**File:** `docs/requirements/vision_document.md`

| ID | Section | PA2 Baseline | PA3 Revision | Rationale | Author | Reviewer |
|----|---------|--------------|--------------|-----------|--------|----------|
| VIS-C01 | 5. Product Features and User Workflows | ... | ... | ... | ... | ... |

## 3. Feedback Closure Matrix

| TA Note ID | Document | Section | Disposition | Change ID | Justification |
|------------|----------|---------|-------------|-----------|---------------|
| TA-PLAN-01 | project_plan | 1.6 | Resolved | PLAN-C01 | ... |

## 4. Verification Summary

- [ ] Both target documents are v1.3.
- [ ] Every revised section has a change row.
- [ ] Every TA note is resolved or deferred with justification.
- [ ] 11 functional groups are traceable.
- [ ] All three PDFs build with zero warnings.
```

## Table rules

- Every column in the skeleton is mandatory and must appear in the stated order.
- IDs are unique, permanent, and never reused.
- `PA2 Baseline` must not be blank and must not equal `PA3 Revision`.
- `Rationale` must state the grading or pedagogical reason, not merely "updated for PA3".
- `Author` and `Reviewer` must be different named group members.
- Rows are grouped by document and ordered by section number.
- Tables must render in GitHub-flavored Markdown; no merged cells or HTML-only tables.

## ID rules

| Prefix | Meaning | Example |
|--------|---------|---------|
| `PLAN-CNN` | Project-plan change record | `PLAN-C01` |
| `VIS-CNN` | Vision-document change record | `VIS-C01` |
| `TA-PLAN-NN` | TA note about the plan | `TA-PLAN-01` |
| `TA-VIS-NN` | TA note about the vision document | `TA-VIS-01` |
| `DEF-NN` | Justified deferral | `DEF-01` |

## Acceptance test

A reviewer can open `Changes.md` alone and answer, for any TA note, which document section changed, what it said before, what it says now, why, and who approved it. If any answer is missing, the contract is violated and Sections A and B are at risk of scoring zero.
