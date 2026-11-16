# Interface Contract: Revision Assets

**Feature**: `specs/007-revision-assets/spec.md`
**Canonical schema**: `GET /openapi.json` on the FastAPI service
**Date**: 2026-11-16

All endpoints are under `/api`, require the HTTP-only session cookie, send `Cache-Control: no-store`, and reject explicit foreign origins on mutations. Identity and authorization come from the server session, never from request bodies. Error details use `{ "code": "...", "message": "..." }`; malformed input uses the framework's 422 shape.

## 1. Read a workspace and its saved assets

`GET /api/workspaces/{workspace_id}`

**Success**: `200 WorkspaceSnapshot`

```json
{
  "id": "workspace-uuid",
  "booking_id": "booking-id",
  "topic": "AVL rotations",
  "study_brief": "Explain double rotations.",
  "current_version": 2,
  "completed_at": "2026-11-16T10:00:00Z",
  "notes": "Saved notes text",
  "whiteboard": {"strokes": []},
  "consents": {"learner-tri": true, "mentor-hao": true},
  "synchronization": "versioned snapshots; refresh to receive saved changes",
  "revisions": [
    {
      "request_id": "4b8d2a9e-8d0d-4a7f-9dd2-6c8b5d4f1a2b",
      "source_version": 2,
      "source_sha256": "64-hex-character-content-hash",
      "provider": "gemini",
      "model": "configured-model",
      "prompt_version": "notes-revision-v1",
      "created_at": "2026-11-16T10:01:00Z",
      "content": {
        "summary": ["AVL rotations preserve height balance."],
        "plan": [
          {"day": 1, "task": "Recall the saved AVL notes."},
          {"day": 2, "task": "Compare single and double rotations."},
          {"day": 3, "task": "Self-test with the generated questions."}
        ],
        "quiz": [
          {
            "question": "What does a rotation preserve?",
            "answer": "Height balance.",
            "choices": ["Height balance.", "Insertion order.", "Node count.", "Key order."],
            "correct_index": 0
          }
        ],
        "flashcards": [
          {"question": "Balance factor?", "answer": "Left height minus right height.", "difficulty": "easy"}
        ]
      }
    }
  ]
}
```

**Errors**:
- `401` — no valid session.
- `404` — workspace not found or caller is not a participant.
- `409` — the booking was cancelled; access is closed.

The example abbreviates the quiz/flashcard counts; persisted assets must satisfy the full 3–5 question and 3–10 flashcard rules.

## 2. Record or revoke consent

`PUT /api/workspaces/{workspace_id}/ai-consent`

Request:

```json
{"allowed": true}
```

**Success**: `200`

```json
{
  "consents": {"learner-tri": true, "mentor-hao": false},
  "all_consented": false
}
```

**Errors**:
- `401` — no valid session.
- `404` — workspace not found or caller is not a participant.
- `409` — cancelled booking; consent may still be revoked after completion, but the booking must remain accessible.

Only the current participant's consent can change. No request field names another user.

## 3. Save the selected notes

`PUT /api/workspaces/{workspace_id}/notes`

This prerequisite for generated assets is included so the source version is unambiguous.

Request:

```json
{
  "expected_version": 1,
  "notes": "Saved notes text",
  "whiteboard": {"strokes": []}
}
```

Rules:
- `expected_version` must equal the current version.
- `notes` is whitespace-preserving and bounded to 12,000 characters.
- Stale writes return `409` and must not overwrite the latest version.
- Completed workspaces reject new saves with `409`.

## 4. Complete the session

`POST /api/workspaces/{workspace_id}/complete`

**Success**: `200 WorkspaceSnapshot` with `completed_at` set.

Rules:
- Requires at least one saved note version.
- Idempotent: repeated calls preserve the original completion time.
- Completion is independent of AI success and prevents cancellation or further note edits.
- `409` when no notes are saved or the booking is no longer active.

## 5. Generate revision assets

`POST /api/workspaces/{workspace_id}/revisions`

Request:

```json
{
  "request_id": "4b8d2a9e-8d0d-4a7f-9dd2-6c8b5d4f1a2b",
  "source_version": 2
}
```

**Success**: `200 SavedRevision` — the same shape as one item in the `revisions` array above.

Generation preconditions:
- Caller is a participant.
- The booking is confirmed.
- The workspace is completed.
- Both participants currently consent.
- `source_version` is the current saved version.
- No other request is pending for this workspace.
- The workspace has made fewer than three requests in the last minute.

Failures:

| Status | Code | Meaning |
|---|---|---|
| `401` | — | No valid session |
| `403` | `consent_required` | At least one participant has not consented |
| `404` | — | Workspace not found or caller is not a participant |
| `409` | `complete_first` | Session is not completed |
| `409` | `stale_source` | Selected version is not the current saved version |
| `409` | `request_already_attempted` | Failed/abandoned request ID cannot be reused |
| `409` | `generation_in_progress` | Another generation is pending for this workspace |
| `409` | `source_or_consent_changed` | Source or consent changed during generation; output discarded |
| `422` | `empty_notes` / `unsafe_source` | Source cannot be used safely |
| `429` | `revision_rate_limit` | Too many attempts in the minute window |
| `502` | `invalid_provider_output` | Provider output failed validation |
| `503` | `provider_unavailable` / `provider_not_configured` | AI service unavailable or not configured |

Failure guarantees:
- Saved notes and completion remain unchanged.
- No partial asset is saved.
- No automatic retry occurs.
- Any output produced after a source/consent change is discarded.

Idempotency:
- Repeating the same successful request identity, workspace, requester and source version returns the saved asset without another provider call.
- Reusing a failed request identity returns `409`; retry requires a new UUID.

## 6. UI contract: `/learn`

The connected learning view must:
- Show the saved revisions newest first.
- Label each set with `Notes v{source_version}`, provider, model, prompt version and a shortened source identity.
- Render summary, three-day plan, quiz choices/answer and flashcards as plain text.
- Use accessible disclosure controls for answers and flashcards.
- State that suggestions are tied to saved notes and are not a verified measure of mastery.
- Show that generation requires both consents and a completed session.
- Preserve saved revisions after refresh or a new session.
- Never inject provider output as HTML.

## 7. Contract verification

- Typed success models are visible in `/openapi.json`.
- `backend/tests/test_learning.py` covers consent, source pinning, idempotency, failure preservation and rate limiting.
- `backend/tests/test_ai_failure_paths.py` (S4-29 branch) covers timeout, malformed output, stale source and retry.
- `backend/tests/e2e/browser_learning.py` covers the two-account browser path and refresh persistence.
- Live provider success remains a separate, opt-in check.
