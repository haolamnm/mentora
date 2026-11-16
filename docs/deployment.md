# Deployment runbook (Vercel + Supabase)

Status: **procedure, not evidence.** Nothing here counts as deployed until someone
runs it and records the URL and results in the log at the bottom.

```
Browser ──HTTPS──▶ one Vercel project (one domain, "Services", beta)
                     ├─ /api/*  → backend  (FastAPI, Python 3.14)
                     └─ /*      → frontend (Next.js)
                                   backend ──psycopg, sslmode=require──▶ Supabase (PostgreSQL)
```

`vercel.json` at the repo root defines the two services and the two rewrites. The
backend receives the original path (`/api/health`), which is what our routes expect.
The browser only ever calls same-origin `/api/...`, so there is no CORS and no
service-to-service binding. The browser never talks to Supabase: the backend owns
identity, row-level security and transactions. Secrets live only in the Vercel and
Supabase dashboards, never in git.

## 1. Supabase (database)

1. supabase.com → New project. Name `mentora`, pick the region closest to your Vercel region, and save the database password.
2. **Project Settings → Data API**: turn it **off**. Our tables are in `public`, and Supabase would otherwise expose them over REST. All access must go through FastAPI.
3. **Connect** → copy the **Session pooler** string (port 5432, user `postgres.<project-ref>`). It works over IPv4. Avoid the Transaction pooler (6543): psycopg's prepared statements break there.
4. Build the API's `DATABASE_URL`:
   `postgresql://postgres.<ref>:<URL-ENCODED-PASSWORD>@<pooler-host>:5432/postgres?sslmode=require`
5. After the API has started once (step 2.5), run `GRANT mentora_app TO postgres;` in the **SQL Editor** (or `supabase db query --remote --yes "GRANT mentora_app TO postgres"`). This lets the app run `SET LOCAL ROLE mentora_app` for row-level security. Verified on Supabase: before the grant `pg_has_role('postgres','mentora_app','SET')` was false, after it true.
6. Free projects pause after about a week of inactivity. Wake yours before a demo.

### Local development

There is no local PostgreSQL or Docker compose file. Copy `backend/.env.example` to
`backend/.env` and paste the **Session pooler** string from step 1.3. The direct
`db.<ref>.supabase.co` host is IPv6-only and times out on many home networks; the
pooler is the one that works everywhere. `scripts/dev.py` refuses to start without
`DATABASE_URL`. Tests use a second, disposable database on the same project whose
name ends in `_test` (`MENTORA_TEST_DATABASE_URL`), never the app database.

### Supabase Auth (Google)

The browser signs in through Supabase Auth; the backend verifies the access token
and maps the Supabase subject to the app `users` row. Enable the provider once:

1. Supabase → **Authentication → Providers → Google**: enable it and paste the
   Google OAuth client ID/secret. The callback shown by Supabase is
   `https://<project-ref>.supabase.co/auth/v1/callback`.
2. Google Cloud Console → the same OAuth client → **Authorized redirect URIs**:
   add that Supabase callback URL exactly. Without it Google returns
   `Error 400: redirect_uri_mismatch` before the consent screen, even though the
   Supabase provider is enabled.
3. Supabase → **Authentication → URL Configuration**: Site URL
   `http://127.0.0.1:3039`; Redirect URLs add
   `http://127.0.0.1:3039/auth/callback` and the production
   `https://mentora-vn.vercel.app/auth/callback`.
4. Backend env: `SUPABASE_URL`, `SUPABASE_ANON_KEY`.
   Frontend env: `NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_ANON_KEY`.
5. Verify `GET /auth/v1/settings` (with the `apikey` header) reports
   `"google": true`. The login page then uses Supabase Auth.

Until step 1 is done, `/api/auth/config` reports
`supabase_google_enabled: false` and the login page keeps using the
backend-owned Google OAuth fallback. The backend also exposes that fallback for
local rehearsal; both flows create the same app `users`/RLS identity, but the
Supabase flow stores the Google identity in `auth.users` instead of `identities`.

### CI test database

Create a separate database on the same Supabase project, for example
`mentora_pa3_test`, and add its **session-pooler** URL as the repository secret
`MENTORA_TEST_DATABASE_URL` (Settings → Secrets and variables → Actions). The
suite resets that database, so CI serializes the backend job and refuses to run
without the secret. Never point the secret at the app database. Creating the
database needs the `postgres` role, which the session pooler user has; the pytest
session also creates it if it is missing.

## 2. Vercel (one project, two services)

1. vercel.com → Add New → Project → import `haolamnm/mentora` (create it under the repo owner's Hobby account).
2. The project name decides the URL. If the name is taken Vercel invents one (we got `mentora-mu-five`), so set the name before the first deploy or add the wanted domain under Settings → Domains. Because `vercel.json` defines services, Vercel imports it as a multi-service project. Name it `mentora-vn` (URL `https://mentora-vn.vercel.app`). Do not pick "Import single project".
3. Environment variables (Production):

   | Name | Value |
   |---|---|
   | `DATABASE_URL` | the Supabase string from step 1.4 |
   | `MENTORA_ORIGIN` | `https://mentora-vn.vercel.app`, exact, no trailing slash. If Vercel assigned a different URL, use the one shown in the dashboard. |
   | `MENTORA_DEMO_AUTH` | `1` only while real sign-in (SCRUM-57) does not exist. Anyone can then sign in as a synthetic account, so use **no real student data**. |
   | `MENTORA_AI_PROVIDER`, `MENTORA_GEMINI_API_KEY`, `MENTORA_AI_MODEL` | optional. Unset means AI is "unavailable", which is the safe default. |

4. Deploy. **Save the variables first**: a deployment built without `DATABASE_URL` now fails fast at startup (`backend/mentora/core/config.py`), and every `/api` call returns 500 `FUNCTION_INVOCATION_FAILED`. Variables only apply to new deployments, so redeploy after changing them (`vercel redeploy <deployment-url>`).
   CLI alternative that keeps the password out of the terminal history and chat: `grep '^DATABASE_URL=' .env.local | cut -d= -f2- | vercel env add DATABASE_URL production --sensitive` (same for the other two). Never run `vercel env pull` over a hand-written `.env.local`.
5. Do Supabase step 1.5 after the first request has created the `mentora_app` role.
6. Preview deployments use other hostnames, and the API rejects their writes (403 "Origin not allowed"). That is expected; test on the production URL.

How startup works: each cold start runs the FastAPI lifespan, which applies `backend/migrations/` under a database advisory lock, so several instances starting together take turns (covered by `tests/test_migrate.py`).

## 3. Verify (record results below)

1. `https://mentora-vn.vercel.app/api/health` returns `{"status":"ok",...}`.
2. Open `/learn`, sign in as `learner-tri`, search mentors, book a slot, open the workspace, save a note.
3. DevTools → Application → Cookies: `mentora_session` is `HttpOnly`, `Secure`, `SameSite=Strict`.
4. Supabase → Table Editor shows the new booking row.

## Known risks

- **Services is beta** on Vercel. If the build rejects the config, check the build log first; the fallback is a container host (see PR #50's Dockerfile in git history).
- **Connections:** the API keeps a small per-process pool (max 4 connections). Many serverless instances at once can still exhaust the Supabase session pooler. Fine for a class demo, not for load.
- **Every `/api/*` route returns 500 `FUNCTION_INVOCATION_FAILED` while `/` is 200:** the function cannot start. Check that the Vercel `DATABASE_URL` is set and uses the **session pooler** (the direct `db.<ref>.supabase.co` host is IPv6-only and is not reachable from every Vercel region). Redeploy after changing variables.
- **Cold starts:** the first request after idle took about 8 s (connect to Supabase plus the migration check). Functions ran in `hkg1` (Hong Kong) against a Tokyo database, so no region change was needed.
- Re-check free-tier limits (Vercel Hobby is non-commercial; Supabase Free pauses) before relying on them.

## Evidence log

| Date | Who | URL | Steps 1–4 passed | Notes |
|---|---|---|---|---|
| 2026-11-15 | Hao Lam, Claude Code assisting | https://mentora-vn.vercel.app | Steps 1, 3 and the RLS read path passed; booking and note saving in the browser not yet done | `/api/health` 200 (`demo_auth: true`); login cookie is `HttpOnly; Secure; SameSite=strict`; `/api/me`, `/api/mentors` (1 mentor, 9 slots), `/api/slots`, `/api/bookings` (empty, via `SET ROLE mentora_app`) return 200; a write with a foreign `Origin` returns 403; `/learn` 200. First deploy failed until the env vars were saved (see step 2.4) and the role grant was applied. |
