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
| T11 | SCRUM-56 | Need-first rework (2026-11-15, Tri's review of the first version): free-text need as the main input, deck UI, `need-first-v2` ranking in `backend/mentora/features/learning/matching.py` with `tests/test_matching.py` | Done — pytest + browser steps 2–8, 12 |
| T12 | SCRUM-56 | Mentor card trust details (Tri's review): avatar/initials, headline, grade-check status, languages, experience, stored track record; migration `003_mentor_trust.sql`, onboarding fields | Done — pytest `test_mentor_card_trust_fields_and_track_record`, browser step 3b |
| T13 | SCRUM-56 | Personal fit explanation at the top of each card (verdict + reasons from matched words in the learner's own spelling, course, level, open times, track record) and hold-and-throw physics (follows pointer, tilts around the grab point, throws by distance or flick speed, springs back, next card rises) | Done — browser steps 2, 3b, 4 (slow drag and fast flick) |

Open: Google sign-in and onboarding against the real S4-05 backend; human peer PR approval (Nguyen Minh Duc) before Jira Done.
