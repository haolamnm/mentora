# Research: Revision Assets

**Feature**: `specs/007-revision-assets/spec.md`
**Date**: 2026-11-16
**Status**: Complete — no unresolved clarifications

## Decision 1: Extend the existing learning revision pipeline

**Decision**: Treat Revision Assets as an increment of the existing `learning` feature and the existing `/api/workspaces/{id}/revisions` contract. Reuse `workspace_versions`, `workspace_consents`, `revision_requests` and `revision_assets`; do not create a second revision subsystem.

**Rationale**: The repository already implements generation, consent, source pinning, idempotency, failure preservation, provider isolation and a `/learn` view for saved revisions. Duplicating those behaviours in a new package would create two sources of truth and risk breaking the PA3/learning slice.

**Alternatives considered**:
- New `features/revision` package and new tables — rejected: duplicate lifecycle, extra migrations, split authorization.
- Client-side generation against a provider — rejected: exposes credentials, bypasses consent and server validation.
- New post-session screen only — rejected: the connected `/learn` workspace already owns the saved-session context.

## Decision 2: Server-owned consent and source pinning

**Decision**: Both participants must explicitly consent in the workspace; generation uses only the selected saved note version. The asset records the source version, SHA-256 of the selected notes, provider, model and prompt version.

**Rationale**: Consent and source identity are privacy and traceability requirements. A UI checkbox alone is not authoritative, and a mutable “latest notes” reference would mislabel old assets.

**Alternatives considered**:
- Infer consent from the learner's request — rejected: the mentor must also opt in.
- Send the latest version regardless of the requested version — rejected: assets would not match the user's selected source.
- Store only a timestamp without a source identity — rejected: stale or changed notes could be misattributed.

## Decision 3: Fail closed and preserve user work

**Decision**: A generation request is a UUID-backed job with statuses `pending`, `succeeded` or `failed`. Failures do not delete notes or completion. A successful request is idempotent; a failed request requires a fresh UUID. One pending job per workspace and three attempts per minute bound usage. No automatic retries.

**Rationale**: The user must be able to recover without silent data loss, duplicate provider spending or hidden retries. The database constraints make duplicate successful assets and overlapping jobs impossible.

**Alternatives considered**:
- Automatic retries — rejected: hides failures, increases cost and may send content after consent changes.
- Reusing a failed request ID — rejected: ambiguous outcome and duplicate-call risk.
- Background generation without a status — rejected: users cannot tell whether content is current.

## Decision 4: Validate content before persistence

**Decision**: The provider boundary returns a typed `RevisionContent`: a concept summary, exactly three plan days, three to five four-option questions with one matching answer, and three to ten difficulty-rated flashcards. Malformed, incomplete, refused or unsafe output is rejected and recorded as a failed request.

**Rationale**: Structured validation prevents partial or fabricated assets from being displayed as saved study material. Provider instructions and source checks reduce, but do not prove, resistance to prompt injection or academic-misconduct requests.

**Alternatives considered**:
- Store raw provider text — rejected: cannot enforce the required components or render safely.
- Repair malformed output — rejected: risks inventing content.
- Display partial output — rejected: violates the accepted asset contract.

## Decision 5: Append-only asset history

**Decision**: Each successful generation appends an immutable asset set. Multiple generations remain readable and are labelled with their source version; the first version does not add editing or deletion.

**Rationale**: Learners may regenerate after new notes, and both participants need to distinguish an older suggestion from the current saved source. Append-only history preserves that traceability.

**Alternatives considered**:
- Replace the previous asset set — rejected: destroys provenance.
- Edit a saved set in place — rejected: no agreed edit policy and it weakens source linkage.
- Keep only the newest set — rejected: older revisions would vanish after regeneration.

## Decision 6: Provider Adapter and deterministic regression path

**Decision**: Keep the server-only `RevisionProvider` Adapter. Production uses the configured provider only; tests inject a deterministic provider. No fake mode is enabled in production, and no live provider call is required for regression.

**Rationale**: The Adapter isolates external failure modes and credentials. Deterministic fixtures let tests prove consent, validation, timeout, malformed-output and retry behaviour without paid inference.

**Alternatives considered**:
- Call the provider from the service directly — rejected: harder to test and mixes network concerns with transactions.
- Environment-controlled fake provider — rejected: production could accidentally enable fake content.
- Live provider in CI — rejected: cost, flakiness and secret exposure.

## Decision 7: Reuse the connected `/learn` view

**Decision**: Render saved assets in the existing `/learn` workspace view. Show the source version, provider/model, prompt version and a short source identity; keep AI content as plain text; state that suggestions are not proof of mastery. Use accessible disclosure controls for answers and flashcards.

**Rationale**: `/learn` already has the session context, consent controls and saved-revision list. A separate prototype would not establish real integration.

**Alternatives considered**:
- A new standalone revision page — rejected: duplicates session context and navigation.
- Render provider output as HTML — rejected: injection risk.
- Hide source/provider metadata — rejected: users could not judge freshness or provenance.

## Decision 8: Verify with integration and browser tests

**Decision**: Prove the feature through real HTTP and database tests, direct RLS checks where relevant, and a two-account browser journey. Keep live provider verification opt-in and separately labelled.

**Rationale**: The specification is about persisted, authorized, failure-safe behaviour. A deterministic adapter proves failure handling, not real inference quality.

**Alternatives considered**:
- Unit tests only — rejected: cannot prove consent, RLS, persistence or refresh behaviour.
- Browser-only tests — rejected: hard to exercise timeout, malformed output and RLS directly.
- Live provider as the only evidence — rejected: unavailable, costly and non-deterministic.

## Resolved Clarifications

No unresolved clarification markers remained in the specification. The plan adopts these defaults:

- Both participants may view saved assets; either may request generation.
- Assets are immutable in v1; regeneration appends a new set.
- Asset editing and badge/reputation effects are separate future decisions.
- The AI service may be unavailable; the product fails safely.
- Live provider retention and quality are separate authorization gates.
