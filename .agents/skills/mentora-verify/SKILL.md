---
name: mentora-verify
description: Launch the real Mentora stack (Supabase PostgreSQL over the session pooler, FastAPI on :8039, Next.js on :3039) and drive it like a user with curl or Playwright to prove a change works, capturing evidence. Use before claiming a UI/API change is done, when asked to "run the app", "check it works", or to reproduce a bug end to end.
---

# Verify Mentora in the running app

## Doctor (read-only, run first)
```bash
curl -sf http://127.0.0.1:8039/api/health           # {"status":"ok",...,"demo_auth":true}
lsof -nP -iTCP:8039 -iTCP:3039 -sTCP:LISTEN         # who owns the ports?
```
`backend/.env` must contain `DATABASE_URL` with the **session pooler** (port 5432,
`postgres.<ref>@aws-1-<region>.pooler.supabase.com`, `sslmode=require`). The direct
`db.<ref>.supabase.co` host is IPv6-only and will time out on many networks.
If ports are owned by someone else's process, do not kill it — ask, or use the
isolated rehearsal below.

## Launch
- Everything: `uv run --project backend python scripts/dev.py` (Supabase → `uv sync` →
  frontend build → API → `next start`). Ready when it prints
  `Open http://127.0.0.1:3039/learn`. Ctrl-C stops only what it started.
- Dev loop instead: `uv run --project backend python scripts/dev.py --reload`, or run the
  API alone with `cd backend && MENTORA_DEMO_AUTH=1 uv run uvicorn mentora.main:app --reload --port 8039`
  and the web app with `cd frontend && bun run dev`. The API loads `backend/.env` when
  started through `scripts/dev.py`.
- Migrations and demo seed run automatically on API start. Demo accounts: `learner-tri`,
  `learner-minh`, `mentor-hao`, and `admin-demo` for credential review.

## Drive
- API: `curl -c /tmp/m.jar -H 'Content-Type: application/json' -d '{"user_id":"learner-tri"}' http://127.0.0.1:8039/api/demo/login`, then `curl -b /tmp/m.jar http://127.0.0.1:8039/api/slots`. Contract: http://127.0.0.1:8039/docs.
- Browser: existing Playwright scripts are the harness —
  `backend/tests/e2e/browser_booking.py` (PA3 booking) and `browser_learning.py` (discovery →
  booking → workspace → revision; run against `tests/e2e/run_learning_rehearsal.py`, which
  needs a disposable Supabase database ending in `_browser_test` and a fake AI provider).
  Prefer `get_by_role`/`get_by_label` selectors.

## Evidence
Capture the action and the resulting state: the HTTP response or screenshot **and** the DB
side effect. Read it in the Supabase SQL editor or with
`psql "$DATABASE_URL" -c "SELECT …"` using the session-pooler URL. Put screenshots under
`/tmp/mentora-evidence/` and attach the relevant ones to the PR. Label fake-provider output
as such.

## Never
- Point tests or rehearsal scripts at the Supabase app database. pytest needs
  `MENTORA_TEST_DATABASE_URL` pointing at a disposable database whose name ends in `_test`;
  browser/live scripts enforce their own `_browser_test` / `_live_test` suffix.
- Run destructive SQL against the app database from a debug loop.
- Run `backend/tests/live/` without explicit human approval — it calls the paid Gemini API.
