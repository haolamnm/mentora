# Specification Quality Checklist: Supabase schema reset and rebuild

**Purpose**: Validate specification completeness and quality before proceeding to planning
**Created**: 2026-11-16
**Feature**: [spec.md](../spec.md)

## Content Quality

- [x] No implementation details (languages, frameworks, APIs)
- [x] Focused on user value and business needs
- [x] Written for non-technical stakeholders
- [x] All mandatory sections completed

## Requirement Completeness

- [x] No [NEEDS CLARIFICATION] markers remain
- [x] Requirements are testable and unambiguous
- [x] Success criteria are measurable
- [x] Success criteria are technology-agnostic (no implementation details)
- [x] All acceptance scenarios are defined
- [x] Edge cases are identified
- [x] Scope is clearly bounded
- [x] Dependencies and assumptions identified

## Feature Readiness

- [x] All functional requirements have clear acceptance criteria
- [x] User scenarios cover primary flows
- [x] Feature meets measurable outcomes defined in Success Criteria
- [x] No implementation details leak into specification

## Notes

- Resolved during `/speckit.plan`: the live reset is gated as Phase B after written owner approval and a verified rehearsal; the owner classifies the current data as demo or real at that gate, and a real-data restore-back plan is agreed before deletion. No markers remain.
- Verified source data (2026-11-16): `user.csv` 1,811 rows, `tutor.csv` 420 rows, `course.csv` 518 rows; course states 270 assigned / 248 open (199 requested + 49 unassigned); 11 zero graduation years; 135 `Online` tokens; salary columns populated in source and excluded; no `materials/` directory.
- Rated tech-agnostic with one accepted exception: the feature is an operations runbook, so managed-platform schema names (`public`, `auth`, `storage`) and the source directory are part of the constraint set, not implementation leakage.
- Repository reality recorded during drafting, to reconcile in `plan.md`: `backend/migrations/003_data_foundation.sql` and `004_tutor_directory_classes.sql` already exist and use `mentor_profile_sources`, `mentor_profile_areas`, `origin`/`occupation`/`public_name`, `publication_state`/`review_state`, `class_private_details`; migrations `005`-`007` do not exist yet; `scripts/import_data_foundation.py` exists with dry-run default and `--approve-status-mapping`; `Data/` is untracked and `Data/raw/` is not listed in `.gitignore`.
