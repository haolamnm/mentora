# Tasks: Study feed
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

**Input**: `specs/011-social-feed/spec.md`, `plan.md`, `contracts/feed-api.md`

**Status**: Implemented. All tasks are done; the screens and the backend are wired end to end.

## Format: `[ID] [P?] [Story] Description`

## Phase 1: Screens (done)

- [x] T001 [US5] Three-column feed shell with the viewer card and mentor suggestions from `GET /api/mentors` in `frontend/src/app/feed/page.tsx`
- [x] T002 [P] [US2] Composer with the privacy warning in `frontend/src/components/feed/Composer.tsx`
- [x] T003 [P] [US1] Post card in `frontend/src/components/feed/PostCard.tsx`
- [x] T004 [US1] Unavailable state instead of sample posts when the API is missing (PR #122)
- [x] T005 [US4] Mentor profile page with stored data (`004-mentor-profile`)

## Phase 2: Backend (done)

- [x] T006 [US1] Migration for posts, replies and helpful marks, with RLS (`backend/migrations/013_feed.sql`)
- [x] T007 [US1] `features/feed/` repository, service and `GET /api/feed`
- [x] T008 [US2] Create and delete posts with role-based kinds and length limits
- [x] T009 [US3] Helpful toggle and replies
- [x] T010 API tests for limits, author-only delete and RLS (`backend/tests/test_feed.py`)

## Phase 3: Defects found in PA5 (done)

- [x] T011 [US1] "Show older posts" uses `next_before`; before this the screen stopped at 20 posts (BUG-10, TC-15-06) in `frontend/src/app/feed/page.tsx`
- [x] T012 [US1] Posts and replies of suspended people are hidden (`specs/015-account-suspension/`)

## PA5 (2026-12-24)

- [x] P5-1 Show older posts (BUG-10)
- [x] P5-2 Alternative flows of UC-15 executed as system tests
