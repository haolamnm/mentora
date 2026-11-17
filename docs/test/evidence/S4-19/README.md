# S4-19 evidence: discovery to booking journey
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

Date: 2026-11-16 Asia/Ho_Chi_Minh. Revision before commit: `81aa8e0` (branch `chore/s4-19-discovery-booking-e2e`). Environment: local PostgreSQL 17 Docker on `127.0.0.1:55440`, FastAPI on `127.0.0.1:8039`, Next.js dev server on `127.0.0.1:3039`, Chromium via Playwright 1.65.2.

## Setup
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

```bash
docker compose up -d --wait db
psql postgresql://postgres@127.0.0.1:55440/postgres -c \
  "DROP DATABASE IF EXISTS mentora_s4_browser_test WITH (FORCE)"
MENTORA_BROWSER_DATABASE_URL=postgresql://postgres@127.0.0.1:55440/mentora_s4_browser_test \
  uv run --project backend python backend/tests/e2e/run_learning_rehearsal.py
cd frontend && API_ORIGIN=http://127.0.0.1:8039 ./node_modules/.bin/next dev --hostname 127.0.0.1 --port 3039
```

The browser database is the explicit disposable `mentora_s4_browser_test`; the runner refuses other host/database names. The demo database was not touched.

## Executed journey
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

1. Learner A (`learner-tri`) signs in through the connected `/learn` screen.
2. Search `CS162` / `AVL rotations` returns the published `Hao Lam (demo)` mentor.
3. Choosing the mentor opens `/booking?mentor=mentor-hao`.
4. Learner A holds an available slot; the hold is private and visible as held.
5. Learner B (`learner-minh`) sees the slot as held; a second hold attempt returns HTTP 409.
6. Learner A confirms with a unique topic; the page reports the booking confirmed.
7. A full page reload still shows the confirmed booking.
8. Learner B sees the slot as booked; a direct confirmation attempt returns HTTP 409.
9. No page errors were recorded in either browser context.

## Actual result
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

```text
Command: uv run --project backend python backend/tests/e2e/browser_discovery_booking.py
Result: PASS: learner discovery -> published mentor -> hold -> confirmation -> reload persistence; second learner denied on held and booked slot.
```

Screenshots:

- `01-discovered.png`
- `02-held.png`
- `03-second-learner-denied.png`
- `04-confirmed.png`
- `05-persisted-after-reload.png`
- `06-second-learner-blocked-booked.png`

## Limitations
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

- Sign-in uses the synthetic demo-account selector, not Google OAuth or first-time onboarding.
- The Next server ran in development mode for this rehearsal; no production build was exercised.
- No real AI provider was called; this journey does not cover AI inference.
- The administrator fixture is unavailable (S4-05/S4-16), so admin onboarding is not part of this run.
- Human PR approval remains required; this evidence alone does not mark SCRUM-71 Done.
