# Tasks: completed-session review screen (SCRUM-87)
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

| Task | Status | Evidence |
| --- | --- | --- |
| Add `mentor_id` to `EligibleReview` and the eligible SELECT | [x] | `backend/mentora/features/reviews/{models,repository}.py` |
| Add typed review client | [x] | `frontend/src/lib/reviews-api.ts` |
| Build learner-only `/reviews` screen with ratings, comment bounds, duplicate/ineligible recovery and aggregate refresh | [x] | `frontend/src/app/reviews/page.tsx` |
| Link the screen from connected navigation and the completed workspace | [x] | `Navbar.tsx`, `learn/page.tsx` |
| Extend backend contract test | [x] | `backend/tests/test_reviews_progress.py` |
| Browser acceptance against the isolated rehearsal stack | [x] | `backend/tests/e2e/browser_reviews.py`, `docs/test/evidence/S4-35/README.md` |
| Run Ruff, pytest, lint, build and record real output | [x] | evidence README |
| Human peer review | [ ] | reviewer Hao Lam; not Done from CI alone |
