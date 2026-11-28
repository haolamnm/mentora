# Tasks: Mentor connections before booking (FG2/FG3, SCRUM-107)
Performed: Le Nguyen Anh Tri (AI-assisted) | Reviewed: Nguyen Minh Duc | Edited: Lam Chi Hao (AI-assisted)

**Input**: `specs/008-mentor-connections/spec.md`, `plan.md`, `contracts/connections-api.md`

**Prerequisites**: `001-session-booking`, `009-connected-discovery-auth-ui`

## Format: `[ID] [P?] [Story] Description`

- **[Story]**: US1 ask, US2 decide, US3 booking gate, US4 learner overview

## Phase 1: Setup

- [x] T001 API contract v1: endpoints, error codes, table and RLS, booking gate, acceptance tests in `contracts/connections-api.md` (PR #106)

## Phase 2: Foundational

- [x] T002 `connections` table, live-pair unique index and participant RLS policies in `backend/migrations/010_connections.sql`
- [x] T003 [P] Repository with pair lock in `backend/mentora/features/connections/repository.py`
- [x] T004 [P] Typed client in `frontend/src/lib/connection-api.ts` and `frontend/src/lib/use-connections.ts` calling `/api/connections`
- [x] T005 Remove the duplicate hosted policies with `backend/migrations/012_connections_reconcile.sql` and its test in `backend/tests/test_prod_schema_compat.py` (PR #122)

## Phase 3: User Story 1 - Learner asks to connect (P1)

- [x] T006 [P] [US1] Idempotency, role, validation and concurrency tests in `backend/tests/test_connections.py`
- [x] T007 [US1] `request_connection` in `backend/mentora/features/connections/service.py`, `POST /api/connections`
- [x] T008 [US1] Ask to connect from `/discover` (right swipe, → key, button) and the "Your requests" pile in `frontend/src/components/discovery/RequestsPile.tsx`
- [x] T009 [US1] Shared `ConnectAction` (ask, waiting, book) on discover, profile and booking in `frontend/src/components/connections/ConnectAction.tsx`

## Phase 4: User Story 2 - Mentor accepts or declines (P1)

- [x] T010 [P] [US2] Permission and re-ask tests in `test_connections.py::test_accept_decline_permissions_and_reask_replaces_declined`
- [x] T011 [US2] `respond_connection` and `delete_connection`; `POST /accept`, `POST /decline`, `DELETE /api/connections/{id}`
- [x] T012 [US2] Mentor inbox and "Your learners" in `frontend/src/app/connections/page.tsx`

## Phase 5: User Story 3 - Booking only when connected (P1)

- [x] T013 [P] [US3] Gate test in `test_connections.py::test_booking_gate_enforcement_and_rls`
- [x] T014 [US3] Gate in `slots_for`, `hold_slot` and `confirm_booking` in `backend/mentora/features/booking/`
- [x] T015 [US3] Connect panel on `/booking?mentor=X` in `frontend/src/app/booking/page.tsx`
- [x] T016 [US3] Browser journey in `backend/tests/e2e/browser_connections.py`

## Phase 6: User Story 4 - Learner overview (P3)

- [x] T017 [US4] Scoping and delete-rule tests in `test_connections.py::test_list_scoping_persistence_and_delete_rules`
- [x] T018 [US4] Learner list with Book, Withdraw and Find another mentor in `frontend/src/app/connections/page.tsx`

## Phase 7: Polish

- [ ] T019 Notifications for new requests, request expiry and blocking or reporting a user: out of scope (spec Assumptions), not built

## Dependencies

T002 blocks all stories. US3 needs US2 (an accepted connection) to be demonstrated end to end.
