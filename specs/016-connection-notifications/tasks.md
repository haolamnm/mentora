# Tasks: Connection request notifications (FG2, SCRUM-128)
Performed: Van Phu Duc (AI-assisted) | Reviewed: (pending) | Edited: (pending)

**Branch**: `feat/scrum-128-connection-notifications` *(not yet created)*
**Plan**: [plan.md](plan.md) · **Spec**: [spec.md](spec.md)

Tick each box as you go. Keep each step green before starting the next.

---

## Backend

- [ ] **T-01** Write a failing test: `GET /connections/unread` returns `{"unread": 0}` for a mentor with no pending requests.
- [ ] **T-02** Add migration `NNN_connection_unread.sql`: `ALTER TABLE connections ADD COLUMN IF NOT EXISTS viewed_by_mentor_at TIMESTAMPTZ DEFAULT NULL`.
- [ ] **T-03** Add `count_unread(conn, mentor_id)` to `repository.py`: `SELECT COUNT(*) FROM connections WHERE mentor_id = $1 AND status = 'pending' AND viewed_by_mentor_at IS NULL`.
- [ ] **T-04** Add `mark_viewed(conn, mentor_id)` to `repository.py`: `UPDATE connections SET viewed_by_mentor_at = NOW() WHERE mentor_id = $1 AND viewed_by_mentor_at IS NULL`.
- [ ] **T-05** Add `GET /connections/unread` to `api.py`. Returns `UnreadCount` for the signed-in user; returns `{"unread": 0}` for non-mentors.
- [ ] **T-06** Call `mark_viewed` inside `service.list_for_mentor()` (the existing list endpoint), in the same transaction.
- [ ] **T-07** Write tests for the remaining acceptance scenarios (SC-001, SC-002): unread increases on new request; drops to 0 after mentor lists; drops when learner withdraws.
- [ ] **T-08** Verify RLS: a mentor cannot read another mentor's unread count directly in SQL.

## Frontend

- [ ] **T-09** Add `getUnreadCount(): Promise<number>` to `lib/connection-api.ts`.
- [ ] **T-10** Add `useUnreadCount()` hook to `lib/use-connections.ts`: calls `getUnreadCount` every 10 seconds.
- [ ] **T-11** Show a numeric badge on the Network nav item when `useUnreadCount() > 0`. Hide it for learners and administrators (the API already returns 0 for them).
- [ ] **T-12** Write or extend the browser E2E test: ask → badge appears on mentor nav → mentor opens Network → badge disappears (SC-003).

## Docs

- [ ] **T-13** Add `Performed` / `Reviewed` names to this file and to `spec.md` and `plan.md` once a teammate reviews.
- [ ] **T-14** Update `docs/requirements/use_cases.md` UC-12 Future scope: move *"notifications about new requests"* from Future scope to the main flow once this merges.
