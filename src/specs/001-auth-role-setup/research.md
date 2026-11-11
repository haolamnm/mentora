# Phase 0 Research: Google SSO Authentication & Role Onboarding

**Feature**: [spec.md](./spec.md) | **Plan**: [plan.md](./plan.md)

Each entry follows *Decision / Rationale / Alternatives considered*.

---

## R1. Session transport: HTTP-only SameSite=Lax cookie vs `Authorization: Bearer` header  *(ticket design question 1)*

**Decision**: Carry the session JWT in a single cookie `mentora_session` with
`HttpOnly; Secure; SameSite=Lax; Path=/; Max-Age=3600`. Protect it with three
layers of CSRF defence:

1. **OAuth `state` + PKCE + nonce** on the Google round-trip (login CSRF / code injection).
2. **SameSite=Lax** — browsers do not attach the cookie to cross-site sub-requests
   (`fetch`, form `POST`, iframes); only to top-level `GET` navigations, which are
   side-effect free in our API.
3. **Origin check** on every state-changing request (`POST/PUT/PATCH/DELETE`): the
   `Origin` header (falling back to `Referer`) must equal `FRONTEND_ORIGIN`, otherwise
   `403 csrf_failed`. Applied as an ASGI middleware in FastAPI so no route can forget it.

`Secure` is controlled by `COOKIE_SECURE` (default `true`); it is set to `false`
only for `http://localhost` development.

**Rationale**:

- UC-01 and Constitution Principle 5 require "JWT in HTTP-only cookie (no localStorage)".
  A Bearer header would force the token into JS-reachable storage, so any XSS would
  exfiltrate a reusable credential. An HttpOnly cookie cannot be read by script.
- **Next.js SSR**: Server Components, `proxy.ts` and route guards run on the server
  and only see what the browser sends automatically — cookies. With a Bearer token
  the first server render of `/mentee` could not know who the user is, causing
  flashes of unauthenticated UI and client-only guards. With a cookie, `proxy.ts`
  makes an optimistic check and the page's server-side DAL calls `GET /api/auth/me`
  forwarding the cookie, so the very first HTML is already role-correct.
- Cookies re-introduce CSRF risk, which is why SameSite=Lax is paired with the
  Origin check. `Lax` (not `Strict`) is needed because Google redirects the browser
  back to `/api/auth/google/callback` with a cross-site top-level navigation; with
  `Strict` the short-lived OAuth-state cookie would be withheld and every login would fail.
- The Origin check was chosen over a **double-submit token** because every browser
  we target sends `Origin` on cross-origin and same-origin `POST`s, it needs no extra
  client plumbing (no token endpoint, no header injection in every `fetch`), and our
  frontend and API are served from one origin through the Next.js rewrite. It covers
  older browsers or edge cases where SameSite is not honoured.
- Same-origin deployment: the browser only ever talks to the Next.js origin;
  `/api/*` is rewritten to FastAPI. The cookie is therefore first-party, which also
  keeps it working under third-party-cookie blocking (Safari ITP, Chrome).

**Alternatives considered**:

- *Bearer token in `localStorage`* — rejected: XSS-exfiltratable, invisible to SSR, forbidden by UC-01.
- *Bearer token in memory + refresh cookie* — rejected: more moving parts (refresh rotation) for no benefit when the API is same-origin.
- *SameSite=Strict* — rejected: breaks the OAuth redirect back from Google and deep links from email.
- *SameSite=None* — rejected: needlessly exposes the cookie cross-site.
- *Double-submit CSRF token* — viable; rejected in favour of the simpler Origin check (documented as a fallback if we ever need to accept requests without `Origin`).

---

## R2. Redirect choreography for first-time vs returning users  *(ticket design question 2)*

**Decision**: The backend is the single source of truth for "where next", returned
as `redirect_to` (JSON endpoints) or as a `303 Location` (OAuth callback):

| Situation at sign-in | Session cookie | Destination |
| --- | --- | --- |
| Google/dev identity is new | issued (`status=pending`) | `/onboarding` (with `?next=` carried along if present) |
| Existing user, `pending` (abandoned onboarding) | issued | `/onboarding` |
| Existing user, `active`, safe `next` for their role | issued | `next` |
| Existing user, `active`, no / unsafe `next` | issued | role dashboard: `/mentee`, `/mentor`, `/admin` |
| Existing user, `suspended` | **not issued** (any old one cleared) | `/suspended` |
| OAuth error / state mismatch / invalid token | none | `/login?error=oauth_failed` (`400` for JSON) |

After onboarding the API re-issues the cookie (new role/status claims) and returns
`redirect_to` = safe `next` or the new role's dashboard.

`next` is accepted only if it is a relative path starting with a single `/`, does
not start with `//` or `/api`, contains no backslash or control characters, and does
not point into another role's area (`/mentee`, `/mentor`, `/admin` prefixes). This
prevents open redirects and pointless bounces via `/forbidden`.

On the Next.js side:

- `src/proxy.ts` (Next 16's renamed Middleware) runs before protected routes
  (`/mentee`, `/mentor`, `/admin`, `/onboarding`). It performs only the
  *optimistic* check recommended by the Next.js auth guide: no cookie →
  `307 /login?next=<path+query>`. It never decodes or trusts the JWT.
- Each protected page calls the server DAL `requireRole(...)`, which calls
  `GET /api/auth/me` with the cookie and redirects: `401` → `/login?next=`,
  `account_suspended` → `/suspended`, `pending` → `/onboarding`, wrong role →
  `/forbidden`. Checks live in pages (not only layouts) because layouts do not
  re-render on client navigation.
- `/login` and `/onboarding` also call `/api/auth/me` so a signed-in active user
  opening `/login` is sent to their dashboard, and an active user opening
  `/onboarding` is sent to their dashboard. Because `/login` only redirects after
  the server confirms the session, a stale/expired cookie cannot create a loop.

**Rationale**: Centralising the decision in the backend keeps the Google callback
(which never touches React) and the JSON endpoints consistent, and keeps the
frontend dumb. Re-reading status on every request (not trusting JWT claims for
authorization) means suspension takes effect immediately (SC-005).

**Alternatives considered**: Frontend-only routing based on decoded JWT claims —
rejected because claims can be stale for up to 60 minutes and the frontend would
need the signing secret.

---

## R3. Google sign-in mechanism: server-side Authorization Code + PKCE vs Google Identity Services (GIS) ID-token button

**Decision**: Server-side **OAuth 2.0 Authorization Code flow with PKCE (S256),
`state` and `nonce`**, using `openid email profile` scopes:

1. Browser navigates to `GET /api/auth/google/start?next=/x`.
2. Backend generates `state`, `nonce`, `code_verifier`; stores them plus `next` in a
   short-lived (10 min) signed, HttpOnly, SameSite=Lax cookie `mentora_oauth`
   scoped to `/api/auth/google`; `302` to Google.
3. Google redirects to `GET /api/auth/google/callback?code&state`.
4. Backend verifies `state` matches the cookie (constant-time), exchanges `code` +
   `code_verifier` + client secret at Google's token endpoint, and verifies the
   returned `id_token` with `google-auth` (`verify_oauth2_token`: signature via
   Google certs, `iss`, `aud == GOOGLE_CLIENT_ID`, `exp`) plus `nonce` and `email_verified`.
5. Find-or-create, audit, issue session cookie, `303` to the R2 destination.

The SAD's `POST /api/auth/google-login` contract is also provided: it accepts a
Google ID token (`{ "credential": "<jwt>" }`) — the shape a Cloudflare Worker or a
GIS button would forward — verifies it the same way, and returns JSON with
`redirect_to`. Both paths call the same `complete_login()` service.

**Rationale**: The code flow keeps all tokens off the browser, works without any
third-party JavaScript (no `accounts.google.com/gsi/client` script, smaller CSP,
works with JS disabled), and maps 1:1 to UC-01 step 3 "verifies the token signature
and CSRF state". PKCE + nonce protect against code interception and token replay.

**Alternatives considered**: GIS One-Tap / button only — rejected as the primary
path because it requires loading Google's script, and the `g_csrf_token`
double-submit is specific to its redirect mode; kept compatible via
`POST /api/auth/google-login`. Supabase Auth — rejected because the SAD assigns
token verification and JWT issuance to the FastAPI Auth Module.

---

## R4. JWT format

**Decision**: PyJWT, HS256, secret from `JWT_SECRET` (≥ 32 chars enforced at
startup outside `ENVIRONMENT=development|test`), claims `sub` (user UUID), `role`, `status`, `iat`,
`exp` (60 min), `iss=mentora-api`. Authorization decisions use the database row
re-read on each request; claims are a hint for logging and optimistic UI only.
**Alternatives**: RS256 — unnecessary while one service both signs and verifies.

---

## R5. Database access, RLS and local development

**Decision**: SQLAlchemy 2.0 ORM models mirroring `database/migrations/001_initial_schema.sql`
exactly (tables `roles`, `account_status`, `users`, `profiles`, `audit_logs`). In
PostgreSQL/Supabase the schema is created by the team migrations, not by the ORM.
The API connects with a server-side role and, at the start of every transaction,
runs `select set_config('request.jwt.claim.role', 'service_role', true)` so the
`is_admin()` helper used by `protect_privileged_fields()` and the RLS policies
accept the backend's privileged writes (role/status change during onboarding),
matching how `002_seed_data.sql` runs. For local development and tests (no Docker
or Postgres on the dev machines) `DATABASE_URL=sqlite:///./mentora_dev.db` is
supported: tables are created from the models and lookup rows seeded.

**Rationale**: Reuses the agreed schema without drift; RLS remains the defence in
depth for any direct Supabase Data API access.
**Alternatives**: Separate SQLModel schema or Alembic autogeneration — rejected to
avoid a second, conflicting source of truth.

---

## R6. Next.js 16 specifics (from `node_modules/next/dist/docs`)

- `middleware.ts` is **deprecated** and renamed to `proxy.ts` (export `proxy`);
  used for the optimistic cookie check with a matcher limited to protected paths.
- `cookies()` is async; it is read in Server Components only to forward the cookie
  header to the backend.
- `redirect()` from `next/navigation` is used in Server Components (outside try/catch).
- `/api/:path*` → `${BACKEND_URL}/api/:path*` via `rewrites()` in `next.config.ts`
  makes the API same-origin; `Set-Cookie` and `Location` headers pass through.
- `cacheComponents` (enabled in the UI prototype) is left **off**: every
  authenticated page is per-request dynamic and the auth guide warns that runtime
  data outside `<Suspense>` blocks prerendering; turning it off keeps the guards simple.
