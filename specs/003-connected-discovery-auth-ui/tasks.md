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
| T14 | SCRUM-65 | Discovery → booking keeps context: mentor header (avatar, headline, credential, profile link), course, and the learner's need prefilled as the topic; only that mentor's times with "Show all mentors"; signed-in session instead of the PA3 demo dropdown | Done — `browser_booking_flow.py` step 1 |
| T15 | SCRUM-65 | Recovery: mentor with no open times, and a hidden/removed profile, each with a visible way on | Done — `browser_booking_flow.py` step 7 |
| T16 | SCRUM-66 | Hold countdown timed by the server (hold `held_until`, else HTTP `Date`); hold survives refresh; expired hold blocks confirm, keeps the draft and can be held again; a second learner sees the time as taken | Done — steps 2–4 |
| T17 | SCRUM-66 | Confirmation links the study workspace and calendar; cancellation frees the time and keeps the booking in History; mentor publishes 30/60/90/120-minute times (server accepts 30–120) | Done — steps 5, 6, 8; PA3 `browser_booking.py` still passes |
| T23 | SCRUM-55 | Need-first onboarding (Tri's review: the one-page form asked mentors for comma-separated course codes and left half the screen empty): three steps (why you're here, name and optional school level, then in your own words); learner's need goes straight into `/discover?goal=`; mentor lists what they can help with as free tags, course-code-looking tags saved as `courses`, the rest as `subjects` (no course required, the server never required one); live preview of the card others will see | Done — `browser_discovery_auth.py` step 11 |

| T18 | SCRUM-75 | Study room: each booked session opens its own room (`/study-room?workspace=` or `?booking=`) from "Your sessions" (`/learn`) and the booking confirmation; shared notes (Write/Preview with safe Markdown, code blocks, LaTeX source) and whiteboard saved together as versions; save state, Ctrl/Cmd+S, leave guard; partner saves loaded by polling (`/sync` from #55 when present, snapshot version otherwise); stale save keeps the draft and offers "Load their version" or "Save mine as next version"; completed room read-only; outsider sees "not found". Fixture video/"live" claims removed | Done — `browser_learning.py` steps 1–5, 7–9 |
| T19 | SCRUM-76 | Wrap-up (`/post-session`): final notes and board, two-party consent with optimistic toggle, generate/again with error + retry that says notes and completion are safe, suggestions labelled with source note version and provider, flashcards and quiz, earlier suggestions; persists after refresh. Fixture endorsement UI removed (reviews are S4-35) | Done — `browser_learning.py` step 6 (test-only provider, not Gemini evidence) |

Open: Google sign-in and onboarding against the real S4-05 backend; human peer PR approval (Nguyen Minh Duc) before Jira Done.
