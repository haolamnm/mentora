# Contract: existing API surface that must survive the rebuild

The client is fixed. After the rebuild, these routes and their response fields must behave as they do on the current schema. Tests in `backend/tests/` are the authority; this list is the smoke checklist.

## Routes (all prefixed `/api`)

| Method | Path | Response contract |
|---|---|---|
| GET | `/health` | `{status, database, demo_auth}` |
| GET | `/demo/accounts` | demo account list when demo auth is on |
| POST | `/demo/login` | session cookie; user payload |
| POST | `/logout` | clears session |
| GET | `/me` | user id, name, role, roles[] |
| GET | `/slots` | mentor, start/end, availability |
| POST | `/slots` | created slot (`201`) |
| POST | `/slots/{slot_id}/hold` | hold outcome |
| POST | `/bookings` | created booking (`201`): id, slot, learner, mentor, topic, notes, status, created_at |
| GET | `/bookings` | participant bookings |
| POST | `/bookings/{booking_id}/cancel` | cancelled booking |
| GET | `/bookings/{booking_id}/calendar` | calendar payload |
| GET | `/mentors` | `MentorResults`: `items[]` with `user_id`, `name`, `bio`, `courses`, `subjects`, `school_level`, `published`, `match` |
| PUT | `/mentors/me/profile` | `SavedProfile` |
| POST | `/bookings/{booking_id}/workspace` | `WorkspaceRecord` |
| GET | `/workspaces/{workspace_id}` | `WorkspaceSnapshot` |
| PUT | `/workspaces/{workspace_id}/notes` | `WorkspaceSnapshot` |
| PUT | `/workspaces/{workspace_id}/ai-consent` | `ConsentResult` |
| POST | `/workspaces/{workspace_id}/revisions` | `SavedRevision` |
| GET | `/workspaces/{workspace_id}/revisions/{request_id}` | revision result |
| POST | `/workspaces/{workspace_id}/revision-requests` | created/queued revision request |

## Invariants

- `GET /mentors` keeps the legacy `courses` and `subjects` arrays and the `match` shape; canonical catalogue labels are used without removing fields.
- `POST /bookings` accepts the same body and still rejects a double-booked slot.
- Workspace and revision payload shapes are unchanged; RLS participant rules are preserved.
- Unauthorized private resources return **404**, not 403.
- Additive-only schema changes: `bookings.class_id` is optional; imported profiles never appear in `/mentors` until reviewed and published; imported profiles that do appear carry an explicit externally-sourced/unverified marker without changing existing keys.

## Error envelope

`core.errors.fail(status, code, message)` is unchanged. The client displays `message`.

## Verification

- `uv run pytest -q` from `backend/` (tests use `mentora_pa3_test`, never Supabase).
- Manual smoke on the rehearsal project: sign in, `/api/mentors`, create a slot, book it, open the workspace, save notes.
- `git diff --stat frontend/` is empty.
