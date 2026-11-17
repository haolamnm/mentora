# Tasks: Tri's Sprint 4 Day 1 screens
Performed: Claude Code assisting Tri Le. Reviewed: human peer review pending (Nguyen Minh Duc). Edited: Tri Le.

| ID | Jira | Task | Status / evidence |
| --- | --- | --- | --- |
| T01 | SCRUM-55 | `ApiError` with HTTP status and code in the shared client | Done — `src/lib/learning-api.ts` |
| T02 | SCRUM-55 | Session client: session load/expiry, auth config fallback, demo login, sign out, onboarding, safe `next` | Done — `src/lib/session.ts` |
| T03 | SCRUM-55 | `/login`: return path, Google availability, demo accounts, callback error and expiry messages | Done — browser steps 1, 2, 9, 10 |
| T04 | SCRUM-55 | `/onboarding`: learner/mentor only, field validation, mentor profile save, return navigation | Done against injected S4-05 responses — browser step 11. Live persistence waits for S4-05 |
| T05 | SCRUM-55 | Navbar shows server-reported account and sign out on connected screens | Done — browser step 8 |
| T06 | SCRUM-56 | Discovery client and URL filter mapping | Done — `src/lib/discovery-api.ts` |
| T07 | SCRUM-56 | Reusable filters, result card and profile/explanation panel | Done — `src/components/discovery/` |
| T08 | SCRUM-56 | `/discover` connected, need-first deck: results, refresh, keep/skip by keyboard and drag, kept pile, back, paging, deck end, no-results, error/retry, no-slot and mentor-cannot-book states, booking handoff | Done — browser steps 2–8 |
| T09 | SCRUM-56 | Mobile layout without horizontal overflow; selection scrolls to profile; canned copilot hidden on connected screens | Done — browser step 12 |
| T10 | — | Propose auth endpoint contract to S4-05 owner | Done — [contracts/auth-ui.md](contracts/auth-ui.md); needs Minh/Hao agreement |
| T11 | SCRUM-56 | Need-first deck UI (Tri's review of the first version): free-text need as the main input, one mentor at a time with Skip / Keep / Book | Done — browser steps 2–8, 12 |
| T12 | SCRUM-56 | Mentor card trust details: real avatar initials and grade-check status; headline, experience, languages and track record as labelled **Sample** UI mocks; [contract request](contracts/mentor-card.md) for Minh/Dat/Hao | Done (UI) — browser step 3b; backend fields pending owners |
| T13 | SCRUM-56 | Personal fit explanation at the top of each card (verdict + reasons from matched words in the learner's own spelling, course, level, open times, track record) and hold-and-throw physics (follows pointer, tilts around the grab point, throws by distance or flick speed, springs back, next card rises) | Done — browser steps 2, 3b, 4 (slow drag and fast flick) |
| T23 | SCRUM-55 | Need-first onboarding (Tri's review: the one-page form asked mentors for comma-separated course codes and left half the screen empty): three steps (why you're here, name and optional school level, then in your own words); learner's need goes straight into `/discover?goal=`; mentor lists what they can help with as free tags, course-code-looking tags saved as `courses`, the rest as `subjects` (no course required, the server never required one); live preview of the card others will see | Done — `browser_discovery_auth.py` step 11 |

Open: Google sign-in and onboarding against the real S4-05 backend; human peer PR approval (Nguyen Minh Duc) before Jira Done.
