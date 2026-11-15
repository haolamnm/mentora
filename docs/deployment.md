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
5. After the first deploy has started once (step 2.5), open **SQL Editor** and run: `GRANT mentora_app TO postgres;`. This lets the app run `SET LOCAL ROLE mentora_app` for row-level security. Not yet verified on Supabase: if requests fail with "permission denied to set role", look here first.
6. Free projects pause after about a week of inactivity. Wake yours before a demo.

## 2. Vercel (one project, two services)

1. vercel.com → Add New → Project → import `haolamnm/mentora` (create it under the repo owner's Hobby account).
2. Because `vercel.json` defines services, Vercel imports it as a multi-service project. Name it `mentora-vn` (URL `https://mentora-vn.vercel.app`). Do not pick "Import single project".
3. Environment variables (Production):

   | Name | Value |
   |---|---|
   | `DATABASE_URL` | the Supabase string from step 1.4 |
   | `MENTORA_ORIGIN` | `https://mentora-vn.vercel.app`, exact, no trailing slash. If Vercel assigned a different URL, use the one shown in the dashboard. |
   | `MENTORA_DEMO_AUTH` | `1` only while real sign-in (SCRUM-57) does not exist. Anyone can then sign in as a synthetic account, so use **no real student data**. |
   | `MENTORA_AI_PROVIDER`, `MENTORA_GEMINI_API_KEY`, `MENTORA_AI_MODEL` | optional. Unset means AI is "unavailable", which is the safe default. |

4. Deploy.
5. Do Supabase step 1.5 now, then redeploy once.
6. Preview deployments use other hostnames, and the API rejects their writes (403 "Origin not allowed"). That is expected; test on the production URL.

How startup works: each cold start runs the FastAPI lifespan, which applies `backend/migrations/` under a database advisory lock, so several instances starting together take turns (covered by `tests/test_migrate.py`).

## 3. Verify (record results below)

1. `https://mentora-vn.vercel.app/api/health` returns `{"status":"ok",...}`.
2. Open `/learn`, sign in as `learner-tri`, search mentors, book a slot, open the workspace, save a note.
3. DevTools → Application → Cookies: `mentora_session` is `HttpOnly`, `Secure`, `SameSite=Strict`.
4. Supabase → Table Editor shows the new booking row.

## Known risks

- **Services is beta** on Vercel. If the build rejects the config, check the build log first; the fallback is a container host (see PR #50's Dockerfile in git history).
- **Connections:** the API opens one short-lived connection per request. Many serverless instances at once can exhaust the Supabase session pooler. Fine for a class demo, not for load.
- **Cold starts** add a second or two, mostly the migration check on first request.
- Re-check free-tier limits (Vercel Hobby is non-commercial; Supabase Free pauses) before relying on them.

## Evidence log

| Date | Who | URL | Steps 1–4 passed | Notes |
|---|---|---|---|---|
| | | | | |
