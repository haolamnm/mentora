# Mentora application source

| Path | What |
| --- | --- |
| `backend/` | FastAPI API (Python 3.12, managed with [uv](https://docs.astral.sh/uv/)) |
| `frontend/` | Next.js 16 App Router web app (React 19, Tailwind 4) |
| `specs/001-auth-role-setup/` | Spec Kit artifacts for SCRUM-40 (spec, research, plan, data model, contract, tasks) |
| `../database/migrations/` | Team PostgreSQL/Supabase schema (source of truth for the ORM) |

The browser only ever talks to the Next.js origin. `/api/*` is rewritten by
Next.js to FastAPI, so the `mentora_session` cookie (HttpOnly, Secure,
SameSite=Lax) is first-party. See `specs/001-auth-role-setup/research.md` for
the cookie/CSRF and redirect design decisions.

## Run locally

Prerequisites: Node 20+, `uv`. No Postgres or Docker needed: local
development uses SQLite and seeds demo accounts.

```bash
# Terminal 1 - API on http://127.0.0.1:8000  (docs at /api/docs)
cd src/backend
cp .env.example .env
uv sync
uv run uvicorn app.main:app --reload --port 8000

# Terminal 2 - web on http://localhost:3000
cd src/frontend
cp .env.example .env.local
npm install
npm run dev
```

Open **http://localhost:3000** (use `localhost`, not `127.0.0.1`: it must match
`FRONTEND_ORIGIN` or the CSRF Origin check rejects sign-in).

### Dev sign-in and demo accounts

With `AUTH_DEV_LOGIN_ENABLED=true` the login page shows a dashed **Dev sign-in**
panel. Any new email goes through onboarding; quick-fill buttons use the seeded accounts:

| Email | Role | Status |
| --- | --- | --- |
| `minh.tran.demo@gmail.com` | mentee | active |
| `linh.nguyen.demo@gmail.com` | mentor | active (verified) |
| `thao.le.admin@example.com` | admin | active |
| `suspended.demo@example.com` | mentee | suspended |

Change a status (stand-in for the admin moderation UI):

```bash
cd src/backend
uv run python -m app.cli set-status someone@gmail.com suspended
uv run python -m app.cli list-users
```

Dev sign-in is refused when `ENVIRONMENT=production`: the API will not start.

## Environment variables

### Backend (`src/backend/.env`)

| Variable | Default | Notes |
| --- | --- | --- |
| `ENVIRONMENT` | `development` | `development`, `test`, `staging`, or `production`. Outside dev/test, `JWT_SECRET` must be at least 32 chars and `COOKIE_SECURE` must be true |
| `DATABASE_URL` | `sqlite:///./mentora_dev.db` | Supabase: `postgresql+psycopg://...` |
| `DB_BOOTSTRAP` / `SEED_DEMO_USERS` | `true` | SQLite only: create tables and seed lookups/demo users |
| `GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET` | empty | Google button is disabled until both are set |
| `GOOGLE_REDIRECT_URI` | `${FRONTEND_ORIGIN}/api/auth/google/callback` | Must be registered in Google Cloud |
| `JWT_SECRET` | dev placeholder | `python -c "import secrets; print(secrets.token_urlsafe(48))"` |
| `JWT_TTL_MINUTES` | `60` | Session lifetime |
| `COOKIE_SECURE` | `true` | Set `false` only for `http://localhost` |
| `FRONTEND_ORIGIN` | `http://localhost:3000` | CORS allow-origin and CSRF Origin check |
| `DISPUTE_CONTACT_URL` | `mailto:support@mentora.app?...` | Link on the suspended page and in `403 account_suspended` |
| `AUTH_DEV_LOGIN_ENABLED` | `false` | `true` in `.env.example` for local demos |

### Frontend (`src/frontend/.env.local`)

| Variable | Default | Notes |
| --- | --- | --- |
| `BACKEND_URL` | `http://127.0.0.1:8000` | FastAPI as reachable from the Next.js server (rewrite + server-side `/api/auth/me` checks). Read at build time for rewrites |

## Configure Google OAuth

1. Google Cloud Console > **APIs & Services > OAuth consent screen**: user type
   *External*, scopes `openid`, `email`, `profile`. Add test users while in testing mode.
2. **Credentials > Create credentials > OAuth client ID > Web application**.
   - **Authorized JavaScript origins**: `http://localhost:3000` (and your production web origin).
   - **Authorized redirect URIs**: `http://localhost:3000/api/auth/google/callback`
     (and `https://<prod-web-origin>/api/auth/google/callback`). The callback goes
     through the Next.js origin, not the API port.
3. Put the client ID and secret in `src/backend/.env`, restart the API. The
   button on `/login` becomes active.

Flow: `/api/auth/google/start` stores `state`, `nonce`, and a PKCE verifier in a
10-minute signed HttpOnly cookie and redirects to Google. `/api/auth/google/callback`
checks `state`, exchanges the code, and verifies the ID token with `google-auth`
(signature, issuer, audience, expiry, nonce, `email_verified`). There is no
email-domain restriction. `POST /api/auth/google-login` also accepts a raw
Google ID token (`{"credential": "..."}`) for a Google Identity Services button or the edge worker.

## Supabase / PostgreSQL

1. Apply `database/migrations/001_initial_schema.sql` then `002_seed_data.sql` (see `database/README.md`).
2. Set `DATABASE_URL=postgresql+psycopg://...` and `DB_BOOTSTRAP=false`.
3. The API sets `request.jwt.claim.role = 'service_role'` at the start of every
   transaction (the same mechanism as the seed script), so the RLS policies and the
   `protect_privileged_fields()` trigger permit its writes. Connect with a
   server-side database role; never ship that connection string to the browser.

## Tests

```bash
cd src/backend && uv run pytest                    # API: flows, RBAC, Google (mocked), cookies, CSRF
cd src/frontend && npm run lint && npm run build
```

`specs/001-auth-role-setup/quickstart.md` lists the manual and curl end-to-end scenarios.
