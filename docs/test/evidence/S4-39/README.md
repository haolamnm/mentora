# S4-39 evidence: review and progress journeys (partial), resources/UI blocked
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

Date: 2026-11-17 Asia/Ho_Chi_Minh. Branch: `chore/s4-39-reviews-progress` (`origin/main` `ea19dc3` plus the S4-39 review/progress work). Environment: local PostgreSQL 17 Docker, FastAPI on `127.0.0.1:8039` using the disposable `mentora_s4_browser_test`, Next.js production build on `127.0.0.1:3039`, Chromium via Playwright.

## Status

| Area | Status | Evidence |
| --- | --- | --- |
| Review after completed session | PASS (API, browser context) | `review-progress.png`, `probe.json` |
| Reputation aggregate | PASS | clarity 5, patience 4, punctuality 3, overall 4, count 1 |
| Progress aggregation | PASS | 1 completed session, 1.0 study hour, private to learner |
| Duplicate/outsider review denial | PASS | duplicate 409, outsider 404 |
| Persistence after reload | PASS | progress/reputation re-fetched after reload |
| Resource sharing API | BLOCKED | no `/api/resources` |
| Administrator credential API | PASS (denial path) | `/api/admin/credentials` exists; non-admin 403 covered by S4-20 |
| UI pages for reviews/progress/admin | BLOCKED | `/reviews`, `/progress`, `/admin` still 404 |
| Resource moderation/catalogue | BLOCKED | no implementation |

This is **not** a complete S4-39 pass. It is the review/progress half of the journey plus explicit blockers for the rest.

## Local-only dependency code

The user asked to use S4-35/S4-28/S4-38 locally without pushing separate task branches. The code therefore lives only on this S4-39 branch:

- `backend/migrations/009_reviews_progress.sql` — reviews, RLS, reputation aggregate function. Renumbered from 006 because 003–008 landed on main first; idempotent and additive.
- `backend/mentora/features/reviews/` — eligible-review service, reputation endpoint, models.
- `backend/mentora/features/progress/` — progress summary endpoint.
- `backend/mentora/main.py` — composition wiring.
- `backend/tests/test_reviews_progress.py` — six API tests for S4-35/S4-28/S4-38 behaviour.

These are unblock scaffolding for acceptance, not a claim that SCRUM-87/80/90 are Done.

## Executed checks

```bash
cd backend && uv run pytest -q
cd backend && uv run ruff check . && uv run ruff format --check .
uv run --project backend python backend/tests/e2e/browser_full_app.py
```

Actual results:

```text
135 passed, 1 warning in 49.94s
All checks passed!
69 files already formatted
```

Browser output:

```text
BLOCKED: missing browser journeys
Missing backend: resources
Missing UI pages: resources, reviews, progress, admin
REVIEW/PROGRESS API PASS: {"booking_id": "5e63dc35-740d-41e7-9675-7e0fdcdc8261", "review_created": 201, "duplicate_review": 409, "reputation": {"mentor_id": "mentor-hao", "review_count": 1, "clarity": 5, "patience": 4, "punctuality": 3, "overall": 4}, "progress": {"role": "learner", "completed_sessions": 1, "study_hours": 1, "topics": ["S4-39 review and progress"], "revision_assets": 0, "scope": "own stored sessions only; confidence is not a mastery proof"}, "outsider_review": 404, "persisted_after_reload": true}
API present: {"resources": false, "reviews": true, "progress": true, "admin": true}
Page status: {"resources": 404, "reviews": 404, "progress": 404, "admin": 404}
exit=2
```

## Decisions and limitations

- One review per completed session; a second review is 409. There is no edit policy yet; the task requires an agreed decision before adding edits.
- Reputation averages are derived from stored reviews; badge/Koban rules are not invented.
- Progress counts only confirmed bookings with a completed workspace; cancelled sessions are excluded.
- Review/progress are exercised through the real browser cookie/HTTP boundary, not through the missing UI screens.
- The resource API/moderation and the reviews/progress/admin UI screens remain blocked by S4-26/S4-27/S4-36; no prototype is counted as evidence. The admin credential API exists and its denial path is covered by S4-20.
- Human PR approval remains required. SCRUM-91 stays partial/blocked, not Done.
