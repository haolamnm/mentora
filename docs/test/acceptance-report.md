# Independent complete-app acceptance rehearsal
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

Date: 2026-11-18 Asia/Ho_Chi_Minh. Task: S4-49 / SCRUM-101. Planning source: `docs/management/sprint4/plan.json`. Scenario source: `docs/test/acceptance-matrix.md`.

Supersedes the 2026-11-16 rehearsal (`707ef6a`, FG7/FG8/FG9 still missing). That record is retained in Git history; this run is the current evidence on `main`.

This is Van's executable acceptance harness. Hao owns the independent integrated acceptance of SCRUM-91/SCRUM-101, and a different human must approve the PR before Done. This report does not self-certify complete-app readiness.

## 1. Build tested

Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

| Item | Value |
| --- | --- |
| Revision | `ead43a0` (`main`), 2026-11-18 13:44 +07:00 |
| Backend | FastAPI, Python 3.14.9, `run_learning_rehearsal.py` on `127.0.0.1:8039` |
| Database | Docker PostgreSQL 17, disposable `mentora_s4_browser_test` on `127.0.0.1:55440` |
| Frontend | Next.js 16.4.6 production build on `127.0.0.1:3039` |
| Browser | Headless Chromium, Playwright 1.65.2 |
| AI provider | Deterministic test adapter (`test-only` / `deterministic-fixture`); never Gemini |

The actions ran sequentially against the isolated rehearsal server. Each script that needs a pristine dataset was also re-run on a freshly dropped `mentora_s4_browser_test`. The demo database `mentora_s4` was never used.

## 2. Executed checks

Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

| Check | Command | Actual result |
| --- | --- | --- |
| Backend quality | `cd backend && uv run ruff check . && uv run ruff format --check .` | `All checks passed!`; `89 files already formatted` |
| Backend suite | `cd backend && .venv/bin/python -m pytest -q` | `187 passed, 1 warning in 66.41s` |
| Frontend lint | `cd frontend && npx --yes bun run lint` | passed (bun 1.4.4 via `npx`; bun is not installed globally here) |
| Frontend build | `cd frontend && npx --yes bun run build` | passed; Next.js 16.4.6, 20 routes |
| PA3 booking browser | `browser_booking.py` | exit 0: hold, confirm, refresh persistence, calendar, isolation, mentor view, cancel, 390 px |
| Discovery to booking | `browser_discovery_booking.py` | exit 0: discovery, hold, confirmation, reload, second learner denied |
| Study room and revision | `browser_learning.py` | exit 0: notes/board, stale save, completion, two-party consent, flashcards, refresh, outsider 404, 390 px |
| Reviews and progress | `browser_reviews_progress.py` | exit 0: review persisted, duplicate refused, progress counts, retry, mentor averages, 390 px |
| Resources and administration | `browser_resources_admin.py` | exit 0: 8/8 journeys (upload/download, validation, ownership, credential approve/reject, moderation) |
| Connections | `browser_connections.py` | exit 0 when the fixture has more than one mentor: ask, accept, book, decline, 390 px |
| Focus room | `browser_focus_room.py` | exit 0: presence, panes, follow, stepped away, 390 px |
| Landing | `browser_landing.py` | exit 0: signed-out landing, need carried through sign-in, signed-in skip, 390 px |
| Sign-in, onboarding, discovery | `browser_discovery_auth.py` | exit 0 on a freshly dropped database (13 steps); exit 1 when chained after scripts that already changed the same rows |
| Quiz and flashcards | `browser_quiz_flashcards.py` | exit 1: stale harness (written for the old account `<select>` and old study-room DOM); not a product failure |

`uv run pytest` in this checkout resolved to an environment without `psycopg`, so the recorded suite command uses `backend/.venv/bin/python -m pytest`, the same interpreter that runs the rehearsal server.

## 3. Findings and limits

Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

- **Test-harness drift, not product defects.** `browser_quiz_flashcards.py` (merged in PR #104) still selects demo accounts with `select_option` and expects the old `<details>` revision markup. The account switcher is now a button group and revisions render as cards. UC-05 remains evidenced by `browser_learning.py`; the quiz-specific DOM check is stale and was not counted as passed.
- **Shared-database order sensitivity.** `browser_discovery_auth.py` passes on a fresh database but fails when it runs after scripts that already onboarded users or booked slots. `browser_connections.py` needs at least two published mentors for its "suggested mentor" assertion; on a single-mentor database that step fails after the connect/accept/book flow already passed. Browser scripts must run on separate databases or in a documented order.
- **Demo authentication remains.** Google OAuth is still not verified end to end; sign-in evidence uses the local demo accounts. `browser_discovery_auth.py` injects the onboarding endpoints with Playwright routing and says so.
- **Deterministic AI only.** Revision generation is proven with the test adapter. Live Gemini success, latency, cost and data policy remain unverified; no paid provider test was run.
- **Snapshots, not live co-editing.** The workspace evidence covers versioned notes/whiteboard snapshots and stale-save recovery, not simultaneous co-editing. Focus-room presence uses the BroadcastChannel fallback locally.
- **TA feedback absent.** No TA review record exists in the repository; this is an explicit process gap, not an inferred pass.

## 4. Persisted database evidence

Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

After the sequential rehearsal, `mentora_s4_browser_test` held:

| Table | Rows |
| --- | --- |
| users | 16 |
| mentor_profiles | 13 |
| slots | 9 |
| bookings | 5 |
| sessions | 25 |
| workspaces | 5 |
| workspace_versions | 5 |
| revision_assets | 1 |
| reviews | 1 |
| resources | 1 |
| resource_reports | 1 |
| moderation_actions | 1 |
| credentials | 2 |
| credential_decisions | 2 |

The scripts additionally assert reload persistence in the browser (booking, notes version, revision assets, review eligibility, resource download). Row counts alone are not acceptance; they are corroboration for the executed journeys.

## 5. Results by use case

Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

| UC | Result | Evidence | Limitation / blocker |
| --- | --- | --- | --- |
| UC-01 Sign in and onboard | Partial | `browser_discovery_auth.py`; expired-session and role tests | Demo accounts; Google OAuth and real onboarding persistence unverified |
| UC-02 Discover and match | Pass | `browser_discovery_auth.py`, `browser_discovery_booking.py` | Stored-profile ranking only; no verified-credential claim |
| UC-03 Book and manage | Pass | `browser_booking.py`, `browser_discovery_booking.py`, `browser_connections.py` | Rescheduling and external calendar sync remain extensions |
| UC-04 Collaborate in workspace | Pass with snapshot limitation | `browser_learning.py`; `browser_focus_room.py` | Versioned snapshots and presence fallback, not live co-editing |
| UC-05 Complete and revise | Pass with deterministic provider | `browser_learning.py`; `test_ai_failure_paths.py` | Live Gemini success unverified; quiz DOM script stale |
| UC-06 Publish profile/scope | Partial | `browser_discovery_auth.py`; profile API tests | Full mentor profile-editing UI still partly prototype |
| UC-07 Share/access resources | Pass | `browser_resources_admin.py` (6/6 resource journeys); `test_resources.py` | Storage is local to the rehearsal server |
| UC-08 Rate and review | Pass | `browser_reviews_progress.py`; `test_reviews_progress.py` | Eligibility requires a completed session |
| UC-09 Track progress | Pass | `browser_reviews_progress.py`; `test_reviews_progress.py` | Counts stored completed sessions only |
| UC-10 Verify credentials | Pass | `browser_resources_admin.py`; `test_admin.py`; `test_profiles.py` | Administrator is a demo fixture, not self-selected |
| UC-11 Moderate/catalogue | Pass | `browser_resources_admin.py`; `test_resources.py` | Catalogue administration uses the same admin fixture |

## 6. Results by functional group

Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

| FG | Status | Evidence |
| --- | --- | --- |
| FG1 Authentication and role access | Partial | Demo sessions, onboarding and role/owner regressions pass; Google OAuth unverified |
| FG2 Discovery and matching | Pass | Connected API and `/learn`; browser journey |
| FG3 Booking and availability | Pass | PA3 baseline plus S4-10/S4-19 |
| FG4 Private workspace | Pass with snapshot limitation | Versioning, stale save, revocation, outsider denial, focus room |
| FG5 AI assistance | Pass with deterministic adapter | Consent, hostile input, timeout, malformed output |
| FG6 Revision assets | Pass with deterministic adapter | Source version/hash, idempotent retry, persistence |
| FG7 Reviews and reputation | Pass | Review form, duplicate refusal, mentor averages, reload |
| FG8 Progress analytics | Pass | Completed-session counts, empty state, retry |
| FG9 Resources and administration | Pass | Upload/download, validation, ownership, credential review, moderation |

## 7. Exit-criteria review

Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

| Criterion | Status |
| --- | --- |
| All 9 functional groups evidenced or explicitly failed | Met: 8 pass (some with stated limits), FG1 partial |
| All 11 use cases evidenced or explicitly failed | Met: 9 pass, UC-01 and UC-06 partial |
| No critical unresolved defect accepted as complete | Met: demo auth, deterministic AI and stale quiz harness stay labelled |
| Failed/blocked cases have owners and next actions | Met |
| Actual commands, results and revision recorded | Met |
| Independent acceptance by Hao (SCRUM-101) | Pending |
| Human peer PR approval | Pending |
| Jira evidence update | Pending human owner action |

## 8. Recommendation

Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

**Conditional Go for the integrated application, with limitations stated above.** Every use case now has executable evidence on `main`; the remaining limits are demo authentication, deterministic-only AI, snapshot collaboration, and one stale test harness.

**Not self-certified as complete-app ready.** Hao's independent acceptance (SCRUM-101) and a different human's PR approval are still required before Done.

| Reviewer | Role | Decision | Date |
| --- | --- | --- | --- |
| Van Phu Duc | Acceptance owner | Harness run recorded | 2026-11-18 |
| Hao Lam | Independent reviewer | Pending | TBD |
| Different teammate | PR approver | Pending | TBD |
