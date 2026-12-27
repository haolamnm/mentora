# Feature Specification: Session booking and availability (FG3, UC-03)
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

**Feature Branch**: `001-session-booking`

**Created**: 2026-11-14 · **Revised**: 2026-11-28

**Status**: Implemented (PA3), extended by the connection gate (`008-mentor-connections`, PR #119)

**Input**: UC-03 "Book and manage a conflict-free session" in `docs/requirements/use_cases.md`.

> Retro-specified on 2026-11-28 from the PA3 implementation; the original 2026-11-14 version is in Git history. The PA3 version was free prose committed together with the code, so it did not drive the work. This version follows the Spec Kit template, maps one acceptance scenario to each UC-03 alternative flow, and describes only behaviour that the merged code has (`backend/mentora/features/booking/`, `backend/migrations/001_baseline.sql`, `frontend/src/app/booking/`).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Learner holds and confirms a session (Priority: P1)

A learner who is connected with a mentor picks one of the mentor's open times. The time is held for ten minutes while the learner writes a topic and optional notes, then the learner confirms it. The booking is saved once, a study workspace is created with it, and the learner can download a calendar file.

**Why this priority**: Booking is the product's core loop. Without it no session, workspace, revision or review can happen.

**Independent Test**: With one mentor slot and an accepted connection, sign in as the learner, hold, confirm and reload `/booking`. One confirmed booking appears and the slot shows as booked to everyone else. Covered by `backend/tests/test_booking.py::test_real_persistence_and_calendar` and `backend/tests/e2e/browser_booking_flow.py`.

**Acceptance Scenarios**:

1. **Given** a future open slot of a mentor the learner is connected with, **When** the learner holds it, **Then** the slot is held for that learner for 10 minutes by database time and the hold expiry is shown.
2. **Given** the learner's unexpired hold, **When** the learner confirms with a topic of 3–160 characters and notes of at most 2,000 characters, **Then** exactly one confirmed booking is stored, the hold is cleared and the response returns the new workspace id.
3. **Given** a confirmed booking, **When** the learner reloads the page or the server restarts, **Then** the booking is loaded again from PostgreSQL.
4. **Given** a confirmed booking, **When** a participant downloads the calendar file, **Then** an ICS file with the session start and end is returned. No email, Meet link or external calendar sync is created.
5. **(UC-03 2a)** **Given** another learner holds or has booked the slot, **When** the learner tries to hold it, **Then** the request fails with 409 and a "choose another time" message, and the slot list refreshes.
6. **(UC-03 2b)** **Given** the slot no longer exists or has started, **When** the learner tries to hold it, **Then** the request fails with 404 "This slot is unavailable."
7. **(UC-03 2c)** **Given** the learner has no accepted connection with the slot's mentor, **When** the learner lists, holds or confirms the slot, **Then** the slot is not listed and hold/confirm fail with 404, as if the slot did not exist.
8. **(UC-03 2d)** **Given** the learner held a slot and the connection is then removed, **When** the learner confirms, **Then** confirmation fails with 404 and no booking is stored. Bookings confirmed earlier are kept.
9. **(UC-03 3a)** **Given** a topic that is blank, shorter than 3 or longer than 160 characters, or notes over 2,000 characters, **When** the learner confirms, **Then** the request fails with 422, the field error is shown and nothing is stored.
10. **(UC-03 4a)** **Given** the learner's hold has expired or the hold belongs to another learner, **When** the learner confirms, **Then** the request fails with 409 "Your hold expired or is not yours. Select the slot again."
11. **(UC-03 4b)** **Given** two confirmation requests for the same slot arrive at once, **When** both run, **Then** the row lock and the unique confirmed-booking index let one succeed and the other fails with 409.
12. **(UC-03 4c)** **Given** the API or network fails during confirmation, **When** the learner sees the error, **Then** the topic and notes stay in the form and the booking list is reloaded before a retry.

---

### User Story 2 - Participants see and cancel their own bookings (Priority: P1)

Learners and mentors see only the bookings they take part in. A learner can cancel a future booking that has not been completed. The booking stays in history as cancelled and the slot becomes bookable again.

**Why this priority**: Booking data is private and cancellation is the main correction path. Leaking or losing bookings is a release blocker.

**Independent Test**: Two learners and one mentor. Learner A books. Learner B cannot read, export or cancel A's booking. A cancels, and the slot is open again. Covered by `test_booking.py::test_ownership_and_cancellation`, `test_booking.py::test_rls_denies_cross_user_rows_directly` and `test_auth_booking_regression.py::test_confirmed_and_cancelled_booking_persist_with_slot_release`.

**Acceptance Scenarios**:

1. **(UC-03 5a)** **Given** a booking of learner A, **When** learner B requests it, its calendar file or its cancellation, **Then** B gets 404 and the row is unchanged. Row-level security hides the row even from direct SQL as B.
2. **(UC-03 5b)** **Given** the session cookie has expired, **When** the user calls any booking endpoint, **Then** the request fails with 401, and the stored booking is unchanged.
3. **(UC-03 5c)** **Given** a future confirmed booking, **When** its learner confirms the cancellation, **Then** the status becomes cancelled, the booking stays in history and the slot can be held again. Cancelling again returns the same result.
4. **(UC-03 5d)** **Given** the cancel confirmation is open, **When** the learner chooses Keep, **Then** nothing changes.
5. **(UC-03 5e)** **Given** a booking whose session has started, or whose workspace is completed, **When** the learner cancels, **Then** the request fails with 409. **Given** a mentor, **When** the mentor tries to cancel, **Then** the request fails with 403.
6. **(UC-03 6a)** **Given** a cancelled booking, **When** a participant asks for its calendar file, **Then** the request fails with 404 "Confirmed booking not found."

---

### User Story 3 - Mentor publishes availability (Priority: P2)

A mentor publishes future open times of 30 to 120 minutes (60 by default). Overlapping times are rejected. Only learners the mentor has accepted can see and book them.

**Why this priority**: Learners can only book what mentors publish, but publishing is a smaller and less risky step than booking.

**Independent Test**: As a mentor, publish a slot, then an overlapping one (409) and an adjacent one (201). Covered by `test_booking.py::test_mentor_publishes_and_overlap_rejected` and `test_auth_booking_regression.py::test_overlapping_slot_rejected_and_adjacent_slot_allowed`.

**Acceptance Scenarios**:

1. **Given** a mentor, **When** the mentor publishes a future start time with a duration of 30–120 minutes, **Then** the slot is stored and returned with its id.
2. **(UC-03 1a)** **Given** a learner, **When** the learner tries to publish a slot, **Then** the request fails with 403 and nothing is stored.
3. **(UC-03 1b)** **Given** a start time in the past, without a timezone, or overlapping the mentor's own open time, **When** the mentor publishes, **Then** the request fails with 422 (invalid time) or 409 (overlap), and the form keeps its input.

### Edge Cases

- A hold reaches its expiry while the learner is typing: expiry uses database time. The page counts down and the confirmation is rejected afterwards (scenario 1.10). The slot can then be held again by anyone connected.
- A learner re-holds a slot they already hold: the hold is renewed for another 10 minutes.
- Two learners hold the same free slot at the same moment: the row lock serialises them, so one wins and the other gets 409 (`test_concurrent_holds_have_one_winner`).
- A request comes from a foreign `Origin`: state-changing requests are rejected with 403 (`test_foreign_origin_rejected`).
- The open-times list refreshes every 10 seconds; the final checks are always in the database transaction, never only in the browser.
- No limit on how far ahead a slot can be published, and no reschedule action: a learner reschedules by cancelling and booking another time. Both are recorded as future scope in UC-03.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST let only mentors publish slots, with a future, timezone-aware start and a duration of 30–120 minutes (default 60).
- **FR-002**: The system MUST reject a slot that overlaps another open time of the same mentor (PostgreSQL exclusion constraint).
- **FR-003**: The system MUST show a learner only future slots of mentors with whom the learner has an accepted connection, plus slots the learner currently holds.
- **FR-004**: The system MUST let only learners hold a slot, for 10 minutes measured by database time, and MUST reject a hold on a slot that is booked or held by another learner.
- **FR-005**: The system MUST confirm a booking only for the learner who holds an unexpired hold and still has an accepted connection, and MUST store at most one confirmed booking per slot. It MUST refuse a time that overlaps another confirmed, unfinished session of the same learner.
- **FR-006**: The system MUST validate the topic (3–160 characters after trimming) and notes (at most 2,000 characters) before storing a booking.
- **FR-007**: The system MUST create the study workspace in the same transaction as the confirmed booking.
- **FR-008**: The system MUST restrict reading bookings to their learner and mentor with row-level security, and MUST answer other users with 404.
- **FR-009**: The system MUST let the learner cancel a future, not completed booking, keep it as cancelled and make the slot bookable again. Repeated cancellation MUST be harmless.
- **FR-010**: The system MUST provide an ICS calendar file for confirmed bookings only.
- **FR-011**: The system MUST take the user's identity and role from the session cookie, never from the request body.
- **FR-012**: The booking page MUST show loading, empty, held, conflict, expired-hold, validation and network-error states, and keep form input after an error.

### Key Entities

- **Slot**: a mentor's open time (start, end, mentor). Holds the current hold (learner, expiry).
- **Booking**: a learner's reservation of one slot, with topic, notes and status (`confirmed` or `cancelled`). At most one confirmed booking per slot.
- **Connection**: an accepted learner–mentor pair (`008-mentor-connections`). Required before holding or confirming.
- **Workspace**: the study room created with each confirmed booking (`002-learning-core`, `006-workspace-sync`).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Under concurrent confirmation of one slot by two sessions, exactly one booking is stored in 100% of test runs (`test_two_independent_connections_race_confirm_one_booking`).
- **SC-002**: 0 bookings are readable or changeable by a non-participant, through the API or direct SQL (`test_rls_denies_cross_user_rows_directly`, `test_denied_actions_leave_all_rows_unchanged`).
- **SC-003**: The real-browser rehearsal completes discovery → hold → confirm → reload with the booking still shown, on desktop and at 390 px width (`browser_booking_flow.py`).
- **SC-004**: Every denied action (role, owner, expired hold, overlap) leaves slot and booking rows unchanged (`test_role_denials_do_not_mutate_state`).

## Assumptions

- Identity comes from FG1 (`003-auth-identity`): Google sign-in through Supabase in production, demo sign-in only in local rehearsal.
- Session times are shown in Vietnam time (UTC+7); the database stores UTC.
- Payments, reminders, no-show handling and external calendar or Meet integration are out of scope for this feature.

## Executed acceptance scenarios (PA5)

These scenarios are the executed system test cases, so they show what the product does now. `scripts/test_docs.py` keeps the table up to date.

### UC-03

<!-- generated: scenarios UC-03 -->

| Case | Given | When | Then | Run 10 |
| --- | --- | --- | --- | --- |
| TC-03-01 | A connected learner; the mentor has one open time. | 1. Pick the time. 2. Enter a topic. 3. Confirm booking. 4. Reload. | 'You're booked' appears with a study-room link and a calendar file; the booking is still listed after reload. | Pass |
| TC-03-02 | A connected learner and an open time. | 1. Hold the time. 2. Compare the end of the hold with the database clock. | HTTP 200; between 9 and 10 minutes remain. | Pass |
| TC-03-03 | Learner A holds the time. | 1. Learner B lists the times. 2. Learner B holds the same time. | Listed as held without A's name; HTTP 409 "Another learner is holding this slot." | Pass |
| TC-03-04 | Two connected learners and one open time. | 1. Both hold it in the same instant; repeat for five times. | Exactly one hold succeeds each time; the other gets HTTP 409. | Pass |
| TC-03-05 | A hold whose ten minutes passed (the end time is moved back in the test database). | 1. Confirm. 2. Hold the same time again. 3. Confirm. | HTTP 409 "Your hold expired", then the booking succeeds. | Pass |
| TC-03-06 | Held times. | 1. Confirm with topics of 2, 3, 160 and 161 characters, and with spaces only. | Only 3 and 160 characters are accepted. | Pass |
| TC-03-07 | A mentor with an open time from 48 h to 49 h ahead. | 1. Publish a time one hour ago. 2. Publish 48.5 h ahead. 3. Publish exactly at the end, 49 h ahead. | HTTP 422, HTTP 409, then HTTP 201 for the adjacent time. | Pass |
| TC-03-08 | A connected learner and mentor. | 1. The learner publishes a time. 2. The mentor holds their own time. | HTTP 403 both times. | Pass |
| TC-03-09 | A mentor with an open time; the learner is not connected. | 1. List times. 2. Hold the time by its ID. 3. Open the booking page. | The time is not listed, HTTP 404, and the page shows the connect gate. | Pass |
| TC-03-10 | A confirmed booking. | 1. Cancel booking, then Yes, cancel. 2. Another connected learner holds the time. | The booking moves to History as cancelled and the other learner's hold succeeds. | Pass |
| TC-03-11 | A session that was ended before its start time. | 1. Open Sessions as the learner. | The session is in History without a Cancel booking button. | Pass |
| TC-03-12 | A booking whose start time passed (moved back in the test database). | 1. Send the cancel request. | HTTP 409 "Past sessions cannot be cancelled." | Pass |
| TC-03-13 | A booking of another learner. | 1. List bookings. 2. Cancel it. 3. Download its calendar file. | Not listed; HTTP 404 twice. | Pass |
| TC-03-14 | A confirmed booking. | 1. Download the calendar file. 2. Compare its start with the booked time. 3. Cancel and download again. | The start is the booked time in UTC; after cancelling HTTP 404. | Pass |

<!-- /generated -->
