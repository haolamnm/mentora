# Quickstart: Google SSO Authentication & Role Onboarding

Full instructions (env vars, Google console setup) live in `src/README.md`.

## Run locally (dev sign-in, SQLite)

```bash
# Terminal 1 — API on :8000
cd src/backend
cp .env.example .env          # defaults: SQLite, dev login on, COOKIE_SECURE=false
uv sync
uv run uvicorn app.main:app --reload --port 8000

# Terminal 2 — web on :3000
cd src/frontend
cp .env.example .env.local    # BACKEND_URL=http://127.0.0.1:8000
npm install
npm run dev
```

Open http://localhost:3000 — always use `localhost` (it must equal `FRONTEND_ORIGIN`).

## Validation scenarios

| # | Scenario | Steps | Expected |
| --- | --- | --- | --- |
| Q1 | First-time user (US1) | `/login` → Dev sign-in `new.user@gmail.com` → choose Mentee + High school | `/onboarding` then `/mentee` greeting |
| Q2 | Returning user + deep link (US2) | Sign out, open `/mentee` | `/login?next=%2Fmentee`; after sign-in back on `/mentee`, no onboarding |
| Q3 | Wrong role (US3) | As mentee open `/admin` | `/forbidden` page; `GET /api/admin/overview` → 403 `forbidden_role` |
| Q4 | Suspended (US4) | Dev sign-in as seeded `suspended.demo@example.com` | `/suspended` page with dispute link; no cookie set |
| Q5 | Suspended mid-session (US4) | Sign in as a mentee, then `uv run python -m app.cli set-status <email> suspended`, reload `/mentee` | `/suspended` |
| Q6 | OAuth failure (US5) | Open `/login?error=oauth_failed` | Red "Sign-in failed, please try again" banner |
| Q7 | Sign out (US5) | Click Sign out | `/login`; `GET /api/auth/me` → 401 |
| Q8 | Admin | Dev sign-in as seeded `thao.le.admin@example.com` | `/admin` overview with user counts |

## Curl smoke test (through the Next.js rewrite)

```bash
J=$(mktemp); O='Origin: http://localhost:3000'
curl -s -c $J -b $J -H "$O" -H 'content-type: application/json' \
  -d '{"email":"curl.user@gmail.com","name":"Curl User"}' http://localhost:3000/api/auth/dev-login
curl -s -c $J -b $J -H "$O" -H 'content-type: application/json' \
  -d '{"role":"mentee","school_level":"university"}' http://localhost:3000/api/auth/onboarding
curl -s -b $J http://localhost:3000/api/mentee/dashboard        # 200
curl -s -b $J -o /dev/null -w '%{http_code}\n' http://localhost:3000/api/admin/overview   # 403
```

## Automated tests

```bash
cd src/backend && uv run pytest
cd src/frontend && npm run lint && npm run build
```
