# Tasks: Session booking and availability (FG3, UC-03)
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

**Input**: `specs/001-session-booking/spec.md`, `plan.md`

**Prerequisites**: FG1 sign-in (`003-auth-identity`), connections (`008-mentor-connections`)

> Retro-specified on 2026-11-28: the PA3 task list (10 coarse items) is in Git history. Ticked tasks are done in merged code; each names the file that proves it.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can run in parallel (different files, no dependencies)
- **[Story]**: US1 hold and confirm, US2 view and cancel, US3 publish availability

## Phase 1: Setup

- [x] T001 Local PostgreSQL 17 service for development and tests in `compose.yaml`
- [x] T002 [P] FastAPI app wiring of the booking router in `backend/mentora/main.py`

## Phase 2: Foundational

- [x] T003 `slots` and `bookings` tables, overlap exclusion constraint, `one_booking_per_slot` index and `booking_participants` RLS policy in `backend/migrations/001_baseline.sql`
- [x] T004 Session-cookie identity and `require_role` in `backend/mentora/core/security.py`
- [x] T005 [P] Typed API client in `frontend/src/lib/booking-api.ts` through `frontend/src/lib/api.ts`

## Phase 3: User Story 1 - Learner holds and confirms a session (P1)

**Goal**: one confirmed booking per slot, with workspace and calendar file.

**Independent Test**: `backend/tests/test_booking.py::test_real_persistence_and_calendar`

### Tests for User Story 1

- [x] T006 [P] [US1] Hold privacy and expiry tests in `backend/tests/test_booking.py` (`test_foreign_hold_is_private_and_protected`, `test_expired_hold_cannot_confirm_and_can_be_reclaimed`)
- [x] T007 [P] [US1] Concurrency tests in `backend/tests/test_booking.py` and `backend/tests/test_auth_booking_regression.py` (one winner for hold and for confirm)
- [x] T008 [P] [US1] Validation tests for topic and notes in `backend/tests/test_booking.py::test_invalid_topic_rejected`
- [x] T009 [P] [US1] Connection-gate tests in `backend/tests/test_connections.py::test_booking_gate_enforcement_and_rls`

### Implementation for User Story 1

- [x] T010 [US1] `BookingInput` validation in `backend/mentora/features/booking/models.py`
- [x] T011 [US1] `hold_slot` and `confirm_booking` with row locks and the connection gate in `backend/mentora/features/booking/service.py`
- [x] T012 [US1] Workspace creation in the confirmation transaction (`LearningRepository.ensure_workspace`)
- [x] T013 [US1] ICS export `calendar_file` and route `GET /api/bookings/{id}/calendar`
- [x] T014 [US1] Booking page: open times, hold countdown, brief form, conflict and expired-hold states, 10-second refresh in `frontend/src/app/booking/page.tsx`
- [x] T015 [US1] Browser rehearsal in `backend/tests/e2e/browser_booking_flow.py`

## Phase 4: User Story 2 - Participants see and cancel their own bookings (P1)

**Independent Test**: `backend/tests/test_booking.py::test_ownership_and_cancellation`

- [x] T016 [P] [US2] Isolation tests through the API and direct SQL in `backend/tests/test_booking.py::test_rls_denies_cross_user_rows_directly`
- [x] T017 [P] [US2] Denied actions leave rows unchanged in `backend/tests/test_auth_booking_regression.py`
- [x] T018 [US2] `list_bookings` and `cancel_booking` (future, not completed, learner only) in `backend/mentora/features/booking/service.py`
- [x] T019 [US2] Booking history with Cancel / Keep confirmation in `frontend/src/app/booking/page.tsx`

## Phase 5: User Story 3 - Mentor publishes availability (P2)

**Independent Test**: `backend/tests/test_booking.py::test_mentor_publishes_and_overlap_rejected`

- [x] T020 [P] [US3] Overlap and adjacency tests in `backend/tests/test_auth_booking_regression.py::test_overlapping_slot_rejected_and_adjacent_slot_allowed`
- [x] T021 [US3] `SlotInput` (future, timezone, 30–120 minutes) and `publish_slot` in `backend/mentora/features/booking/`
- [x] T022 [US3] Mentor open-times form and week grid in `frontend/src/app/booking/page.tsx`

## Phase 6: Polish

- [x] T023 Narrated PA3 demo video: https://youtu.be/tdtqLa71HCs
- [ ] T024 Reschedule as one action, a maximum booking horizon, reminders and no-show handling: future scope recorded in UC-03, not built

## Dependencies

Phase 2 blocks all stories. US1 and US3 share the slot table but can be built in parallel. US2 needs a confirmed booking from US1.

## PA5 (2026-12-24)

- [x] P5-1 Offer no cancellation for a completed session (BUG-05)
- [x] P5-2 Random sequences of actions against the database (`test_properties.py`); 50 learners at once (NT-04)
- [x] P5-3 Alternative flows of UC-03 executed as system tests
