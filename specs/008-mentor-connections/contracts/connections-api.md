# Contract v1: mentor connections API (SCRUM-107)
Performed: Claude Code assisting Tri Le. Reviewed: human peer review pending. Edited: Tri Le.

Status 2026-11-17: **v1, ready to implement.** It replaces the earlier proposal in this file. The UI is finished against it: `frontend/src/lib/connection-api.ts`, `lib/use-connections.ts`, `/connections`, `/discover`, `/feed`, `/mentors/{id}` and `/booking`. While `GET /api/connections` answers `404`/`405`, the UI stores requests in the browser and shows them as **Sample**. When the endpoint returns `200`, the UI uses the server automatically, with no frontend change. Only the server can enforce the gate, and today any learner can still hold and book any slot.

## Proposed owners (to confirm with Hao, planner)

The split follows the owner table in `docs/management/sprint4/README.md`.

| Part | Owner | Reviewer |
| --- | --- | --- |
| Migration `NNN_connections.sql`: table, unique index, RLS | Dat Nguyen | Van Phu Duc |
| `features/connections/`: api, service, repository and pytest | Nguyen Minh Duc | Tri Le |
| Booking enforcement in `features/booking/service.py` (slots, hold, confirm) | Hao Lam (booking transition, S4-12) | Dat Nguyen |
| Browser check `browser_connections.py` against the real API (remove the sample seeding) | Van Phu Duc | Hao Lam |
| UI follow-ups, if any, after the API lands | Tri Le | Nguyen Minh Duc |

## Endpoints

All endpoints need a session (`401` otherwise). Errors use the project shape `{"detail": {"code", "message"}}` (`core.errors.fail`). Following the project rule "outsiders get 404", a person who is not a party to a connection gets `404 connection_not_found`, never `403`.

| Method and path | Who | Request | Success | Errors |
| --- | --- | --- | --- | --- |
| `GET /api/connections` | learner, mentor | — | `200 Connection[]`, newest first. A learner gets the requests they sent; a mentor gets the requests they received. | — |
| `POST /api/connections` | learner | `{mentor_id, message, course}` | `201 Connection` (new). Returns `200 Connection` if a live request (`pending` or `accepted`) already exists for the pair. | `403 learners_only`; `404 mentor_not_found` (missing or unpublished); `422` validation |
| `POST /api/connections/{id}/accept` | the named mentor | — | `200 Connection` (`accepted`, `responded_at` set) | `404 connection_not_found`; `409 not_pending` |
| `POST /api/connections/{id}/decline` | the named mentor | — | `200 Connection` (`declined`, `responded_at` set) | `404 connection_not_found`; `409 not_pending` |
| `DELETE /api/connections/{id}` | the learner (withdraw a pending request, or end an accepted one); the mentor (end an accepted one) | — | `204` | `404 connection_not_found` |

Validation: `message` is 0–500 characters and `course` is 0–100 characters, both trimmed and stored as plain text. `mentor_id` must name a user whose role is `mentor` and whose profile is published.

```ts
type Person = { id: string; name: string; avatar_url: string | null };
type Connection = {
  id: string;                     // uuid
  learner: Person; mentor: Person;
  status: "pending" | "accepted" | "declined";
  message: string;                // learner's need in their own words
  course: string;                 // optional course code, "" if none
  created_at: string;             // ISO 8601 UTC
  responded_at: string | null;
};
```

## Database (proposal for the migration owner)

```sql
CREATE TABLE IF NOT EXISTS connections (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  learner_id text NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  mentor_id  text NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  status text NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','accepted','declined')),
  message text NOT NULL DEFAULT '' CHECK (char_length(message) <= 500),
  course  text NOT NULL DEFAULT '' CHECK (char_length(course) <= 100),
  created_at timestamptz NOT NULL DEFAULT now(),
  responded_at timestamptz,
  CHECK (learner_id <> mentor_id)
);
-- One live request per pair. A request after a decline replaces the declined row.
CREATE UNIQUE INDEX IF NOT EXISTS connections_live_pair
  ON connections (learner_id, mentor_id) WHERE status IN ('pending','accepted');
CREATE INDEX IF NOT EXISTS connections_mentor ON connections (mentor_id, status);
```

Row-level security works like `credentials`. A row is visible only to its learner and its mentor. The learner may insert rows only for themselves. The mentor may update `status` and `responded_at` while the row is `pending`. Either party may delete. `DELETE` removes the row. Confirmed bookings are separate rows and stay as they are.

## Booking enforcement (the real gate)

| Call | Rule for a learner who is **not** in an `accepted` connection with the slot's mentor |
| --- | --- |
| `GET /api/slots` | Leave that mentor's slots out, except a slot the learner already holds (`held_by_you`). |
| `POST /api/slots/{id}/hold` | The same `404` the service already raises for an unavailable slot ("This slot is unavailable."). The slot does not exist for them. |
| `POST /api/bookings` | The same `404` it already raises for an unknown slot ("Slot not found."), checked in the same transaction as the confirm. |

Mentors and admins are unchanged. Removing a connection blocks new holds and bookings, but it does not cancel confirmed bookings.

The UI already handles each of these cases: it hides the times, shows the "Connect with X first" gate on `/booking?mentor=X`, and re-reads the connections and slots when a hold or confirm fails.

## Acceptance tests (pytest, through HTTP against the test DB)

1. A learner creates a request (`201`). The same pair again returns `200` with the same id. A mentor or admin posting gets `403 learners_only`. An unpublished or unknown mentor gets `404`.
2. The named mentor accepts (`200`, `responded_at` set). A second accept returns `409 not_pending`. Another mentor, or the learner, accepting returns `404`.
3. Decline, then the learner asks again: the new row is `pending`, and the old declined row is replaced (still one row for the pair).
4. `GET /api/connections` lists only the caller's own rows for a learner, a mentor and a third user.
5. Gate: a learner who is not connected sees no slots from that mentor, and both hold and book return `404`. After accept, the same learner sees the slots and can hold and book. After `DELETE`, new holds return `404` and the earlier confirmed booking is still `confirmed`.
6. RLS: a direct `SELECT` under `act_as(third_user)` returns no rows.

## Out of scope for v1

Notifications for new requests, request expiry, blocking or reporting, and mentor-initiated requests.
