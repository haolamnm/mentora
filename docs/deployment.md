# Deployment runbook (Vercel + Supabase + container host)

Status: **procedure, not evidence.** Nothing here counts as deployed until someone
runs it and records the URLs and the check results at the bottom.

```
Browser ──HTTPS──▶ Vercel (Next.js, frontend/)
                     │  rewrite /api/*  (API_ORIGIN, same-origin cookies)
                     ▼
                   Render or Cloud Run (FastAPI container, backend/Dockerfile)
                     │  psycopg, sslmode=require
                     ▼
                   Supabase (PostgreSQL, used as a plain database)
```

Rules that keep the architecture intact: the browser never talks to Supabase
(the backend owns identity, RLS and transactions), and secrets live only in each
host's dashboard, never in git.

Do the steps in this order. Vercel and the API each need the other's URL, so pick
names first: the Vercel project name fixes its URL (`https://<name>.vercel.app`).

## 1. Supabase (database)

1. supabase.com → New project. Name `mentora`, region closest to the API host, save the database password.
2. **Project Settings → Data API**: turn the Data API **off**. Our tables live in `public`, and Supabase would otherwise expose them over REST to the `anon` key. All access must go through FastAPI.
3. **Connect** button → copy the **Session pooler** string (port 5432, user `postgres.<project-ref>`). It works over IPv4, which free container hosts need. Do not use the Transaction pooler (port 6543): psycopg's prepared statements break there.
4. Build the value for the API's `DATABASE_URL`:
   `postgresql://postgres.<ref>:<URL-ENCODED-PASSWORD>@<pooler-host>:5432/postgres?sslmode=require`
5. After the API's first successful start (step 2), open **SQL Editor** and run once:
   `GRANT mentora_app TO postgres;`
   This lets the app run `SET LOCAL ROLE mentora_app` for row-level security. Re-run the health check afterwards. (Not yet verified on Supabase; if requests fail with "permission denied to set role", this is the step to look at.)
6. Free projects pause after about a week without activity. Wake it before a demo.

## 2. API container (pick one host)

The image is `backend/Dockerfile`: pinned base, non-root, migrations run at startup, listens on `$PORT`.

**Render** (no card needed at the time of writing; free instances sleep, so the first request after idle is slow):
1. render.com → New → Web Service → connect `haolamnm/mentora`.
2. Language **Docker**, **Root Directory `backend`**, Dockerfile path `Dockerfile`, health check path `/api/health`.
3. Environment variables below. Deploy.

**Google Cloud Run** (needs a billing account; scales to zero, faster wake-up):
`gcloud run deploy mentora-api --source backend --region <region> --allow-unauthenticated --set-env-vars ...`

Environment variables:

| Name | Value |
|---|---|
| `DATABASE_URL` | the Supabase string from step 1.4 |
| `MENTORA_ORIGIN` | `https://<vercel-name>.vercel.app` (exact, no trailing slash) |
| `MENTORA_DEMO_AUTH` | `1` only while real sign-in (SCRUM-57) is not built. Anyone can then sign in as a synthetic account, so use **no real student data**. Set `0` once real auth ships. |
| `MENTORA_AI_PROVIDER`, `MENTORA_GEMINI_API_KEY`, `MENTORA_AI_MODEL` | optional; leave unset and AI stays "unavailable" (safe default) |

Check: `curl https://<api-host>/api/health` returns `{"status":"ok",...}`. Then do step 1.5.

## 3. Vercel (frontend)

1. vercel.com → Add New → Project → import `haolamnm/mentora`. Create it under the repo owner's account.
2. **Root Directory `frontend`**. Framework Next.js (bun is picked up from `bun.lock`). Set the project name chosen above.
3. Environment variable `API_ORIGIN` = `https://<api-host>` (no trailing slash, no `/api`). It is read at **build** time, so change it only with a redeploy.
4. Deploy, then confirm `MENTORA_ORIGIN` on the API equals the final Vercel URL (redeploy the API if you changed it).
5. Preview deployments use other hostnames, and the API rejects their writes (403 "Origin not allowed"). That is expected; test on the production URL.

## 4. Verify (record the results below)

1. `https://<vercel>/api/health` through the rewrite returns `status: ok`.
2. Open `https://<vercel>/learn`, sign in as `learner-tri`, search mentors, book a slot, open the workspace, save a note.
3. DevTools → Application → Cookies: `mentora_session` is `HttpOnly`, `Secure`, `SameSite=Strict`.
4. Supabase → Table Editor shows the new booking row.

## Cost and limits (re-check before relying on them)

Free tiers change. Confirm current limits for Vercel Hobby (non-commercial use only), Supabase Free (pausing, database size) and the API host (sleep, hours) on each pricing page.

## Evidence log

| Date | Who | Frontend URL | API URL | Steps 1–4 passed | Notes |
|---|---|---|---|---|---|
| | | | | | |
