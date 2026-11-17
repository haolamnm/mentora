# Feature specification: completed-session review screen (SCRUM-87)
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

Created 2026-11-17. Sprint 4 lane: SCRUM-87 (S4-35), FG7, UC-08. Delivery contract narrows this task to the **review UI only**; the progress screen moved to SCRUM-110 (Dat). The backend review/reputation service already exists on `main` (`backend/mentora/features/reviews/`, migration `009_reviews_progress.sql`).

## Story and acceptance
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

A learner who attended a completed session opens the review screen, rates clarity, patience and punctuality from 1 to 5, optionally writes a comment of at most 2000 characters, and submits exactly one review for that session. The screen then shows the mentor's real reputation aggregate and removes the session from the eligible list.

- Only learners reach the form; mentors and administrators get a safe panel and no private rows.
- Eligible sessions come from `GET /api/reviews/eligible`; an empty list is a real empty state, not sample data.
- Submission posts to `POST /api/bookings/{booking_id}/reviews`. Success persists once and is visible after a reload.
- Duplicate (`409 review_exists`), cancelled (`409 session_cancelled`), not completed (`409 session_not_completed`) and foreign (`404 booking_not_found`) outcomes are shown from the server message and refresh the eligible list.
- Ratings are bounded 1–5 and the comment to 2000 characters, validated in the browser and again by the server.
- The aggregate panel shows `review_count`, clarity, patience, punctuality and overall from `GET /api/mentors/{mentor_id}/reputation`, explicitly labelled as stored-review averages, not mastery proof.
- Anonymous calls redirect to sign-in; an expired session does the same with the expired reason.

## Contracts and boundaries
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

The browser never decides eligibility, identity or the aggregate. `EligibleReview` gains `mentor_id` (additive) so the screen can request the aggregate for the reviewed mentor without matching names. Routes stay thin, the service keeps authorization and the transaction, and the repository keeps parameterized SQL. No migration or schema change is needed.

## Out of scope
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

- Progress screen, counts and topic history (SCRUM-110).
- Review editing or deletion: the service has no agreed edit policy, so the UI only reports the duplicate conflict.
- Badges, Koban points or any reward invented from ratings.
- Sample/fixture endorsements on discovery cards.
