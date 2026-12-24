# Feature specification: connected sign-in, onboarding and discovery screens
Performed: Le Nguyen Anh Tri (AI-assisted) | Reviewed: Nguyen Minh Duc | Edited: Lam Chi Hao (AI-assisted)

Created 2026-11-15, revised 2026-11-28 to match merged code (connections #119, stored profile fields #122). Status: implemented. Tri lane, Sprint 4 Day 1: S4-03 / SCRUM-55 (UC-01, FG1) and S4-04 / SCRUM-56 (UC-02, UC-06, FG2). Parent SCRUM-50. Builds on Hao's learning core (`specs/002-learning-core/`, `docs/pa4-implementation/api-contracts.md`) and does not change server identity, ranking or booking rules.

## User stories and acceptance

**US1 — Sign in and return (S4-03).** A signed-out student who opens a protected screen is sent to `/login?next=<path>` and comes back to that exact path after signing in. Google sign-in is offered only when the server reports it is configured; otherwise the page says so. Local demo accounts appear only when the server runs in explicit demo mode and are labelled synthetic.
- An expired or invalid session lands on `/login?reason=expired` with an explanation.
- Google sign-in errors return to `/login?error=<code>`. The page has specific messages for `access_denied`, `oauth_failed`, `oauth_unavailable` and `suspended`; every other code (for example the backend's `invalid_state`, `provider_unavailable`, `account_exists`) shows the general `oauth_failed` message. The Supabase callback page (`/auth/callback`) always reports a failure as `oauth_failed`.
- Signing out clears the session and returns to `/login`.
- Return targets accept same-site paths only (no open redirect).

**US2 — First-sign-in onboarding (S4-03).** An account the server marks `status: "pending"` is sent to `/onboarding` before any other screen.
- Only **Learn** and **Mentor** are offered; administrator can never be self-selected, and the server must reject it independently.
- Display name (1–80), school level (high school / university) are required; mentors also give at least one course (≤20, ≤100 chars each), optional subjects and biography (≤2,000), and choose whether to publish their profile.
- Validation errors are announced next to each field and focus moves to the first invalid field.
- On success the user returns to `next` (or the role home). Mentor details are saved through `PUT /api/mentors/me/profile`.

**US3 — Discover mentors from stored data (S4-04).** Anyone can use Mentora, not only students of a particular course (`docs/management/project_proposal.md` §3.2, `docs/analysis-and-design/ui_design.md` Screen 2). A signed-in user writes what they are stuck on in their own words; subject, course code and level are optional details. Mentora deals matching mentors one at a time, best fit first, as a deck: Skip, or Ask to connect (`008-mentor-connections`); Book appears once the mentor has accepted. Results come only from `GET /api/mentors`; no mentor data is hard-coded.
- Filters are kept in the URL, so refresh or a shared link re-runs the same query.
- Each result shows stored bio, courses, level, open-slot count and relevance points, labelled as profile relevance, not a success probability or verified qualification.
- Each card explains why the mentor is suggested: words shared with the learner's need (also highlighted in the bio), the optional course, and open times, each with its points; plus credential status.
- The deck works by buttons, by keyboard (← skip, → ask to connect) and by dragging the card left or right. Requests are listed beside the deck in "Your requests", loaded from `GET /api/connections`.
- Each card opens with why the mentor fits this learner (verdict plus reasons from the returned match data), then helps the learner judge trust: photo or initials (never a stock face), headline, grade-check status, languages, level and subjects, a track record from completed sessions, the mentor's experience in their own words, and reviews from FG7 ("No reviews yet" when there are none). Every field comes from the API (PR #122 removed the Sample fields); see [contracts/mentor-card.md](contracts/mentor-card.md).
- Cards can be held and thrown (left = skip, right = ask to connect), by distance or by a quick flick.
- Ranking stays on the server (Strategy `stored-profile-v1` in `backend/mentora/features/learning/matching.py`), ordered globally before pagination (SCRUM-109). This lane writes no backend code.
- Loading, no-results (with clear filters), error-with-retry and paginated "show more" states work. On narrow screens selecting a mentor scrolls to the profile.
- Learners book through `/booking?mentor=<id>&course=<course>` once connected; mentors without open slots show a disabled booking action; mentor accounts cannot book.

## Constraints

- Google sign-in runs through Supabase Auth (`003-auth-identity`, update 2026-11-16) whenever the Supabase project has the Google provider enabled. When the server reports Google as not configured, the login page says so; nothing is faked.
- The server returns the onboarding `next` value unchanged; the browser keeps return targets same-site with `safeNext` in `frontend/src/lib/session.ts`.
- Booking-side use of the `course` parameter belongs to `001-session-booking`.

## Detailed specification of the final product

Written on 2026-12-24 from the merged code and the PA5 test cases. The text above is the original specification and is kept as it was, so this part documents the behaviour; it did not guide the first implementation.

### User stories

| ID | Story | Priority |
| --- | --- | --- |
| US1 | A signed-out person returns to the page they wanted. | P1 |
| US2 | A new person needs at most three short steps before the first search. | P1 |
| US3 | A learner searches in their own words and can judge a mentor before asking. | P1 |

### Functional requirements

- **FR-001**: The screens decide nothing about identity, role or ranking. They show what the server returned.
- **FR-002**: Every error from sign-in has a message that says what happened and what to do next.
- **FR-003**: Every list has four states: loading, empty with a next step, error with retry, and content.
- **FR-004**: Every action works with mouse, touch and keyboard. The focus is visible.
- **FR-005**: A layout of 390 px has no sideways scrolling.
- **FR-006**: The accessible name of a control contains its visible text.

### Edge cases

- The server is down: the page says so and offers a retry; the search text stays.
- Sign-in expires while a form is open: the person signs in and returns to the same address.

### Data

Tables: none of its own; it uses the contracts in `contracts/`.

### Success criteria

| ID | Criterion | Checked by |
| --- | --- | --- |
| SC-001 | 0 serious axe-core violations on 14 pages | NT-09 |
| SC-002 | 14 pages work in Chromium, Firefox and WebKit | NT-08 |
| SC-003 | First paint under 1.5 s on the test computer | NT-10 |
