# Feature specification: connected sign-in, onboarding and discovery screens
Performed: Claude Code assisting Tri Le. Reviewed: human peer review pending (Nguyen Minh Duc). Edited: Tri Le.

Created 2026-11-15. Tri lane, Sprint 4 Day 1: S4-03 / SCRUM-55 (UC-01, FG1) and S4-04 / SCRUM-56 (UC-02, UC-06, FG2). Parent SCRUM-50. Builds on Hao's learning core (`specs/002-learning-core/`, `docs/pa4-implementation/api-contracts.md`) and does not change server identity, ranking or booking rules.

## User stories and acceptance
Performed: Claude Code assisting Tri Le. Reviewed: human peer review pending (Nguyen Minh Duc). Edited: Tri Le.

**US1 — Sign in and return (S4-03).** A signed-out student who opens a protected screen is sent to `/login?next=<path>` and comes back to that exact path after signing in. Google sign-in is offered only when the server reports it is configured; otherwise the page says so. Local demo accounts appear only when the server runs in explicit demo mode and are labelled synthetic.
- An expired or invalid session lands on `/login?reason=expired` with an explanation.
- Google callback errors (`access_denied` = denied consent, `oauth_failed`, `oauth_unavailable`, `suspended`) show a specific message.
- Signing out clears the session and returns to `/login`.
- Return targets accept same-site paths only (no open redirect).

**US2 — First-sign-in onboarding (S4-03).** An account the server marks `status: "pending"` is sent to `/onboarding` before any other screen.
- Only **Learn** and **Mentor** are offered; administrator can never be self-selected, and the server must reject it independently.
- Display name (1–80), school level (high school / university) are required; mentors also give at least one course (≤20, ≤100 chars each), optional subjects and biography (≤2,000), and choose whether to publish their profile.
- Validation errors are announced next to each field and focus moves to the first invalid field.
- On success the user returns to `next` (or the role home). Mentor details are saved through `PUT /api/mentors/me/profile`.

**US3 — Discover mentors from stored data (S4-04).** Anyone can use Mentora, not only students of a particular course (`docs/management/project_proposal.md` §3.2, `docs/analysis-and-design/ui_design.md` Screen 2). A signed-in user writes what they are stuck on in their own words; subject, course code and level are optional details. Mentora deals matching mentors one at a time, best fit first, as a deck: Skip, Keep for later, or Book a time. Results come only from `GET /api/mentors`; no mentor data is hard-coded.
- Filters are kept in the URL, so refresh or a shared link re-runs the same query.
- Each result shows stored bio, courses, level, open-slot count and relevance points, labelled as profile relevance, not a success probability or verified qualification.
- Each card explains why the mentor is suggested: words shared with the learner's need (also highlighted in the bio), the optional course, and open times, each with its points; plus credential status.
- The deck works by buttons, by keyboard (← skip, → keep) and by dragging the card left or right. Kept mentors are listed beside the deck and stored on this device only (no server endpoint yet), and the UI says so.
- Each card helps a learner judge trust: the mentor's photo (or initials until Google sign-in supplies one; never a stock face), a one-line headline, grade-check status, languages, level and subjects; a track record from stored completed sessions (sessions completed, learners helped, hours taught, bookings in the last 30 days, learners who came back, mentor since); and the mentor's own experience text, labelled as written by them. Ratings show "No reviews yet" until S4-35 delivers reviews.
- The ranking is need-first (`need-first-v2`, see `docs/pa4-implementation/api-contracts.md`): a free-text need alone can reach 100 points.
- Loading, no-results (with clear filters), error-with-retry and paginated "show more" states work. On narrow screens selecting a mentor scrolls to the profile.
- Learners book through `/booking?mentor=<id>&course=<course>`; mentors without open slots show a disabled booking action; mentor accounts cannot book.

## Constraints and open dependencies
Performed: Claude Code assisting Tri Le. Reviewed: human peer review pending (Nguyen Minh Duc). Edited: Tri Le.

- Real Google sign-in and onboarding persistence depend on **S4-05 (Minh)**. The UI calls the endpoint shapes in [contracts/auth-ui.md](contracts/auth-ui.md); until they exist the login page reports Google as unavailable and onboarding reports the service as unavailable. Nothing is faked in the app.
- The onboarding form is verified against injected responses in the browser test only. "Real account persists across refresh" for Google accounts is an open acceptance item for S4-05 integration.
- Booking-side use of the `course` parameter and slot filtering belong to S4-13 (Day 2).
- The canned Meowtor prototype copilot is hidden on connected screens; it covered controls on mobile and states fictional data.
