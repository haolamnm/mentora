# Implementation Plan: Connection request notifications (FG2, SCRUM-128)
Performed: Van Phu Duc (AI-assisted) | Reviewed: (pending) | Edited: (pending)

**Branch**: `feat/scrum-128-connection-notifications` *(not yet created)*
**Date**: 2026-12-27 · **Spec**: [spec.md](spec.md)

---

## Summary

Add a `viewed_by_mentor_at` timestamp column to the `connections` table. When a learner sends a request, the column is NULL. When the mentor fetches their pending list, all NULL rows for that mentor are stamped with the current time. A new lightweight endpoint `GET /connections/unread` returns the count of NULL rows. The frontend reads this count on each poll and shows a badge on the Network nav item.

No external service is added. The existing 10-second poll drives badge freshness.

---

## Technical Context

**Language/Version**: Python 3.14, TypeScript (Next.js 16.4.6, React 19.3.0)

**Primary Dependencies**: FastAPI, Pydantic, psycopg 3 (existing)

**Storage**: New column `viewed_by_mentor_at TIMESTAMPTZ` on `connections` table, via a new migration `NNN_connection_unread.sql`.

**Testing**: New test file `backend/tests/test_connection_notifications.py`; extend `backend/tests/e2e/browser_connections.py`.

**Target Platform**: Web; API on Vercel, database on Supabase

**Performance Goals**: `GET /connections/unread` under 200 ms (single indexed COUNT on `connections`).

**Constraints**: Outsiders get 404, never 403; identity from session cookie; RLS must limit each mentor to their own count.

---

## Constitution Check

| Rule (`specs/constitution.md`) | Result |
| --- | --- |
| Rule 1.1: human mentor directs learning | Pass. Badge only informs; the mentor still decides to accept or decline. |
| Rule 5.1: private records under RLS | Pass. Unread count is derived from the mentor's own rows; no other user sees it. |
| Section 3 stack | Same recorded deviation: Vercel + Supabase. |

---

## Project Structure

### New and changed files

```text
backend/
├── migrations/NNN_connection_unread.sql        # ADD COLUMN viewed_by_mentor_at
├── mentora/features/connections/
│   ├── repository.py                           # mark_viewed(), count_unread()
│   ├── service.py                              # call mark_viewed on list_pending(); expose unread count
│   ├── api.py                                  # GET /connections/unread
│   └── models.py                               # UnreadCount response model
└── tests/test_connection_notifications.py      # new

frontend/src/
├── lib/connection-api.ts                       # add getUnreadCount()
├── lib/use-connections.ts                      # add useUnreadCount() hook (polls every 10 s)
└── components/layout/NavItem.tsx (or equiv.)   # show badge when count > 0
```

---

## Design Decisions

### Store viewed state as a column, not a separate table

A `viewed_by_mentor_at TIMESTAMPTZ DEFAULT NULL` column on `connections` is the simplest approach. The unread count is `SELECT COUNT(*) FROM connections WHERE mentor_id = $1 AND status = 'pending' AND viewed_by_mentor_at IS NULL`. No join, no extra table, one index scan.

Alternative considered: a separate `notifications` table. Rejected because it adds schema complexity for a single boolean state.

### Mark as read on list, not on a separate endpoint

When the mentor calls `GET /connections` (which lists pending requests), the service stamps all unread rows in the same transaction. This means opening Network always clears the badge — no extra click needed.

### Poll, not WebSocket

The connections page already polls every 10 seconds. `useUnreadCount` uses the same interval via `setInterval`. Adding a WebSocket for a badge is not worth the infrastructure cost.

### Badge is frontend-only for learners

The backend `GET /connections/unread` returns 0 for non-mentors rather than 403, to keep the frontend logic simple (no role check before calling the endpoint).
