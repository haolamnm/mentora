# Deployment runbook (Vercel + Supabase)

This is the procedure for the hosted deployment at `https://mentora-vn.vercel.app`. A run counts as evidence only when its URL and results are recorded in the log at the bottom. The deployment diagram and node descriptions are in Section 7 of [the architecture document](analysis-and-design/software_architecture_document.md).

```
Browser ──HTTPS──▶ one Vercel project (one domain, "Services", beta)
                     ├─ /api/...  → backend  (FastAPI, Python 3.14)
                     └─ other     → frontend (Next.js)
                                   backend ──psycopg, sslmode=require──▶ Supabase PostgreSQL
                                   backend ──HTTPS──▶ Supabase Auth, Supabase Storage, Gemini
Browser ──HTTPS redirect──▶ Supabase Auth (Google sign-in)
Browser ──WSS──▶ Supabase Realtime (study-room presence only)
```

`vercel.json` at the repo root defines the two services and the two rewrites. The
backend receives the original path (`/api/health`), which is what our routes expect.
The browser calls same-origin `/api/...` for all application data, so there is no CORS and no
service-to-service binding. It talks to Supabase directly for exactly two things: the Google
sign-in redirect (Supabase Auth) and the study-room presence channel (Supabase Realtime).
Tables are never reachable from the browser: the Data API is off and the backend owns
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

## 2. Vercel (one project, two services)

1. vercel.com → Add New → Project → import `haolamnm/mentora` (create it under the repo owner's Hobby account).
2. The project name decides the URL. If the name is taken Vercel invents one (we got `mentora-mu-five`), so set the name before the first deploy or add the wanted domain under Settings → Domains. Because `vercel.json` defines services, Vercel imports it as a multi-service project. Name it `mentora-vn` (URL `https://mentora-vn.vercel.app`). Do not pick "Import single project".
3. Environment variables (Production):

   | Name | Value |
   |---|---|
   | `DATABASE_URL` | the Supabase string from step 1.4 |
   | `MENTORA_ORIGIN` | `https://mentora-vn.vercel.app`, exact, no trailing slash. If Vercel assigned a different URL, use the one shown in the dashboard. |
   | `MENTORA_DEMO_AUTH` | `1` enables the synthetic demo accounts next to Google sign-in. Anyone can then sign in as a demo account, so use **no real student data** while it is on. |
   | `SUPABASE_URL`, `SUPABASE_ANON_KEY` | the Supabase project URL and anon key; the API uses them to verify sign-in tokens |
   | `NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_ANON_KEY` | the same two values for the browser (Google sign-in and presence) |
   | `MENTORA_USE_SUPABASE_STORAGE`, `SUPABASE_SERVICE_ROLE_KEY`, `SUPABASE_STORAGE_BUCKET` | `1`, the service-role key and `course-resources` to keep resource PDFs in Supabase Storage. Without them the API stores files on local disk (`MENTORA_RESOURCE_DIR`, default `backend/var/resources`), which is meant for development; a serverless function's disk is not durable. |
   | `MENTORA_AI_PROVIDER`, `MENTORA_GEMINI_API_KEY`, `MENTORA_AI_MODEL` | optional. Unset means AI is "unavailable", which is the safe default. |

4. Deploy. **Save the variables first**: a deployment built without `DATABASE_URL` falls back to `127.0.0.1:55440`, aborts at startup and every `/api` call returns 500 `FUNCTION_INVOCATION_FAILED` (we hit this). Variables only apply to new deployments, so redeploy after changing them (`vercel redeploy <deployment-url>`).
   CLI alternative that keeps the password out of the terminal history and chat: `grep '^DATABASE_URL=' .env.local | cut -d= -f2- | vercel env add DATABASE_URL production --sensitive` (same for the other two). Never run `vercel env pull` over a hand-written `.env.local`.
5. Do Supabase step 1.5 after the first request has created the `mentora_app` role.
6. Preview deployments use other hostnames, and the API rejects their writes (403 "Origin not allowed"). That is expected; test on the production URL.

How startup works: each cold start runs the FastAPI lifespan, which applies only the *pending* files of `backend/migrations/`. Applied files are recorded by name and checksum in `schema_migrations`, so booting an up-to-date database runs no DDL and takes no table locks. Each pending file runs in its own transaction under a database advisory lock, with a 5 s `lock_timeout` and a few retries, so simultaneous boots take turns and can no longer deadlock with in-flight requests (SCRUM-103; covered by `tests/test_migrate.py` and `tests/test_migrate_contention.py`). The first boot after this change replays every file once (production had no ledger yet).

## Before a demo, and backups

1. **Wake the database.** The free plan pauses a project after about a week with little use, and then every `/api` call returns 500. This happened on 2026-12-24. Open the project in the Supabase dashboard and choose **Restore project**. Do this at least a day before a demo and open the site daily until then.
2. **Measure:** `uv run --project backend python backend/tests/campaign/hosted.py --record` (reads only).
3. **Back up** before each release and each demo. We do not count on automatic backups on the free plan. Keep the file outside Git, because it contains personal data:
   `pg_dump -Fc "$DATABASE_URL" -n public -f mentora-backup.dump`
4. **Restore** into a new, empty database, never over the running one: `pg_restore --no-owner --exit-on-error -d "$NEW_DATABASE_URL" mentora-backup.dump`. NT-11 repeats dump and restore on a local database and compares every table, index and access rule.

5. **Merge so that Vercel deploys.** On the Hobby plan, Vercel blocks a deployment whose commit author is not the owner of the project. This happened when a teammate merged PR #129. After the teammate's approval, the owner merges, or the owner deploys the new `main` with `vercel deploy --prod`. Check with `vercel ls mentora`.
6. On 2026-12-24 the hosted project had no AI variables and no storage variables. AI is therefore off there, and uploaded files do not last. Add them (table in section 2) before showing these features on the hosted site.

## 3. Verify (record results below)

1. `https://mentora-vn.vercel.app/api/health` returns `{"status":"ok",...}`.
2. Open `/learn`, sign in as `learner-tri`, search mentors, book a slot, open the workspace, save a note.
3. DevTools → Application → Cookies: `mentora_session` is `HttpOnly`, `Secure`, `SameSite=Strict`.
4. Supabase → Table Editor shows the new booking row.

## Read-only production smoke (no writes)

`backend/tests/e2e/prod_smoke.py` checks the deployed URL without touching the database or creating data. Install Chromium once, then run the smoke:

```bash
uv run --project backend playwright install chromium
uv run --project backend python backend/tests/e2e/prod_smoke.py
```

It asserts: `/api/health`, `/api/auth/config`, demo login (when `demo_enabled`), the `mentora_session` cookie is `HttpOnly; Secure; SameSite=Strict`, `/api/me` plus read-only mentor/slot/booking reads, a non-admin queue call is 403, a write from a foreign `Origin` is 403, and the learner credential/admin pages show their safe panels. Screenshots go to `%TEMP%/mentora-prod-smoke` unless `MENTORA_PROD_SMOKE_OUT` is set.

**Never run `pytest` against production.** The suite truncates application tables; `backend/tests/conftest.py` refuses a remote database unless `MENTORA_ALLOW_REMOTE_TEST_DB=1` is set for a dedicated test project. Write smoke against the shared demo DB is deliberately not done; use a separate Supabase project or the local stack.

The app does not expose its deployment SHA. Check the Vercel deployment before treating a smoke run as evidence for a specific commit.

## Known risks

- **Services is beta** on Vercel. If the build rejects the config, check the build log first; the fallback is a container host (see PR #50's Dockerfile in git history).
- **Connections:** on Vercel the API opens one short-lived connection per transaction. Many serverless instances at once can exhaust the Supabase session pooler. Fine for a class demo, not for load. `MENTORA_DB_POOL=1` would let one instance reuse its connection. Try it only after measuring the site without it, and keep it only if the site gets faster without connection errors. A long-running server sets a larger `MENTORA_DB_POOL`: without it, constant use used up the local ports of the test computer (BUG-13).
- **Cold starts:** the first request after idle took about 8 s (connect to Supabase plus the migration check). The functions run in Tokyo (`hnd1`, set in `vercel.json`), next to the database. Before 2026-12-24 they ran in Washington (`iad1`): `hkg1` in the response header is only the entry point, the second part names the function region. A search then took 3.8 s.
- **Uploads:** Vercel limits a request to a function to 4.5 MB by default ([limits](https://vercel.com/docs/functions/limitations)), while Mentora accepts course files up to 50 MB. Larger files are expected to fail on the hosted address; this was not tested.
- Re-check free-tier limits (Vercel Hobby is non-commercial; Supabase Free pauses) before relying on them.

## Evidence log

| Date | Who | URL | Steps 1–4 passed | Notes |
|---|---|---|---|---|
| 2026-11-15 | Hao Lam, Claude Code assisting | https://mentora-vn.vercel.app | Steps 1, 3 and the RLS read path passed; booking and note saving in the browser not yet done | `/api/health` 200 (`demo_auth: true`); login cookie is `HttpOnly; Secure; SameSite=strict`; `/api/me`, `/api/mentors` (1 mentor, 9 slots), `/api/slots`, `/api/bookings` (empty, via `SET ROLE mentora_app`) return 200; a write with a foreign `Origin` returns 403; `/learn` 200. First deploy failed until the env vars were saved (see step 2.4) and the role grant was applied. |
| 2026-11-18 | Duc Nguyen (AI agent assisting) | https://mentora-vn.vercel.app | Read-only smoke passed; write smoke deliberately not run on the shared demo DB | `/api/health` 200 (`demo_auth: true`); demo login lands on `/discover`; cookie `HttpOnly; Secure; Strict`; `/api/me` role `learner`; mentors/slots/bookings reads 200; non-admin queue 403; foreign-Origin login 403; learner `/credentials` and `/admin` safe panels; no page errors. Local write smoke on `main`: booking → workspace → note → complete; save/cancel after complete 409; mentor read 200; outsider 404; credential submit → approve → public badge `verified`. Deployment SHA not exposed by the app. |

## FG2 schema update on the shared Supabase database (2026-11-28)

Applied to the linked Supabase project in order, as the same additive SQL committed in
`backend/migrations/`:

1. `010_mentor_profile_details.sql` — stored `headline`, `experience`, `languages`.
2. `011_mentor_track_record.sql` — completed-session aggregate function and indexes.
3. `012_connections.sql` — connections table, live-pair unique index, RLS, and the
   server-owned `mentor_is_published` helper. This file came from PR #121. When #121
   was integrated through PR #122, `main` kept PR #119's `010_connections.sql` instead
   (same table and columns, different policy names) and did not include this file.
   `012_connections_reconcile.sql` drops the five #121 policies and `mentor_is_published`
   on the first cold start of a deployment that contains PR #122, so only #119's
   policies remain. The test `test_reconcile_drops_the_hosted_duplicate_connection_policies`
   replays exactly this hosted state. The stale `012_connections.sql` row in
   `schema_migrations` is harmless because the runner only applies files that exist.

The matching checksums were also written to `schema_migrations`, so the next FastAPI
cold start sees them as applied and does not replay DDL. Read-only checks confirmed
three new profile columns, the connections table with five policies, both functions,
and a real `mentor_track_record('mentor-hao')` returning zeroes (the shared project has
no stored completed sessions). A transaction-scoped `mentora_app` insert/select was
rolled back, proving the RLS insert policy works without leaving test data.

This section records the schema step only; the code reaches production with the next Vercel deployment of `main`.

Whiteboard v2 is stored in the existing `workspace_versions.whiteboard` JSONB column.
No Supabase DDL is required: the API normalizes legacy `{strokes:[…]}` snapshots on
read and persists `{version:2, background, elements}` on the next save. Zoom/pan are
per-user tab state and are never sent to Supabase.

## Schema drift on the shared Supabase database (found 2026-11-16)

The first deploy of `main` after the data lane's import crashed at startup (`column "subjects" does not exist`, then `infinite recursion detected in policy`, then a strict response model rejecting extra columns). Cause: Supabase held a `mentor_profiles` shape that no repo migration creates (uuid `id`, `publication_state`/`review_state`, subjects in a join table, 420 imported rows, plus a `users_read` policy that reads `mentor_profiles`).

- `003_mentor_profile_compat.sql` (sorts between `003_auth_identity` and `004`) adds the columns `main` expects, backfills subjects once from `mentor_profile_subjects`, replaces the recursive write policy with a `SECURITY DEFINER` mentor check, and keeps `publication_state` in step with `published`. It does not change `review_state`, so the data lane's review gate still applies. All 420 imported mentors are `draft`/`pending`, so none is discoverable until approved.
- `tests/test_prod_schema_compat.py` rebuilds that shape inside a rolled-back transaction.
- **Before deploying a migration change, replay it on the real schema:** `supabase db dump --linked --schema public -f /tmp/prod.sql`, load it into a scratch database, then run the app against it. Migrations alone passed there; the recursion and extra-column failures only showed up when the app ran.
- Schema changes to the shared database must go through `backend/migrations/`, not the Supabase dashboard, or `main` and production diverge again.
