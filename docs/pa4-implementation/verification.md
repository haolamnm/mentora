# Hao learning-core verification - 2026-11-15

> Paths were reorganized later on 2026-11-15 (`ui-prototype/` → `frontend/`, flat `backend/*.py` → `backend/mentora/`, `start_sprint4.sh` → `scripts/dev.py`). The results below are the original record; reproduction commands use the new paths. Current commands: [AGENTS.md](../../AGENTS.md).
Performed: Codex assisting Hao Lam. Reviewed: automated checks and visual inspection; human peer approval pending. Edited: Codex.

## Executed checks
Performed: Codex assisting Hao Lam. Reviewed: automated checks; human peer approval pending. Edited: Codex.

- `cd backend && .venv/bin/python -m pytest -q`: 46 passing tests, comprising the existing 17 PA3 booking tests and 29 learning cases. Before the final rollback case was added, 45 tests also passed with `MENTORA_TEST_DATABASE_URL=postgresql://postgres@127.0.0.1:55440/mentora_pa3_test` on the dedicated Sprint 4 PostgreSQL 17 Docker service.
- After the local disk/runtime interruption, final source was rechecked on an isolated UTF-8 PostgreSQL 18.6 process at port 55441 using the same exact disposable test database name: 46 passed in 2.69s. No project database or shared Docker service was restarted or removed. This second runtime used the temporary embedded-postgres tool, not an application dependency. A SQL_ASCII initialization attempt failed and was replaced with a fresh UTF-8 cluster; it is not recorded as a passing run.
- `cd ui-prototype && bun run lint && bun run build`: passed, including TypeScript and static generation of /learn. Minimal pre-existing JSX escaping/unused-import/PostCSS lint issues were corrected without changing prototype behavior.
- Ruff check and format passed for the new learning modules and tests; `bash -n scripts/start_sprint4.sh`, Compose configuration and `git diff --check` passed. The dedicated Docker DB was created and reached healthy before the unrelated daemon interruption.
- Chromium browser rehearsal exercises actual Next.js/FastAPI/PostgreSQL traffic in two separate account contexts: mentor search; selected-mentor booking; hold/confirm; workspace creation; note and drawn-board save; mentor edit; stale learner save with preserved draft; explicit refresh; both participant consents; completion; deterministic test-provider generation; refresh persistence; outsider denial. Desktop 1440px and mobile 390px had no JS errors or document overflow.
- Architecture Mermaid context, subsystem, frontend/backend component and logical deployment views rendered successfully. Updated architecture/README/Changes PDF exports were rendered to page images and visually inspected.

Backend checks include hold/confirmation/save concurrency; participant and foreign-origin denial; direct PostgreSQL RLS reads and forged consent writes; immutable note versions; repeated migrations preserving bookings; completion/cancellation behavior; source pinning, mid-call consent revocation, pending-job recovery, request idempotency and attempt limits; empty/hostile input; malformed/refused/oversized/provider failure output. A schema-valid model result is not educational-quality validation.

## Reproduce the isolated browser check
Performed: Codex assisting Hao Lam. Reviewed: human peer review pending. Edited: Codex.

Start the explicit test server (never against real demo data):

```bash
uv run --project backend python backend/tests/e2e/run_learning_rehearsal.py
```

Its fixed local database is mentora_s4_browser_test on port 55439. If using another local PostgreSQL port, set MENTORA_BROWSER_DATABASE_URL with host 127.0.0.1 and that exact database name; other names/hosts are refused. This script imports a deterministic test provider explicitly; the application has no environment flag that enables it.

Start Next on port 3039 with its normal API rewrite to 8039, then run:

```bash
uv run --project backend python backend/tests/e2e/browser_learning.py
```

The final browser rerun used the isolated PostgreSQL port 55441 while Docker was unavailable. Screenshots are stored under `screenshots/` and clearly identify the test-only provider. These are synthetic test records, not actual student work or real Gemini inference.

## Remaining gates and integration audit
Performed: Codex assisting Hao Lam. Reviewed: human peer review pending. Edited: Codex.

- Updated after Hao authorized the Obsidian key: Mentora is locally configured for Gemini 3.8 Flash using the Obsidian MCP environment reference. The credential is in ignored backend/.env (0600), not Git. Model metadata returned HTTP 200. Actual generation timed out; the live success gate remains open. See the dated follow-up below.
- SCRUM-93 whole-app acceptance still depends on teammate real auth, reviews, progress, resource/admin, rich editing and live collaboration. Their prototype screens were not relabeled as finished. This PR supplies learning contracts and a working connected path, not all remaining groups.
- Human teammate PR approval, actual course feedback, final full-app tests, genuine process records and submission readiness remain separate gates. No task is marked Done merely because these automated checks pass.

## Authorized live-provider follow-up - 2026-11-15
Performed: Codex assisting Hao Lam. Reviewed: direct provider/API/DB checks; human peer review pending. Edited: Codex.

Hao explicitly authorized reuse of the key referenced by Obsidian's MCP configuration. The model catalogue endpoint confirmed gemini-3.8-flash and generateContent access to metadata. The startup script now loads an optional project-only backend/.env; application code still never silently consumes a generic inherited key. No secret values were logged or committed.

The live smoke used actual FastAPI routes, a disposable local mentora_s4_live_test PostgreSQL database, both participant consents, completion and synthetic AVL notes. Revision generation timed out at the initial 20-second limit, again at 20.08 seconds, and at 45.13 seconds with explicit low thinking. A separate 16-token plain-text probe with no structured schema also timed out at 10.13 seconds. This isolates an inference-path availability issue from JSON validation; it does not establish its external cause. No further live retries were made.

The failed job was recorded, exact saved notes and completion were preserved, and no fabricated revision assets were inserted. See live-gemini-check.json. Live generation success, token usage, cost and provider data policy remain unverified. Existing deterministic browser evidence remains separately labeled.

Final regression: 47 tests passed (17 PA3 + 30 learning), including bounded timeout/thinking configuration. Ruff and shell syntax passed. The optional Uvicorn env-file consumer and exported-value precedence were checked without making additional provider calls.

Opt-in reproduction (one call per execution; not run by pytest):

```bash
uv run --project backend python backend/tests/live/live_learning.py --run --output /tmp/mentora-live-result.json
```

Use --database-url only for another 127.0.0.1 port with the exact mentora_s4_live_test database. Do not run this against application/demo data. No fake adapter is selected by this script.

## Tri lane — Day 1 connected sign-in, onboarding and discovery (S4-03 SCRUM-55, S4-04 SCRUM-56)
Performed: Claude Code assisting Tri Le. Reviewed: human peer review pending (Nguyen Minh Duc). Edited: Tri Le.

Checked 2026-11-15 on branch `feature/sprint4-tri-discovery-auth-ui` (based on `feature/sprint4-hao-learning-core`), using a local PostgreSQL 18 cluster on 127.0.0.1:55440 (`mentora_s4`), FastAPI on :8039 with `MENTORA_DEMO_AUTH=1`, and `next start` on :3039.

- `bun run lint` and `bun run build` in `ui-prototype/` (now `frontend/`): passed (routes include `/login`, `/onboarding`, `/discover`).
- `uv run pytest -q` in `backend/`: 47 passed (no backend code changed).
- `backend/tests/e2e/browser_discovery_auth.py`: 12/12 steps passed in headless Chromium. It covers the signed-out redirect with return path, demo sign-in back to the filtered search, refresh, keyboard selection, the no-slot state, the booking handoff (`/booking?mentor=mentor-hao&course=CS162`), pagination (10 → 13), no-results with clear filters, a network failure with retry, sign-out, a mentor who cannot book, the expired-session message, the denied-consent message, onboarding, and mobile overflow.

Honest limits:
- Twelve synthetic `e2e-mentor-*` profiles are inserted into the rehearsal database by the test.
- Two steps inject responses with Playwright routing: one aborted `/api/mentors` request (retry), and the onboarding endpoints (`/api/me` pending user, `/api/auth/onboarding`, `/api/mentors/me/profile`), because S4-05 is not merged. The application has no fixture fallback.
- Google OAuth, persistence of onboarding and real accounts across refresh remain unverified until S4-05 lands.

Evidence screenshots: `screenshots/s4-03-*.png`, `screenshots/s4-04-*.png`.

Update 2026-11-15 (study-desk restyle of `/booking` and `/learn`, styling and copy only; no logic or API changes). Re-run after the change: `browser_booking.py` passed (hold, confirm, persisted refresh, calendar, isolation, mentor view, cancel, 390px mobile), `browser_learning.py` passed (search, booking, notes/board, stale save, consent, completion, test-provider revision, outsider denied), and `browser_discovery_auth.py` passed 12/12. The PA3 screenshots that `browser_booking.py` overwrites were restored, so the PA3 evidence stays unchanged.

Update 2026-11-15 (rebased onto main after the feature-package restructure, PR #45). Re-run on the new layout: `frontend` lint and build passed; backend `ruff check`, `ruff format --check` and `pytest` (48 passed); `tests/e2e/browser_discovery_auth.py` 12/12, `browser_booking.py` passed, `browser_learning.py` passed against `run_learning_rehearsal.py`. PA3 screenshots overwritten by `browser_booking.py` were restored.

Update 2026-11-15 (need-first discovery after Tri reviewed the first version: free-text need, mentor deck, `need-first-v2` ranking). Re-run: backend `pytest` 53 passed (new `tests/test_matching.py`), ruff clean; frontend lint and build passed; `browser_discovery_auth.py` 12/12 with the deck steps (keep/skip by keyboard and drag, kept pile, back, paging 10 → 13, deck end, no results, retry, mobile); `browser_booking.py` and `browser_learning.py` passed. PA3 screenshots overwritten by `browser_booking.py` were restored.

Update 2026-11-15 (mentor card trust details after Tri asked for photo, experience, platform record and popularity). Re-run: backend `pytest` 54 passed, ruff clean; frontend lint and build passed; `browser_discovery_auth.py` 13 steps passed, including step 3b (initials avatar, grade-check status, "New on Mentora", and a seeded track record of 2 completed sessions / 1 learner / 1 returning learner, screenshot `s4-04-discover-track-record.png`); `browser_booking.py` and `browser_learning.py` passed. Ratings remain "No reviews yet" until S4-35. PA3 screenshots restored after `browser_booking.py`.

Update 2026-11-15 (fit explanation + hold-and-throw cards). Re-run: frontend lint and build passed; `browser_discovery_auth.py` 13 steps passed, including the personal fit text ("Their profile covers “AVL”, which you asked about", "Teaches CS162, the course you added", "Has already helped 1 learner on Mentora, and 1 came back for more") and a fast short flick that throws a card. The throw animation itself is skipped in that run because the test uses reduced motion.
