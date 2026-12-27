# Feature Specification: Mentor connections before booking (FG2/FG3, SCRUM-107)
Performed: Le Nguyen Anh Tri (AI-assisted) | Reviewed: Nguyen Minh Duc | Edited: Lam Chi Hao (AI-assisted)

**Feature Branch**: `feat/scrum-107-connections-gate`

**Created**: 2026-11-16 · **Revised**: 2026-11-28

**Status**: Implemented and merged (PR #119); stored profile fields integrated in PR #122

**Input**: Tri Le, 2026-11-16: "tự nhiên không có gì ai lạ quắc muốn vào bấm cũng được à?" (why can any stranger book anyone?). As on LinkedIn, both sides must agree before a learner can book a mentor.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Learner asks to connect (Priority: P1)

From `/discover`, a mentor profile (`/mentors/{id}`) or the booking page, a learner asks a published mentor to connect. The request carries the learner's need and course. The learner sees each request as *Waiting for reply*, *Connected* (with Book) or *Not available*, and can withdraw a pending request.

**Why this priority**: Nothing can be booked without an accepted connection, so this is the entry to the booking loop.

**Independent Test**: As a learner, ask a published mentor, then ask again. One pending request exists. Covered by `backend/tests/test_connections.py::test_create_idempotent_role_and_validation` and `test_concurrent_requests_create_one_row`.

**Acceptance Scenarios**:

1. **Given** a published mentor and no live request, **When** the learner asks to connect with a message of at most 500 characters and a course of at most 100, **Then** a pending request is stored and returned with 201.
2. **Given** a pending or accepted request already exists for the pair, **When** the learner asks again (even concurrently), **Then** the existing request is returned with 200 and no second row is created.
3. **Given** an unknown or unpublished mentor, or the learner's own id, **When** the learner asks, **Then** the request fails with 404 `mentor_not_found`.
4. **Given** a mentor or an administrator, **When** they try to ask to connect, **Then** the request fails with 403 `learners_only`.
5. **Given** a pending request, **When** the learner withdraws it, **Then** it is deleted (204).

---

### User Story 2 - Mentor accepts or declines (Priority: P1)

On `/connections`, a mentor sees new requests with the learner's name, course, need and request time, and accepts or declines each. Accepted learners appear under "Your learners", and the mentor can remove one.

**Why this priority**: The mentor's consent is what makes the gate meaningful.

**Independent Test**: The mentor accepts one request and declines another. Only the accepted learner sees open times. Covered by `test_accept_decline_permissions_and_reask_replaces_declined`.

**Acceptance Scenarios**:

1. **Given** a pending request to this mentor, **When** the mentor accepts or declines, **Then** the status and response time are stored.
2. **Given** a request that was already answered, **When** the mentor answers again, **Then** the request fails with 409 `not_pending`.
3. **Given** a request to another mentor, or an id that is not a UUID, **When** anyone other than its mentor answers, **Then** the request fails with 404 `connection_not_found`.
4. **Given** a declined request, **When** the learner asks again, **Then** the declined row is replaced by a new pending request.
5. **Given** an accepted connection, **When** the mentor or the learner removes it, **Then** it is deleted. Confirmed bookings stay; new holds and confirmations are blocked.

---

### User Story 3 - Booking only when connected (Priority: P1)

`/booking` shows a learner only the open times of mentors who accepted them, plus a slot the learner already holds. `/booking?mentor=X` without an accepted connection shows "Connect with X first", "Waiting for X to accept" or "X can't take new learners right now" instead of times. The server enforces the same rule.

**Why this priority**: A rule that only the browser enforces is not a rule.

**Independent Test**: `test_connections.py::test_booking_gate_enforcement_and_rls`, and the browser journey `backend/tests/e2e/browser_connections.py` (ask → accept → slots → booking; declined learner gated; 390 px).

**Acceptance Scenarios**:

1. **Given** no accepted connection, **When** the learner lists slots, **Then** the mentor's slots are not returned.
2. **Given** no accepted connection, **When** the learner holds or confirms one of the mentor's slots, **Then** the request fails with 404, as if the slot did not exist.
3. **Given** an accepted connection, **When** the learner lists, holds and confirms, **Then** booking works as in `001-session-booking`.

---

### User Story 4 - Learner overview (Priority: P3)

On `/connections`, a learner lists their requests, connected mentors first, with Book, Withdraw or Find another mentor.

**Why this priority**: A convenience view; the same states are visible from discover and booking.

**Independent Test**: `test_list_scoping_persistence_and_delete_rules`.

**Acceptance Scenarios**:

1. **Given** requests to several mentors, **When** the learner opens `/connections`, **Then** only the learner's own requests are listed and they persist after reload.
2. **Given** an administrator, **When** they list connections, **Then** an empty list is returned.

### Edge Cases

- Two concurrent requests for the same pair create one row (pair lock plus a partial unique index on live rows).
- A connection removed while the learner holds a slot blocks the confirmation (`001-session-booking`, scenario 1.8).
- Messages are stored and shown as plain text, never as HTML.
- Row-level security limits each row to its learner and mentor, even for direct SQL.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST let only learners request a connection, and only with published mentors other than themselves.
- **FR-002**: The system MUST keep at most one live (pending or accepted) request per learner–mentor pair, and MUST return the existing one on a repeated request.
- **FR-003**: The system MUST let only the named mentor accept or decline a pending request, and MUST reject a second answer with 409.
- **FR-004**: The system MUST let the learner withdraw a pending request or remove an accepted one, and the mentor remove an accepted one. Everyone else gets 404.
- **FR-005**: The system MUST replace a declined request with a new pending one when the learner asks again.
- **FR-006**: The system MUST return a learner only slots of accepted mentors (plus a slot the learner holds), and MUST reject hold and confirmation without an accepted connection.
- **FR-007**: Removing a connection MUST NOT cancel confirmed bookings.
- **FR-008**: The system MUST validate the message (at most 500 characters) and the course (at most 100).

### Key Entities

- **Connection**: learner, mentor, status (`pending`, `accepted`, `declined`), message, course, request time, response time. Table `connections`, `backend/migrations/010_connections.sql`.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 0 slots of an unconnected mentor are returned, held or booked in the gate test (`test_booking_gate_enforcement_and_rls`).
- **SC-002**: Concurrent requests for one pair produce exactly one row in 100% of runs (`test_concurrent_requests_create_one_row`).
- **SC-003**: The browser journey ask → accept → book passes on desktop and at 390 px (`browser_connections.py`).

## Assumptions

- Notifications for new requests, request expiry, mentor-side swiping and blocking or reporting a user are out of scope.
- The API contract is [contracts/connections-api.md](contracts/connections-api.md).

## Executed acceptance scenarios (PA5)

These scenarios are the executed system test cases, so they show what the product does now. `scripts/test_docs.py` keeps the table up to date.

### UC-12

<!-- generated: scenarios UC-12 -->

| Case | Given | When | Then | Run 10 |
| --- | --- | --- | --- | --- |
| TC-12-01 | A learner and a mentor with an open time. | 1. The learner asks from the connect gate. 2. The mentor accepts in Network. 3. The learner reloads. | The gate says Waiting, then the open time appears. | Pass |
| TC-12-02 | A pending request. | 1. Ask again. | HTTP 200 with the same request; one row is stored. | Pass |
| TC-12-03 | No request yet. | 1. Send five requests in the same instant. | One request is stored and no server error occurs. | Pass |
| TC-12-04 | A pending request. | 1. The mentor declines. 2. The learner asks again. | Declined, then one new pending request replaces it. | Pass |
| TC-12-05 | An accepted request. | 1. The mentor declines it from an old tab. | HTTP 409 "This connection request has already been answered." | Pass |
| TC-12-06 | A pending request to mentor A. | 1. The learner accepts it. 2. Mentor B accepts it. | HTTP 404 both times. | Pass |
| TC-12-07 | Signed in as a mentor, then as an administrator. | 1. Ask a mentor to connect. | HTTP 403 both times. | Pass |
| TC-12-08 | An unpublished mentor. | 1. Ask that mentor. 2. Ask an unknown ID. | HTTP 404 both times. | Pass |
| TC-12-09 | No request yet. | 1. Ask with a message of 501 characters. 2. Ask with 500. | HTTP 422, then HTTP 201. | Pass |
| TC-12-10 | A connected pair with a confirmed booking and another open time. | 1. The mentor removes the connection. 2. The learner holds the other time. | HTTP 204; the hold gets HTTP 404; the confirmed booking stays. | Pass |
| TC-12-11 | The learner holds a time. | 1. The mentor removes the connection. 2. The learner confirms. | HTTP 404 "Slot not found."; no booking. | Pass |

<!-- /generated -->
