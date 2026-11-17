# S4-35 evidence: completed-session review UI (FG7, UC-08)
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

Date: 2026-11-17 Asia/Ho_Chi_Minh. Branch: `feat/scrum-87-review-ui`, based on `origin/main` `656176d`. Scope per the current delivery contract: **review UI only**; progress UI is SCRUM-110 (Dat) and is not implemented here. Backend review/reputation service and migration `009_reviews_progress.sql` were already on `main`.

## What changed
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

- `frontend/src/lib/reviews-api.ts` — typed `listEligibleReviews`, `createReview`, `getReputation`, rating field metadata and the 2000-character comment bound.
- `frontend/src/app/reviews/page.tsx` — learner-only screen:
  - three separate 1–5 rating groups (clarity, patience, punctuality) with accessible buttons;
  - comment field with live character count and client-side bound; server 422 still surfaces;
  - submit once, then remove the session from the eligible list and refresh the real aggregate;
  - server-driven recovery for `review_exists`, `session_cancelled`, `session_not_completed` and `booking_not_found` (message plus eligible refresh);
  - empty state and a safe panel for mentors/administrators;
  - anonymous or expired sessions redirect to sign-in.
- `frontend/src/components/Navbar.tsx` — adds the `/reviews` connected link.
- `frontend/src/app/learn/page.tsx` + CSS — after completion a learner sees “Leave a review →”.
- `backend/mentora/features/reviews/{models,repository}.py` — additive `mentor_id` on `EligibleReview` so the screen can request the aggregate without matching names.
- `backend/tests/test_reviews_progress.py` — asserts the eligible row carries `mentor_id`.
- `backend/tests/e2e/browser_reviews.py` — real-browser journey.
- `backend/tests/e2e/run_learning_rehearsal.py` — includes `reviews` in the isolated truncate so repeated rehearsal runs start clean.

## Executed checks
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

```bash
cd backend && uv run ruff check . && uv run ruff format --check .
cd backend && uv run pytest -q
cd frontend && npm run lint
cd frontend && npm run build
uv run --project backend python backend/tests/e2e/browser_reviews.py
```

Actual results:

```text
All checks passed!
75 files already formatted
161 passed, 7 skipped, 1 warning in 70.13s
```

- The 7 skips are the S4-30 resource cases (no resource API/schema); none belongs to this task.
- `npm run lint`: passed; `npm run build`: passed (Next.js 16.4.1, `/reviews` route emitted). `bun` is not installed on this machine, so npm ran the same package scripts; this is disclosed rather than claimed as `bun`.
- Browser: `PASS: learner completes a session, submits 5/4/3 with a comment once, sees the real 4.00 aggregate and empty state, survives reload, and mentor/outsider accounts cannot review.`
- Environment: FastAPI on `127.0.0.1:8039` from `run_learning_rehearsal.py` (disposable `mentora_s4_browser_test`), Next.js production build on `127.0.0.1:3039`, Chromium via Playwright. The rehearsal provider is the deterministic test adapter; this screen makes no AI call and no live Gemini request was run.

## Persisted database evidence
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

```text
mentor_id  | clarity | patience | punctuality | comment (prefix)                          | created_at
mentor-hao |       5 |        4 |           3 | The rotation diagrams made the double-ro… | 2026-11-17 16:09:14Z

mentor_reputation('mentor-hao')
{"clarity": 5.00, "overall": 4.00, "patience": 4.00, "punctuality": 3.00, "review_count": 1}
```

Screenshots: `/tmp/mentora-review-evidence/review-form.png`, `review-saved.png`, `review-mobile.png` (temporary; not committed).

## Limits kept explicit
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

- Progress counts, hours and topic history are out of scope (SCRUM-110).
- No review edit/delete: the service has no agreed edit policy; a duplicate is reported as a conflict and the session is removed from the eligible list.
- No badges, Koban points or fixture endorsements are derived from ratings.
- Human peer approval by a different teammate remains required; this is not Done from CI or branch existence alone.
