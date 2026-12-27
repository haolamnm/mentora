# Feature Specification: Study progress (FG8, UC-09)
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

**Feature Branch**: `chore/s4-39-reviews-progress`, `feat/scrum-85-reviews-progress`

**Created**: 2026-11-28

**Status**: Implemented (backend and acceptance tests PR #88, screen PR #90)

**Input**: UC-09 "Track study progress" in `docs/requirements/use_cases.md`.

> Retro-specified on 2026-11-28 from merged code (`backend/mentora/features/progress/`, `frontend/src/app/progress/`). It is not part of the two functional groups graded in PA4.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - See my study totals (Priority: P1)

A signed-in learner or mentor opens `/progress` and sees their completed sessions, study hours, the topics studied and the number of revision assets. Only their own stored sessions count.

**Why this priority**: It is the only screen that shows a learner what they have done over time.

**Independent Test**: Complete one session and cancel another. `/api/progress` counts only the completed one. Covered by `backend/tests/test_reviews_progress.py::test_progress_counts_completed_sessions_and_excludes_cancelled`.

**Acceptance Scenarios**:

1. **Given** confirmed bookings whose workspaces are completed, **When** the user requests progress, **Then** the number of sessions, the sum of their scheduled durations in hours (two decimals) and the sorted distinct topics are returned.
2. **Given** a cancelled booking or a session that is not completed, **When** progress is requested, **Then** it is not counted.
3. **Given** revision assets generated for the user's completed sessions, **When** progress is requested, **Then** their count is returned.
4. **Given** no session cookie, **When** progress is requested, **Then** the request fails with 401 (`test_progress_requires_authentication`).
5. **Given** a user with no completed sessions, **When** they open `/progress`, **Then** the totals are 0 and the page shows an empty state, not invented figures.

### Edge Cases

- A mentor sees the totals of sessions they taught; a learner sees sessions they attended. Both come from the same query on the user's own bookings, under RLS.
- Hours come from the scheduled slot length, not measured attendance.
- The response states its scope: "own stored sessions only; confidence is not a mastery proof".

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST count only confirmed bookings whose workspace is completed, where the user is the learner or the mentor.
- **FR-002**: The system MUST return completed sessions, study hours, distinct topics and revision-asset count for the signed-in user only.
- **FR-003**: The system MUST NOT present mastery or grades; it reports activity only.

### Key Entities

- **Progress summary**: derived per request from bookings, slots, workspaces and revision assets; nothing is stored.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Cancelled and incomplete sessions add 0 to the totals in the test suite.
- **SC-002**: A user's totals never include another user's sessions (query bound to the user id under RLS).

## Assumptions

- All-time totals only. Choosing a period (week, month), charts, data export and reminders are future scope and are not built.

## Executed acceptance scenarios (PA5)

These scenarios are the executed system test cases, so they show what the product does now. `scripts/test_docs.py` keeps the table up to date.

### UC-09

<!-- generated: scenarios UC-09 -->

| Case | Given | When | Then | Run 10 |
| --- | --- | --- | --- | --- |
| TC-09-01 | One completed session of one hour and one that is only booked. | 1. Read the learner's and the mentor's progress. | Both show 1 session, 1 hour and 1 topic. | Pass |
| TC-09-02 | A new learner. | 1. Open Progress. | 'Nothing completed yet' with a link to find a mentor. | Pass |
| TC-09-03 | Another learner has a completed session. | 1. Read a new learner's progress. | 0 sessions and no topics. | Pass |

<!-- /generated -->
