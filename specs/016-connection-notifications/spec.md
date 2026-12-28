# Feature Specification: Connection request notifications (FG2, SCRUM-128)
Performed: Van Phu Duc (AI-assisted) | Reviewed: (pending) | Edited: (pending)

**Feature Branch**: `feat/scrum-128-connection-notifications` *(not yet created)*

**Created**: 2026-12-27 · **Status**: Backlog — not planned for Sprint 5

**Input**: UC-12 Future scope: *"notifications about new requests (§3.3)"*; user story from Jira SCRUM-128: *"As a mentor, I want a message about a new request, so that a learner does not wait."*

---

## Problem

When a learner sends a connection request, the mentor has no prompt to act. The mentor only sees the request if they open `/connections` on their own. A learner who needs to book a session may wait hours or days with no sign of progress. The fix is an in-app badge that tells the mentor a new request is waiting.

**Out of scope for this spec:** email notifications, push notifications, opt-in preferences, and notification history. Those require external services and user settings that belong in a later feature.

---

## User Scenarios & Testing *(mandatory)*

### User Story 1 — Mentor sees an unread badge (Priority: P1)

When a learner asks to connect, the mentor's **Network** nav item shows a count badge. The count equals the number of pending requests the mentor has not yet opened. Opening the Network page clears the badge.

**Why this priority:** A mentor who does not know a request exists cannot act on it. This is the minimum viable notification.

**Independent Test:** Ask a mentor to connect. Without reloading, the mentor's nav badge shows 1. The mentor opens Network. The badge disappears.

**Acceptance Scenarios:**

1. **Given** a mentor with no pending requests, **When** a learner sends a request, **Then** the mentor's unread count increases by 1 and the Network nav shows the badge.
2. **Given** a mentor with an unread badge, **When** the mentor opens `/connections`, **Then** the badge disappears and the unread count returns to 0.
3. **Given** a mentor with two unread requests, **When** the mentor accepts one, **Then** the badge shows 1 (the remaining unread).
4. **Given** a learner who withdraws a pending request before the mentor opens Network, **Then** the badge count decreases by 1 (down to 0 if that was the only one).
5. **Given** a learner or administrator, **When** they view any page, **Then** no connection badge is shown (badge is mentor-only).

---

### User Story 2 — Unread count is consistent across tabs (Priority: P2)

If the mentor has two tabs open, clearing the badge in one tab also clears it in the other within the next poll cycle (10 seconds).

**Why this priority:** The Network page already polls for open times every 10 seconds. The same interval is acceptable for badge consistency.

**Independent Test:** Open two mentor tabs. Send a request from a learner. Both tabs show the badge. Mark as read in tab 1. Within 10 seconds, tab 2 also shows 0.

**Acceptance Scenarios:**

1. **Given** two tabs of the same mentor, **When** a request arrives, **Then** both tabs show the badge within 10 seconds.
2. **Given** two tabs, **When** the mentor opens Network in one tab, **Then** the badge clears in both tabs within 10 seconds.

---

### Edge Cases

- A request that arrives while the mentor is on the Network page is counted as read immediately (the page is already open).
- Withdrawing a request removes it from the unread count even if the mentor never saw it.
- The unread count never goes below 0.
- Row-level security ensures a mentor can only read their own unread count.

---

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST track, per mentor, how many pending connection requests have not been viewed.
- **FR-002**: The system MUST expose the unread count in the existing `/connections` API response or a new lightweight endpoint (e.g. `GET /connections/unread`).
- **FR-003**: The system MUST set the unread count to 0 when the mentor fetches their pending requests (i.e., opens Network).
- **FR-004**: The system MUST decrease the unread count when a learner withdraws a pending request before the mentor views it.
- **FR-005**: The frontend MUST show a numeric badge on the Network nav item when the unread count is greater than 0.
- **FR-006**: The badge MUST NOT be shown for learners or administrators.

### Non-Functional Requirements

- **NFR-001**: The unread count endpoint MUST respond in under 200 ms on the hosted Supabase database.
- **NFR-002**: The badge MUST update within 10 seconds across tabs (matches the existing poll interval).
- **NFR-003**: No new external service (email, push) is introduced by this feature.

### Key Entities

- **ConnectionUnread**: a per-mentor count stored either as a column on the `connections` table (e.g. `viewed_by_mentor_at`) or as a derived count from a `mentor_viewed_at IS NULL` filter. Final choice is a plan-time decision.

---

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: After a learner asks to connect, `GET /connections/unread` (or equivalent) returns `{"unread": 1}` for the mentor and `{"unread": 0}` for the learner.
- **SC-002**: After the mentor fetches their pending requests, the unread count returns to 0 in the same API call.
- **SC-003**: The Network nav badge appears and disappears correctly in the browser journey: ask → badge appears → mentor opens Network → badge gone.

---

## Assumptions

- In-app badge only. Email and push notifications are future scope.
- The existing 10-second poll on the connections page is the refresh mechanism; no WebSocket is needed.
- The unread state is per-request (a `viewed_by_mentor_at` timestamp), not a separate counter table, to keep the migration minimal.
- Email, push opt-in preferences, and notification history are not built in this spec.
