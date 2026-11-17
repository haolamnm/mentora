# Plan: completed-session review screen (SCRUM-87)
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

## Approach
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

1. Add `mentor_id` to the eligible-review response (model + repository SELECT) so the UI can fetch the real aggregate. Additive only.
2. Add `frontend/src/lib/reviews-api.ts` with typed `listEligibleReviews`, `createReview` and `getReputation` calls through `api()`.
3. Add `frontend/src/app/reviews/page.tsx`:
   - session gate via `loadSession`/`loginHref`, learner-only safe panel;
   - eligible list with an honest empty state;
   - rating groups (clarity, patience, punctuality), comment with a 2000-character counter and validation;
   - submit with server-error recovery (`ApiError.code`), eligible refresh and aggregate refresh;
   - aggregate panel for the selected mentor.
4. Link `/reviews` from the connected navbar and from the completed-workspace state on `/learn`.
5. Tests: extend `backend/tests/test_reviews_progress.py` for `mentor_id`; add `backend/tests/e2e/browser_reviews.py` for the real UI journey; record evidence under `docs/test/evidence/S4-35/`.

## Files
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

| Layer | Path |
| --- | --- |
| Backend contract | `backend/mentora/features/reviews/models.py`, `repository.py` |
| Frontend client | `frontend/src/lib/reviews-api.ts` |
| Screen | `frontend/src/app/reviews/page.tsx` |
| Navigation | `frontend/src/components/Navbar.tsx`, `frontend/src/app/learn/page.tsx` |
| Tests | `backend/tests/test_reviews_progress.py`, `backend/tests/e2e/browser_reviews.py` |
| Evidence | `docs/test/evidence/S4-35/README.md` |

## Risks
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

- `Navbar.tsx` and `learn/page.tsx` are shared files; changes are additive links, not refactors.
- The eligible response grows by one field; no consumer removes or renames a field.
- Browser acceptance must use the isolated rehearsal DB and the deterministic test provider; no live Gemini call.
