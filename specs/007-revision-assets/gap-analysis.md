# Revision Assets Gap Analysis

**Feature**: `specs/007-revision-assets/spec.md`
**Date**: 2026-11-16
**Baseline**: `main` learning core (`backend/mentora/features/learning/`, `backend/migrations/002_learning.sql`)

## Summary

The learning core already implements the revision-asset lifecycle: consent, saved-source pinning, provider Adapter, content validation, persistence, idempotency, failure preservation and a connected `/learn` view. This plan is a gap-closing and evidence increment, not a second implementation.

Status values: `covered` (existing code and executed evidence), `gap` (needs a test, wording or accessibility change), `deferred` (explicitly outside this increment).

## Functional Requirements

| Requirement | Current implementation | Evidence / gap | Status |
|---|---|---|---|
| FR-001 completed session only | `LearningService.generate` checks `completed_at` | `test_learning.py::test_revision_requires_both_participants_and_latest_source` | covered |
| FR-002 both consents | `generate` checks both `workspace_consents` and the consent epoch | same test plus `test_consent_revocation_during_provider_call` | covered |
| FR-003 selected saved version only | `RevisionInput.source_version`; `repo.latest`; provider receives `source["notes"]` | `test_revision_persists_source_and_retry_is_idempotent` | covered |
| FR-004 required components | `RevisionContent` validates summary 1–8, plan exactly 3 days, quiz 3–5 with four choices, flashcards 3–10 | `backend/tests/test_learning.py` validates provider output indirectly; add explicit contract test T008 | gap |
| FR-005 reject malformed/refused/unsafe output | `RevisionContent.model_validate`; `ProviderError`; `check_source` | provider-failure and adversarial-input tests | covered |
| FR-006 source version and content identity | `revision_assets.source_version` and `source_sha256` | `test_revision_persists_source_and_retry_is_idempotent` checks version and hash length; add exact-hash assertion in T009 | gap |
| FR-007 persistence after refresh/restart | asset row in PostgreSQL; `test_revision_persists...` restarts the client | existing test | covered |
| FR-008 idempotent successful request | prior successful request returns its asset | existing test | covered |
| FR-009 retry after failure with new request | failed request status; new UUID path | `test_provider_failure_keeps_notes_completion_and_allows_new_attempt`; add failed-ID reuse case T023 | gap |
| FR-010 stale source rejected | `current_version != body.source_version` → 409 | existing test | covered |
| FR-011 notes/completion preserved on failure | failure path updates only the request; notes/completion untouched | provider-failure and consent-revocation tests | covered |
| FR-012 outsider read/generate denied without leak | service participant lookup + RLS; 404 | `test_workspace_participants_versions_and_snapshots`, `test_learning_rls...` | covered |
| FR-013 cancelled session closes access | `authorized` checks booking status; cancel revokes workspace | `test_cancel_revokes_workspace_and_prevents_reopen` | covered |
| FR-014 AI suggestion, not proof of mastery | `/learn` `RevisionView` copy states suggestions are not a verified measure of mastery | browser assertion is missing | gap |
| FR-015 no homework/exam/finished-code output | provider system instruction, `check_source`, typed schema, refusal handling | `test_empty_or_hostile_notes_do_not_reach_provider`; adapter refusal test | covered |
| FR-016 no audio/video | feature reads saved notes only | code inspection; no media dependency | covered |
| FR-017 loading/failure/retry states | `/learn` pending, error, retry and generation copy | browser assertion is partial; add T016/T027 | gap |
| FR-018 private notes/assets | participant checks + RLS + no HTML injection | direct RLS tests and React text rendering | covered |
| FR-019 source label survives newer generations | every asset row keeps `source_version`; UI maps all revisions | no browser test for two generations yet | gap |
| FR-020 append-only history | `revision_assets` has one row per successful request; UI lists all | no explicit two-generation test yet | gap |

## Success Criteria

| Criterion | Current evidence | Status |
|---|---|---|
| SC-001 eligible request within 60 seconds | provider timeout is bounded; no benchmark on a normal run | deferred (environment/provider dependent) |
| SC-002 every set identifies source version and identity | source version + SHA-256 stored; exact-hash assertion T009 | gap |
| SC-003 failure preserves notes/completion | provider-failure, consent-revocation and retry tests | covered |
| SC-004 unauthorized access denied without existence leak | participant service checks + direct RLS tests | covered |
| SC-005 every accepted set has all components | model validator; explicit contract test T008 | gap |
| SC-006 repeated request returns saved set | idempotency test | covered |
| SC-007 learner finds assets after reload | browser learning path checks revision after reload; add source-label assertion T016 | gap |
| SC-008 no content without both consents | consent tests; provider call list is empty before consent | covered |
| SC-009 no mastery claim | UI copy exists; add browser assertion T016 | gap |

## Contract Check

`GET /openapi.json` exposes:

```text
/api/bookings/{booking_id}/workspace
/api/workspaces/{workspace_id}
/api/workspaces/{workspace_id}/ai-consent
/api/workspaces/{workspace_id}/complete
/api/workspaces/{workspace_id}/notes
/api/workspaces/{workspace_id}/revisions
```

This matches `docs/pa4-implementation/api-contracts.md`. No route rename or new route is required.

## Schema Check

`backend/migrations/002_learning.sql` already supplies:

- `workspaces` with one workspace per booking and `current_version`;
- `workspace_versions` with immutable `(workspace_id, version)` snapshots;
- `workspace_consents` with per-participant permission;
- `revision_requests` with one pending request per workspace and source foreign key;
- `revision_assets` with source version/hash, provider/model/prompt and typed JSON content;
- RLS policies for participants and inserts.

No new migration is planned for this feature.

## Gap-Closing Tasks

- T008: explicit contract test for every required content component and bound.
- T009: exact source hash assertion and persistence after restart.
- T010: second successful generation appends a second immutable set.
- T016/T017: browser assertions for all rendered components, source labels and multiple generations.
- T022/T023: stale/consent/retry and failed-request-ID reuse cases.
- T027: explicit failure/retry copy if the existing copy is insufficient.
- T028: API contract documentation refresh.
- T029: privacy/security review.
