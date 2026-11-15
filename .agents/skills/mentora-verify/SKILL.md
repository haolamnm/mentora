---
name: mentora-verify
description: Launch the real Mentora stack (PostgreSQL in Docker, FastAPI on :8039, Next.js on :3039) and drive it like a user with curl or Playwright to prove a change works, capturing evidence. Use before claiming a UI/API change is done, when asked to "run the app", "check it works", or to reproduce a bug end to end.
---

# Verify Mentora in the running app

## Doctor (read-only, run first)
```bash
docker compose ps                                   # mentora-sprint4-db-1 healthy?
curl -sf http://127.0.0.1:8039/api/health           # {"status":"ok",...,"demo_auth":true}
lsof -nP -iTCP:8039 -iTCP:3039 -sTCP:LISTEN         # who owns the ports?
```
If ports are owned by someone else's process, do not kill it — ask, or use the isolated rehearsal below.

## Launch
- Everything: `bash scripts/dev.sh` (DB → `uv sync` → frontend build → API → `next start`). Ready when it prints `Open http://127.0.0.1:3039/learn`. Ctrl-C stops only what it started; the DB keeps running.
- Dev loop instead: `docker compose up -d --wait db`, then
  `cd backend && DATABASE_URL=postgresql://postgres@127.0.0.1:55440/mentora_s4 MENTORA_DEMO_AUTH=1 uv run uvicorn mentora.main:app --reload --port 8039`
  and `cd frontend && bun run dev`.
- Migrations and demo seed run automatically on API start. Demo accounts: `learner-tri`, `learner-minh`, `mentor-hao`.

## Drive
- API: `curl -c /tmp/m.jar -H 'Content-Type: application/json' -d '{"user_id":"learner-tri"}' http://127.0.0.1:8039/api/demo/login`, then `curl -b /tmp/m.jar http://127.0.0.1:8039/api/slots`. Contract: http://127.0.0.1:8039/docs.
- Browser: existing Playwright scripts are the harness —
  `backend/tests/e2e/browser_booking.py` (PA3 booking) and `browser_learning.py` (discovery → booking → workspace → revision; run against `tests/e2e/run_learning_rehearsal.py`, an isolated DB with a fake AI provider). Prefer `get_by_role`/`get_by_label` selectors.

## Evidence
Capture the action and the resulting state: the HTTP response or screenshot **and** the DB side effect
(`docker compose exec db psql -U postgres -d mentora_s4 -c "SELECT …"`). Put screenshots under
`/tmp/mentora-evidence/` and attach the relevant ones to the PR. Label fake-provider output as such.

## Never
- Point tests or rehearsal scripts at `mentora_s4` (the demo DB). Tests use `mentora_pa3_test`; scripts refuse other names.
- Run `backend/tests/live/` without explicit human approval — it calls the paid Gemini API.
- `docker compose down -v` (deletes the shared volume).
