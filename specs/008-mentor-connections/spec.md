# Feature specification: mentor connections before booking (SCRUM-107)
Performed: Claude Code assisting Tri Le; Antigravity assisting Tri Le (SCRUM-107 backend alignment). Reviewed: human peer review pending (Nguyen Minh Duc). Edited: Tri Le.

Updated 2026-11-28 (originally created 2026-11-16). Tri lane, Sprint 4 (**SCRUM-107** · FG3 / UC-03).

**Status: Implemented end-to-end.** `backend/migrations/010_connections.sql`, `backend/mentora/features/connections/`, `backend/mentora/features/booking/`, and `frontend/src/lib/{connection-api,use-connections}.ts` implement the `/api/connections` API, PostgreSQL RLS, and the server-side booking gate against [contracts/connections-api.md](contracts/connections-api.md). The temporary browser-only `localStorage` **Sample** fallback has been removed; `GET /api/slots`, `POST /api/slots/{id}/hold`, and `POST /api/bookings` enforce an `accepted` connection on the server.

## Why
Performed: Claude Code assisting Tri Le; Antigravity assisting Tri Le. Reviewed: human peer review pending (Nguyen Minh Duc). Edited: Tri Le.

PA3 booking lets any learner book any published slot. On 2026-11-16 Tri rejected that ("tự nhiên không có gì ai lạ quắc muốn vào bấm cũng được à?"): like LinkedIn, both sides must agree first. The learner swipes right (asks to connect), the mentor accepts, and only then can the learner see the mentor's open times and book.

## User stories
Performed: Claude Code assisting Tri Le; Antigravity assisting Tri Le. Reviewed: human peer review pending (Nguyen Minh Duc). Edited: Tri Le.

**US1 — Ask to connect.** In `/discover` a learner swipes right, presses →, or presses "Ask to connect with {name}". The request carries the learner's need (the discovery text) and course. The "Your requests" pile shows each request: *Waiting for reply*, *Connected* (with Book) or *Not available*. A pending request can be withdrawn (`DELETE /api/connections/{id}`); declined rows cannot be withdrawn/removed (`RequestsPile.tsx` hides the button). The same `ConnectAction` appears on `/mentors/{id}` and the booking gate on `/booking`.

**US2 — Mentor decides.** `/connections` (mentor) lists incoming pending requests with the learner's name, course, need and time asked, with Accept and Decline. Accepted learners appear under "Your learners"; the mentor can remove one (`DELETE /api/connections/{id}`), blocking new holds/bookings while keeping confirmed bookings intact.

**US3 — Book only when connected.** `/booking` shows learners only open times of mentors who accepted them (a slot the learner already holds stays visible via `held_by_you`). `/booking?mentor=X` without an accepted connection shows a "Connect with X first" / "Waiting for X to accept" / "X can't take new learners right now" panel instead of times and the booking form. Feed offers and `/mentors/{id}` show "Book" only when connected.

**US4 — Learner overview.** `/connections` (learner) lists their requests, connected first, with Book, Withdraw (for `pending`) or Find another mentor (for `declined`).

## Server rules (implemented in SCRUM-107)
Performed: Antigravity assisting Tri Le. Reviewed: human peer review pending (Nguyen Minh Duc). Edited: Tri Le.

- Only learners may call `POST /api/connections` (`403 learners_only` for mentors/admins). Target `mentor_id` must be a published mentor (`404 mentor_not_found` otherwise).
- One live request (`pending` or `accepted`) per learner–mentor pair enforced by partial unique index `connections_live_pair` and serialized with `pg_advisory_xact_lock`; repeating a live request returns `200` with the existing row. A new request after `declined` replaces the declined row in place (`201`).
- Only the mentor named in a request may accept or decline it (`409 not_pending` if already answered); outsiders and learners get `404 connection_not_found`.
- Only its learner (when `pending` or `accepted`) or its mentor (when `accepted`) may delete a connection (`204`); outsiders and mentors trying to delete a `pending`/`declined` row get `404 connection_not_found`.
- `GET /api/slots` returns a learner only slots of mentors in an `accepted` connection (plus a slot they hold via `held_by_you`); `POST /api/slots/{id}/hold` and `POST /api/bookings` check the accepted connection in the same transaction before slot state and return `404` for unconnected learners (no existence leak).
- Removing a connection blocks new holds and bookings immediately, including an already-held slot that has not been confirmed yet (`404` on confirm), while leaving existing confirmed bookings intact.
- `message` (0–500 characters) and `course` (0–100 characters) are trimmed and stored/rendered as plain text.
- Under production Supabase `users_read` RLS, participant display names are resolved safely via `SECURITY DEFINER` function `connection_party_name(uid)` for authorized connection rows without exposing `users` rows to outsiders.

## Out of scope
Performed: Claude Code assisting Tri Le; Antigravity assisting Tri Le. Reviewed: human peer review pending (Nguyen Minh Duc). Edited: Tri Le.

Notifications (email/push) for new requests, mentor-side swiping, request expiry, blocking/reporting.
