# Data Model: Revision Assets

**Feature**: `specs/007-revision-assets/spec.md`
**Plan**: `specs/007-revision-assets/plan.md`
**Date**: 2026-11-16

The feature reuses the learning-core schema in `backend/migrations/002_learning.sql`. It does not add a second revision subsystem. All private rows are protected by PostgreSQL row-level security and participant-aware service authorization.

## Entities

### User

| Field | Meaning | Rules |
|---|---|---|
| `id` | Stable participant identity | Primary key |
| `name` | Display name | Required |
| `role` | `learner` or `mentor` | Closed set |

Relationship: a user participates in bookings as a learner or mentor and may submit consent, requests or reviews.

### Booking

| Field | Meaning | Rules |
|---|---|---|
| `id` | Session identity | Primary key |
| `slot_id` | Scheduled slot | References a slot |
| `learner_id` | Learner participant | References a user |
| `mentor_id` | Mentor participant | References a user |
| `status` | `confirmed` or `cancelled` | Cancelled sessions cannot generate assets |

Relationship: one confirmed booking owns at most one workspace.

### Workspace

| Field | Meaning | Rules |
|---|---|---|
| `id` | Private study context | Primary key |
| `booking_id` | Owning booking | Unique; one workspace per booking |
| `current_version` | Latest saved note version | Non-negative integer; starts at 0 |
| `completed_at` | Session completion time | Null until completed; completion is idempotent |
| `created_at` | Creation time | Set on insert |

State rules:
- A workspace is created atomically with a confirmed booking.
- `completed_at` is set only by a participant.
- Completion requires at least one saved note version.
- A cancelled booking closes access; a completed workspace is read-only and cannot be cancelled.

### Workspace Version

| Field | Meaning | Rules |
|---|---|---|
| `workspace_id` | Owning workspace | Composite key with `version` |
| `version` | Immutable snapshot number | Positive integer; monotonically increasing |
| `notes` | Saved written notes | Maximum 12,000 characters; whitespace preserved |
| `whiteboard` | Normalized stroke snapshot | Finite coordinates; bounded strokes and points |
| `author_id` | Participant who saved it | Must be a workspace participant |
| `created_at` | Save time | Set on insert |

State rules:
- Versions are append-only.
- An update with a stale expected version is rejected and does not overwrite the latest snapshot.
- Completed workspaces reject new versions.

### Workspace Consent

| Field | Meaning | Rules |
|---|---|---|
| `workspace_id` | Owning workspace | Composite key with `user_id` |
| `user_id` | Participant granting consent | Must be a workspace participant |
| `allowed` | Current permission | Boolean |
| `updated_at` | Last change time | Updated on every change |

State rules:
- Both participants (learner and mentor) must be allowed before generation.
- Either participant may revoke consent.
- A revoked or changed consent invalidates output produced after the consent snapshot used for the request.

### Revision Request

| Field | Meaning | Rules |
|---|---|---|
| `id` | Request identity | UUID; caller-supplied idempotency key |
| `workspace_id` | Owning workspace | References a workspace |
| `requested_by` | Participant requesting generation | Must be a workspace participant |
| `source_version` | Selected saved note version | Positive integer; must exist in the workspace |
| `status` | `pending`, `succeeded` or `failed` | Closed set |
| `error_code` | Failure reason | Null unless failed |
| `created_at` / `updated_at` | Lifecycle times | Set/updated by the service |

State transitions:

```text
pending ── success + valid output + unchanged source/consent ──> succeeded
pending ── provider/validation/consent/source failure ──────────> failed
pending ── abandoned worker older than 60 seconds ─────────────> failed (abandoned)
```

Invariants:
- At most one `pending` request per workspace.
- A repeated successful request with the same identity and source returns the saved asset.
- A failed or abandoned request cannot be reused; a fresh UUID is required.
- At most three requests per workspace per minute.

### Revision Asset

| Field | Meaning | Rules |
|---|---|---|
| `request_id` | Owning request | Primary key; one asset set per request |
| `workspace_id` | Owning workspace | References a workspace |
| `source_version` | Saved version used | Must match the request and an existing version |
| `source_sha256` | Content identity of the selected notes | 64-character hash |
| `provider` | Provider name | Recorded, never trusted as a quality claim |
| `model` | Provider model | Recorded for traceability |
| `prompt_version` | Instruction/schema version | Recorded for reproducibility |
| `content` | Structured asset set | Validated against the content contract |
| `created_at` | Save time | Set on insert |

Relationships: one request produces zero or one immutable asset set; one asset set belongs to exactly one request, workspace and source version.

### Revision Content

The persisted `content` value must contain:

| Part | Rules |
|---|---|
| `summary` | One to eight non-empty concept statements |
| `plan` | Exactly three days numbered 1, 2 and 3, each with a non-empty task |
| `quiz` | Three to five questions; four distinct choices; one correct index; answer equals the selected choice |
| `flashcards` | Three to ten cards; non-empty question and answer; difficulty in `easy`, `medium`, `hard` |

## Privacy and Authorization Rules

- Only the learner and mentor on the owning booking may read the workspace, versions, consent and assets.
- Non-participants receive a not-found response, not a forbidden response that reveals existence.
- Notes leave the server only after both consents are current and only for the selected saved version.
- Direct database reads must respect row-level security; service-level checks are a second layer.
- No audio, video, transcript or unrelated profile data is part of this model.
- No asset content is used for public model training.
- Assets are rendered as text; provider output is never injected as HTML.

## Deferred Decisions

- Editing or deleting an individual asset inside a saved set.
- Badge, Koban or reputation effects of revision assets.
- Provider-side retention period and data-processing terms.
- Real-provider quality review and educational effectiveness.
