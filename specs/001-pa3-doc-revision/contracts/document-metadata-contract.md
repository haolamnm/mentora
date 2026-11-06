# Contract: Document Metadata and Section Attribution

**Feature**: `001-pa3-doc-revision`
**Consumers**: PA3 grader, document reviewers, PDF converter

## Document header block

Both target documents must begin with the established metadata block, updated for this revision:

```markdown
# Software Development Plan (Project Plan)
## Mentora - Peer Tutoring & Collaborative Study Platform

**Course:** CSC13002 - Introduction to Software Engineering (24C04)
**Author:** <names>
**Review:** <names>
**Edit:** <names>
**Version:** 1.3
**Date:** 2026-11-06
```

The vision document follows the same field order. Field labels are bold and colon-terminated. The version value must be exactly `1.3`.

## Section attribution line

Immediately after each numbered section header, include one italic line:

```markdown
## **1.6 Schedule and Build Plan**
*Author: Duc Van, Dat Nguyen | Review: Hao Lam | Edit: Tri Le*
```

Rules:
- Place the line directly after the header, before body text.
- Use the exact labels `Author:`, `Review:`, and `Edit:` in that order.
- Use full names or the same short names already used by the team; be consistent across both documents.
- The reviewer must be a different person from the primary author.
- Attribution is required for subsections that are graded as standalone units (for example `1.6.1`, `1.6.2`, `2.5`, `3.5`). If a section inherits its parent's attribution, state "inherits Section N attribution" rather than omitting the line.

## Version consistency

| Location | Required value |
|----------|----------------|
| Plan header `Version` | `1.3` |
| Vision header `Version` | `1.3` |
| `Changes.md` `Version` | `1.3` |
| Plan revision date | `2026-11-06` |
| Vision revision date | `2026-11-06` |
| `Changes.md` date | `2026-11-06` |

## Cross-reference rules

- Existing relative links (for example `../assets/...`) must keep working after the revision.
- New links must be relative and must resolve inside the repository.
- Do not rename existing files or move existing images.

## Acceptance test

A script or reviewer can parse each target document, confirm the header fields, and confirm that every qualifying section has an attribution line with three distinct roles. Any missing line fails the contract.
