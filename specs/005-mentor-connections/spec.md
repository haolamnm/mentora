# Feature specification: mentor connections before booking
Performed: Claude Code assisting Tri Le. Reviewed: human peer review pending. Edited: Tri Le.

Created 2026-11-16. Tri lane, Sprint 4. **Not in the Sprint 4 plan yet:** this file is also the ticket proposal for Hao Lam (planner). No Jira key exists; do not mark any Jira item Done from this work until Hao adds the ticket and a human peer approves the PR.

**Scope of Tri's lane: UI/UX only.** The screens are built against [contracts/connections-api.md](contracts/connections-api.md). Until a teammate implements it, requests are labelled *Sample* and kept in the browser (`frontend/src/lib/connection-api.ts`). The UI hides open times of mentors who have not accepted, but **only the server can enforce it**: today `GET /api/slots` and `POST /api/bookings` still accept any learner.

## Why
PA3 booking lets any learner book any published slot. On 2026-11-16 Tri rejected that ("tự nhiên không có gì ai lạ quắc muốn vào bấm cũng được à?"): like LinkedIn, both sides must agree first. The learner swipes right (asks to connect), the mentor accepts, and only then can the learner see the mentor's open times and book.

## User stories
**US1 — Ask to connect.** In `/discover` a learner swipes right, presses →, or presses "Ask to connect with {name}". The request carries the learner's need (the discovery text) and course. The "Your requests" pile shows each request: *Waiting for reply*, *Connected* (with Book) or *Not available*. A pending request can be withdrawn. The same action appears on `/mentors/{id}` and the booking page.

**US2 — Mentor decides.** `/connections` (mentor) lists new requests with the learner's name, course, need and time asked, with Accept and Decline. Accepted learners appear under "Your learners"; the mentor can remove one (existing bookings stay).

**US3 — Book only when connected.** `/booking` shows learners only open times of mentors who accepted them (a slot the learner already holds stays visible). `/booking?mentor=X` without an accepted connection shows a "Connect with X first" / "Waiting for X to accept" / "X can't take new learners right now" panel instead of times and the booking form. Feed offers and the profile page show "Book" only when connected.

**US4 — Learner overview.** `/connections` (learner) lists their requests, connected first, with Book, Withdraw or Find another mentor.

## Rules for the server (proposal)
- One live request per learner–mentor pair; a new request after a decline replaces it.
- Only the mentor named in a request may accept or decline it; only its learner may withdraw it. Others get 404.
- `GET /api/slots` returns a learner only slots of accepted mentors (plus a slot they hold); `POST /api/slots/{id}/hold` and `POST /api/bookings` reject a learner who is not connected (404 or 403 `not_connected`).
- Removing a connection blocks new bookings but does not cancel confirmed ones.
- Message ≤ 500 characters, rendered as text.

## Out of scope
Notifications (email/push) for new requests, mentor-side swiping, request expiry, blocking/reporting.
