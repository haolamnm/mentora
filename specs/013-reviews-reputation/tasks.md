# Tasks: Session reviews and mentor reputation (FG7, UC-08)
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

**Input**: `specs/013-reviews-reputation/spec.md`, `plan.md`

> Retro-specified on 2026-11-28: ticked tasks are done in merged code.

## Format: `[ID] [P?] [Story] Description`

## Phase 1: Foundational

- [x] T001 `reviews` table, RLS policies and `mentor_reputation` in `backend/migrations/009_reviews_progress.sql`
- [x] T002 [P] Contracts `ReviewInput`, `ReviewRecord`, `EligibleReview`, `Reputation` in `backend/mentora/features/reviews/models.py`
- [x] T003 [P] Typed client in `frontend/src/lib/review-api.ts`

## Phase 2: User Story 1 - Learner reviews a completed session (P1)

- [x] T004 [P] [US1] Eligibility, role and bounds tests in `backend/tests/test_reviews_progress.py`
- [x] T005 [US1] `ReviewService.create` and `POST /api/bookings/{id}/reviews`
- [x] T006 [US1] Rating form in `frontend/src/app/reviews/page.tsx`

## Phase 3: User Story 2 - Sessions that can be reviewed (P2)

- [x] T007 [US2] `eligible` query and `GET /api/reviews/eligible`
- [x] T008 [US2] Eligible list and "not eligible" notice in `frontend/src/app/reviews/page.tsx`

## Phase 4: User Story 3 - Mentor reputation (P2)

- [x] T009 [US3] `GET /api/mentors/{id}/reputation`
- [x] T010 [US3] Reputation on `frontend/src/app/mentors/[id]/page.tsx` and the mentor's `/reviews` view
- [x] T011 Browser journey in `backend/tests/e2e/browser_reviews_progress.py`

## Phase 5: Future scope

- [ ] T012 Reward points (Koban) and moderation of abusive reviews (UC-08 3c): not built
