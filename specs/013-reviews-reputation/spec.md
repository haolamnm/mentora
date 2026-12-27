# Feature Specification: Session reviews and mentor reputation (FG7, UC-08)
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

**Feature Branch**: `chore/s4-39-reviews-progress`, `feat/scrum-85-reviews-progress`

**Created**: 2026-11-28

**Status**: Implemented (backend and acceptance tests PR #88, screens PR #90)

**Input**: UC-08 "Rate and review mentor" in `docs/requirements/use_cases.md`.

> Retro-specified on 2026-11-28 from merged code. The backend (`backend/mentora/features/reviews/`, `backend/migrations/009_reviews_progress.sql`) and the screens (`frontend/src/app/reviews/`) were built without a Spec Kit folder, so this spec describes them after the fact. It is not part of the two functional groups graded in PA4.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Learner reviews a completed session (Priority: P1)

After a study session is completed, its learner rates the mentor from 1 to 5 on clarity, patience and punctuality, optionally adds a comment, and submits once.

**Why this priority**: Ratings are the only quality signal other learners see before connecting with a mentor.

**Independent Test**: Complete a booked session, review it, then review it again (409). Covered by `backend/tests/test_reviews_progress.py::test_learner_reviews_completed_session_and_reputation_updates`.

**Acceptance Scenarios**:

1. **Given** a confirmed booking whose workspace is completed, **When** its learner submits three ratings of 1–5 and a comment of at most 2,000 characters, **Then** the review is stored (201).
2. **Given** a session that is not completed, **When** the learner reviews it, **Then** the request fails with 409 `session_not_completed`.
3. **Given** a cancelled booking, **When** the learner reviews it, **Then** the request fails with 409 `session_cancelled`.
4. **Given** a session that already has a review, **When** the learner reviews again, **Then** the request fails with 409 `review_exists`.
5. **Given** a mentor or an administrator, **When** they try to review, **Then** the request fails with 403 `learner_required`.
6. **Given** another learner's booking, **When** a learner reviews it, **Then** the request fails with 404 `booking_not_found`.
7. **Given** a rating outside 1–5, a missing rating or an unknown field, **When** the learner submits, **Then** the request fails with 422.

---

### User Story 2 - Learner sees which sessions can be reviewed (Priority: P2)

`/reviews` lists the learner's completed, confirmed sessions that have no review yet.

**Why this priority**: It is the entry point to US1, but a learner can also reach a review from the session wrap-up.

**Independent Test**: `test_reviews_progress.py::test_eligible_list_is_private_and_clears_after_review`

**Acceptance Scenarios**:

1. **Given** two completed sessions, one already reviewed, **When** the learner opens the list, **Then** only the unreviewed one is shown.
2. **Given** another learner, **When** they open their own list, **Then** none of the first learner's sessions appear.

---

### User Story 3 - Anyone signed in sees a mentor's reputation (Priority: P2)

A mentor profile and the mentor's own `/reviews` page show the review count and the average of each criterion, plus an overall average. Individual reviews of other learners are not exposed.

**Why this priority**: Reputation helps learners choose a mentor, but it needs reviews to exist first.

**Independent Test**: `test_learner_reviews_completed_session_and_reputation_updates` checks the averages after a review.

**Acceptance Scenarios**:

1. **Given** a mentor with reviews, **When** a signed-in user requests the reputation, **Then** the count and the averages rounded to two decimals are returned.
2. **Given** a mentor with no reviews, **When** the reputation is requested, **Then** the count is 0, the averages are 0, and the screen says "No reviews yet".

### Edge Cases

- Two submissions for the same session at once: the booking row is locked and `booking_id` is unique, so only one review is stored.
- Row-level security allows inserting a review only for the learner's own confirmed and completed booking, even if the service check were bypassed.
- Reputation is computed by a `SECURITY DEFINER` function, so averages include all reviews without letting a user read other learners' rows.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST accept a review only from the booking's learner, for a confirmed booking whose workspace is completed.
- **FR-002**: The system MUST store at most one review per booking.
- **FR-003**: The system MUST require clarity, patience and punctuality ratings of 1–5, and a comment of at most 2,000 characters.
- **FR-004**: The system MUST limit reading individual reviews to their learner and mentor (RLS).
- **FR-005**: The system MUST expose per-mentor aggregates: review count, the average of each criterion and the overall average.

### Key Entities

- **Review**: booking, learner, mentor, three ratings, comment, creation time. Table `reviews`.
- **Reputation**: derived per mentor by `mentor_reputation(mentor)`; not stored.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 0 reviews are stored for incomplete, cancelled or foreign sessions in the test suite (`test_review_requires_completed_session_and_learner_role`).
- **SC-002**: Every out-of-range rating or overlong comment is rejected (`test_review_ratings_and_comment_are_bounded`).
- **SC-003**: The reputation average matches the stored ratings after each review.

## Assumptions

- Reward points ("Koban") and moderation of abusive reviews, which UC-08 mentions, are future scope and are not built.
- Reviews cannot be edited or deleted after submission.

## Executed acceptance scenarios (PA5)

These scenarios are the executed system test cases, so they show what the product does now. `scripts/test_docs.py` keeps the table up to date.

### UC-08

<!-- generated: scenarios UC-08 -->

| Case | Given | When | Then | Run 10 |
| --- | --- | --- | --- | --- |
| TC-08-01 | A completed session. | 1. Rate this session. 2. Choose 5, 4, 3. 3. Comment and submit. 4. Read the mentor's averages. | The review is saved and the averages are 5, 4 and 3, overall 4. | Pass |
| TC-08-02 | A reviewed session. | 1. Review it again. | HTTP 409 "This session already has a review." | Pass |
| TC-08-03 | A completed session. | 1. Send the review twice in the same instant. | One review is saved; the other request gets HTTP 409. | Pass |
| TC-08-04 | A completed session. | 1. Send ratings 0 and 6. 2. Leave one rating out. | HTTP 422 each time. | Pass |
| TC-08-05 | A completed session. | 1. Send a comment of 2,001 characters. 2. Send 2,000. | HTTP 422, then HTTP 201. | Pass |
| TC-08-06 | A confirmed booking. | 1. Send a review. | HTTP 409 "Complete the study session before leaving a review." | Pass |
| TC-08-07 | A cancelled booking. | 1. Send a review. | HTTP 409 "A cancelled session cannot be reviewed." | Pass |
| TC-08-08 | A completed session. | 1. The mentor sends a review. | HTTP 403 "Only learners can review a session." | Pass |
| TC-08-09 | A completed session of someone else. | 1. Send a review. 2. List sessions waiting for a review. | HTTP 404; the list is empty. | Pass |
| TC-08-10 | One mentor, two learners with completed sessions. | 1. One rates 5, 5, 5. 2. The other rates 2, 2, 2. | Two reviews with an overall average of 3.5. | Pass |

<!-- /generated -->
