# Mentora software architecture
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

Version 3.0, 2026-11-28. This document describes the source code on `main` after PRs #118–#122 (connections, Study-Desk UI, stored mentor profiles, whiteboard v2). Every box and arrow below names a real module, route, table or service. When the code changes, this document changes in the same pull request.

## 1. Scope and functional coverage
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

Mentora connects learners (secondary school, high school and university) with peer mentors. All nine functional groups (FG) run end to end. PA4 grades FG1 Authentication and FG2 Discovery, so the component views in Sections 5 and 6 focus on them and on the booking and learning code they hand over to.

| FG | Backend package | Frontend routes | Main tables |
| --- | --- | --- | --- |
| FG1 Authentication and roles | `features/auth/`, `core/security.py`, `core/supabase_auth.py` | `/login`, `/auth/callback`, `/onboarding` | `users`, `sessions`, `identities`, `oauth_states`, `signup_tickets` |
| FG2 Discovery, profiles, connections | `features/learning/` (search, profiles, `matching.py`), `features/connections/` | `/discover`, `/mentors/[id]`, `/connections`, `/profile` | `mentor_profiles`, `connections`, `credentials` |
| FG3 Booking | `features/booking/` | `/booking` | `slots`, `bookings` |
| FG4 Workspace | `features/learning/` (workspaces, versions, sync) | `/study-room`, `/learn` | `workspaces`, `workspace_versions` |
| FG5 Meowtor session brief | `features/learning/` (brief) | `/study-room` | `session_briefs` |
| FG6 Revision | `features/learning/` (consent, revisions), `ai/adapter.py` | `/post-session` | `workspace_consents`, `revision_requests`, `revision_assets` |
| FG7 Reviews | `features/reviews/` | `/reviews` | `reviews` |
| FG8 Progress | `features/progress/` | `/progress` | computed from `bookings` and `workspaces` |
| FG9 Resources and moderation | `features/resources/`, `features/admin/` | `/resources`, `/admin`, `/admin/accounts`, `/admin/resources`, `/credentials` | `courses`, `resources`, `resource_reports`, `moderation_actions`, `credential_decisions`, `account_actions` |

The `/feed` screen (spec `specs/011-social-feed/`) is backed by `features/feed/`: `GET /api/feed`, `POST/DELETE /api/posts`, the Helpful toggle and replies, over the `posts`, `replies` and `post_helpfuls` tables. Content is visible to every signed-in user, while writes are owner-only under RLS; Helpful totals come from an aggregate function so individual reactions stay private.

Account suspension (UC-16, `specs/015-account-suspension/`) is part of `features/admin/`. `core/security.current_user` checks `users.suspended_at` on every signed-in request and answers 403 `suspended`, so a suspension applies at once to every open session. The SQL function `account_suspended(user_id)` hides suspended people in search, profiles, open times, connections and the feed.

## 2. Tech stack
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

Versions are the resolved versions in `frontend/bun.lock`, `backend/uv.lock`, `backend/.python-version` and `compose.yaml`.

| Layer | Technology | Version | Used for |
| --- | --- | --- | --- |
| Frontend framework | Next.js (App Router), React, TypeScript | 16.4.6, 19.3.0, 7.1.2 (ESLint and `next build` use the TypeScript 6.0.3 API) | All screens under `frontend/src/app/`; `/api/...` rewrite to the API |
| Frontend tooling | Bun, ESLint | 1.4.4 (CI), 9 | Install, lint, build |
| Browser auth and realtime client | `@supabase/supabase-js` | 2.119.0 | Google sign-in through Supabase Auth (PKCE), focus-room presence channel |
| Backend framework | Python, FastAPI, Pydantic, Uvicorn | 3.14, 0.162.7, 2.14.3, 0.54.0 | HTTP API, validation, OpenAPI at `/docs` |
| Database driver | psycopg | 3.3.9 | Parameterised SQL, transactions, row-level security role switching; optional connection pool for a long-running server |
| Database | PostgreSQL | 17.11 locally (Docker), Supabase Postgres in production | All persistent data, constraints, RLS policies |
| Identity provider | Supabase Auth with the Google provider; direct Google OAuth 2.0 kept as a fallback | — | Sign-in; Mentora never stores passwords |
| File storage | Supabase Storage bucket `course-resources`, or local disk | — | Course-resource PDFs (FG9), chosen by `MENTORA_USE_SUPABASE_STORAGE` |
| Realtime | Supabase Realtime presence | — | Who is looking at which pane in the study room (FG4); stores nothing |
| AI | Google Gemini `generateContent` REST API | model from `MENTORA_AI_MODEL` | Revision summary, plan, quiz and flashcards (FG6) |
| Hosting | Vercel multi-service project (`vercel.json`) | — | Next.js service and FastAPI Python function on one domain |
| CI | GitHub Actions (`ci.yml`, `docs.yml`), GitGuardian | — | Lint, tests, build, document checks, secret scanning |
| Test tooling | pytest, Hypothesis, Playwright, axe-core; `bun test`, fast-check | `backend/uv.lock`, `frontend/bun.lock` | API, property, browser, accessibility and component tests |
| Python tooling | uv, Ruff | uv 0.13.5 (CI) | Dependencies, lint, format |

## 3. C4 Level 1: system context
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

```mermaid
flowchart TB
    learner["Learner<br/>[Person]<br/>Finds a mentor, books, studies, revises"]
    mentor["Mentor<br/>[Person]<br/>Publishes a profile and times, teaches"]
    admin["Administrator<br/>[Person]<br/>Reviews credentials, moderates resources"]
    mentora["Mentora<br/>[Software system]<br/>Peer mentoring web app"]
    auth["Supabase Auth + Google<br/>[External system]<br/>Google sign-in"]
    gemini["Google Gemini API<br/>[External system]<br/>Generates revision material"]
    supa["Supabase Storage and Realtime<br/>[External system]<br/>Resource files, presence"]
    learner -->|"Uses, HTTPS"| mentora
    mentor -->|"Uses, HTTPS"| mentora
    admin -->|"Uses, HTTPS"| mentora
    mentora -->|"Verifies sign-in tokens, HTTPS"| auth
    learner -.->|"Signs in with Google, HTTPS redirect"| auth
    mentora -->|"Sends consented saved notes, HTTPS JSON"| gemini
    mentora -->|"Stores PDFs, broadcasts presence, HTTPS and WebSocket"| supa
```

**Explanation.** Mentora has three kinds of user, and every signed-in user has exactly one role in `users.role`:
- **Learners** search for mentors, ask to connect, book a time, write notes in a shared study room and request revision material.
- **Mentors** publish a profile and open times, accept connection requests, teach the session and upload course resources.
- **Administrators** decide mentor credentials and moderate reported resources. The administrator role is never self-selected during onboarding.

Mentora depends on three external systems:
- **Supabase Auth with Google** proves who the user is. The browser signs in with Google through Supabase, and the API checks every access token with Supabase before trusting it.
- **Google Gemini** receives only the saved notes of a completed session, and only after both participants consent. It returns a summary, a three-day plan, quiz questions and flashcards.
- **Supabase Storage and Realtime** hold uploaded resource PDFs (when the deployment enables Supabase storage) and carry the throwaway "where is my partner looking" presence state of the study room.

Video calls, payments, e-mail and external calendars are outside the system. A booking can be exported as an `.ics` file.

## 4. C4 Level 2: containers
Performed: Lam Chi Hao (AI-assisted), Le Nguyen Anh Tri | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

```mermaid
flowchart TB
    user["Learner, Mentor, Administrator<br/>[Person]"]
    subgraph mentora["Mentora"]
        web["Web application<br/>[Next.js 16, React 19]<br/>Screens and client validation"]
        api["API server<br/>[Python 3.14, FastAPI]<br/>Identity, rules, transactions"]
        db[("Database<br/>[PostgreSQL]<br/>Data, constraints, RLS")]
    end
    sauth["Supabase Auth<br/>[External]"]
    rt["Supabase Realtime<br/>[External]"]
    store["Supabase Storage<br/>[External]"]
    gem["Google Gemini API<br/>[External]"]
    user -->|"HTTPS"| web
    web -->|"/api JSON over HTTPS,<br/>cookie or Bearer token"| api
    api -->|"psycopg over TLS"| db
    web -->|"OAuth PKCE redirect"| sauth
    web -.->|"presence, WebSocket"| rt
    api -->|"verify token, HTTPS"| sauth
    api -->|"PDF objects, HTTPS"| store
    api -->|"generateContent, HTTPS"| gem
```

| Container | Responsibility and services | Technology | Communication |
| --- | --- | --- | --- |
| Web application (`frontend/`) | Renders every screen; validates input for instant feedback; shows the server's error `message`; never decides identity or ownership | Next.js 16.4.6 App Router, React 19.3.0, TypeScript; `next.config.ts` rewrites `/api/...` locally, `vercel.json` routes it in production | Calls the API only through `src/lib/api.ts` as same-origin `fetch` to `/api/...`, sending the HTTP-only `mentora_session` cookie and, when signed in with Supabase, `Authorization: Bearer <access token>`. Uses supabase-js for the Google redirect and for presence |
| API server (`backend/mentora/`) | Owns identity (`core/security.current_user`), authorization, validation, transactions, row-level security identity, migrations at startup, and every call to Gemini and Storage | FastAPI 0.162.7, Pydantic 2.14.3, psycopg 3.3.9; one package per FG with `api.py → service.py → repository.py` | Serves JSON on `/api/...`; opens one short PostgreSQL connection per request; calls Supabase Auth, Storage and Gemini over HTTPS with server-only keys |
| Database | Stores all application data; enforces uniqueness, exclusion and check constraints; RLS policies on feature tables limit rows to their participants | PostgreSQL 17.11 in Docker locally, Supabase Postgres in production; schema from `backend/migrations/NNN_name.sql`, tracked in `schema_migrations` | Reached only by the API, through the Supabase session pooler with `sslmode=require` in production. The Supabase Data API is switched off, so the browser cannot query tables |

**Exception: focus-room presence over Supabase Realtime.** The study room (`frontend/src/lib/focus-presence.ts`) shows where the other participant is looking (pane, notes tab, scroll position, away) and lets a person follow the other's view. This is the only place where the browser talks to a service other than the API for application state. Tri Le proposed it on 2026-11-17. It is acceptable because:
- Presence is throwaway UI state and nothing is stored.
- Notes, whiteboard and versions still save only through the API.
- A forged presence message can change only labels on the other screen, never data.

The shared fields are user id, first name, role, pane, layout, tab, scroll fraction and an away flag. Without Supabase configuration (local development), a `BroadcastChannel` replaces Realtime, so presence works only between tabs of one browser. The channel `focus:<workspace id>` is a public Realtime channel; moving it to a private channel with Realtime Authorization is a recorded follow-up.

## 5. C4 Level 3: backend components (API server)
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

Two diagrams keep the view readable: FG1 identity first, then FG2 discovery and connections with the booking gate. Both show the shared `core/` modules they use.

**Backend, FG1 authentication:**

```mermaid
flowchart LR
    main["main.py<br/>composition root"]
    aapi["auth/api.py<br/>auth routes, /api/me"]
    asvc["auth/service.py<br/>AuthService"]
    arepo["auth/repository.py<br/>AuthRepository"]
    prov["auth/provider.py<br/>GoogleProvider"]
    sec["core/security.py<br/>current_user"]
    supa["core/supabase_auth.py<br/>token check"]
    dbm["core/db.py<br/>db, act_as, migrate"]
    pg[("PostgreSQL")]
    sa["Supabase Auth"]
    gg["Google OAuth"]
    main -->|"includes router"| aapi
    aapi -->|"calls"| asvc
    aapi -->|"Depends"| sec
    asvc -->|"SQL"| arepo
    asvc -->|"code exchange"| prov
    prov -->|"HTTPS"| gg
    sec -->|"verify Bearer token"| supa
    supa -->|"HTTPS"| sa
    sec -->|"session lookup"| dbm
    asvc -->|"transaction"| dbm
    arepo --> pg
    dbm --> pg
```

**Backend, FG2 discovery and connections:**

```mermaid
flowchart LR
    lapi["learning/api.py<br/>/api/mentors"]
    capi["connections/api.py<br/>/api/connections"]
    fapi["feed/api.py<br/>/api/feed, /api/posts"]
    bapi["booking/api.py<br/>/api/slots, /api/bookings"]
    sec["core/security.py<br/>current_user"]
    lsvc["learning/service.py<br/>LearningService"]
    strat["learning/matching.py<br/>StoredProfileStrategy"]
    csvc["connections/service.py<br/>ConnectionService"]
    fsvc["feed/service.py<br/>FeedService"]
    bsvc["booking/service.py<br/>BookingService"]
    lrepo["learning/repository.py<br/>LearningRepository"]
    crepo["connections/repository.py<br/>ConnectionRepository"]
    frepo["feed/repository.py<br/>FeedRepository"]
    brepo["booking/repository.py<br/>BookingRepository"]
    pg[("PostgreSQL with RLS")]
    lapi & capi & fapi & bapi -->|"Depends"| sec
    lapi --> lsvc
    lsvc -->|"rank"| strat
    lsvc --> lrepo
    capi --> csvc --> crepo
    fapi --> fsvc --> frepo
    bapi --> bsvc --> brepo
    bsvc -->|"is_accepted gate"| crepo
    bsvc -->|"open workspace"| lrepo
    lrepo & crepo & frepo & brepo -->|"SQL, act_as"| pg
```

| Component | Responsibility | Relationships |
| --- | --- | --- |
| `main.py` | Composition root: creates one service per FG, includes each router, rejects state-changing requests from a foreign `Origin` (403), sets `Cache-Control: no-store`, runs pending migrations and, with `MENTORA_DEMO_AUTH=1`, seeds demo accounts | Constructs `AuthService`, `LearningService`, `ConnectionService`, `BookingService` and the other services; calls `core/db.migrate()` at startup |
| `core/security.py` | `current_user` resolves a Supabase Bearer token (via `supabase_auth.supabase_user`) or the legacy `mentora_session` cookie (SHA-256 hash lookup in `sessions`) to a `users` row. A Supabase user without a row may reach only the onboarding endpoints. `require_role` checks one role | Used by every router through `Depends(current_user)`; links a first Supabase sign-in to an existing account only when Supabase confirms the e-mail |
| `core/supabase_auth.py` | Adapter for Supabase Auth: verifies an access token with `GET /auth/v1/user` (5 s timeout) and reports whether the Google provider is enabled | Called by `security.py` and `auth/api.py` (`/api/auth/config`) |
| `core/db.py` | `db()` opens a transaction; `act_as(conn, user_id)` runs `SET LOCAL ROLE mentora_app` and sets `mentora.user_id` so RLS policies apply; `migrate()` applies pending migration files one transaction each under an advisory lock | Used by every service; RLS policies read `mentora.user_id` |
| `auth/api.py` | Routes: `GET /api/auth/config`, `GET /api/auth/providers`, `GET /api/auth/google/start`, `GET /api/auth/google/callback`, `POST /api/auth/onboarding`, `POST /api/auth/logout`, `POST /api/logout`, `GET /api/me`, `GET /api/demo/accounts`, `POST /api/demo/login`. Sets the session cookie with `HttpOnly`, `SameSite=Strict` and `Secure` on HTTPS | Calls `AuthService`; reads Supabase identity for onboarding |
| `auth/service.py` (`AuthService`) | Use-case steps: start and finish the Google OAuth flow (single-use 10-minute state), onboard with a learner or mentor role only, onboard a Supabase user, demo login, logout (revokes the presented session) | Uses `AuthRepository` and `GoogleProvider` |
| `auth/provider.py` (`GoogleProvider`) | Adapter for Google OAuth 2.0: server-side code exchange and userinfo read, 10 s timeout | External Google endpoints; replaced by a fake in tests |
| `auth/repository.py` | SQL for users, identities, OAuth states, signup tickets and sessions | Called only by `AuthService` |
| `learning/api.py` | FG2 routes: `GET /api/mentors` (search, `limit` ≤ 50, `offset` ≤ 10000), `GET /api/mentors/{id}`, `GET/PUT /api/mentors/me/profile`, `GET/POST /api/mentors/me/credentials`; also FG4–FG6 workspace and revision routes | Calls `LearningService` |
| `learning/service.py` (`LearningService`) | Search runs SQL filters first, ranks every match with the injected Strategy, then loads the full cards of the requested page only; reads public mentor profiles (published mentors only, otherwise 404); saves the mentor's own profile; submits credentials; FG4–FG6 steps. One module per group behind this class: `profiles.py` (search, profiles, credentials), `rooms.py` (study room, brief, consent), `revisions.py` (AI revision), with `base.py` for the transaction and room authorization | Uses `LearningRepository`, `MatchingStrategy`, the AI provider factory |
| `learning/matching.py` (`StoredProfileStrategy`) | Strategy: explainable relevance points, course match 60, goal-word overlap up to 30, open slots 10; labelled "not a success probability" | Injected into `LearningService`; replaceable by another `MatchingStrategy` |
| `learning/repository.py` | SQL for profiles, search with stored card fields and `mentor_track_record()`, workspaces, versions, briefs, consents, revisions | Called by `LearningService` and `BookingService` |
| `connections/api.py`, `service.py`, `repository.py` | `GET/POST /api/connections`, `POST /api/connections/{id}/accept`, `POST /api/connections/{id}/decline`, `DELETE /api/connections/{id}`. A learner asks, the named mentor decides, either side removes. Requests for the same learner–mentor pair are serialised by a PostgreSQL advisory transaction lock; outsiders get 404 | `ConnectionRepository.is_accepted` is also called by `BookingService` |
| `feed/api.py`, `service.py`, `repository.py` | `GET /api/feed`, `POST/DELETE /api/posts`, `PUT /api/posts/{id}/helpful`, `GET/POST /api/posts/{id}/replies`, `DELETE /api/replies/{id}`. Signed-in users read all non-removed posts; authors only write and soft-delete their own. Author cards and Helpful totals resolve through `SECURITY DEFINER` functions so production `users_read` RLS cannot hide a learner's name | Uses `FeedRepository`; `mentor_next_open()` supplies a live next free slot for mentor offers |
| `booking/` | Slots, ten-minute holds, confirmation, cancellation, history, `.ics` export. Learners see and hold only slots of mentors with an accepted connection. Confirmation creates the workspace in the same transaction | Uses `BookingRepository`, `ConnectionRepository`, `LearningRepository` |
| `ai/adapter.py` (`GeminiProvider`) | Adapter behind the `RevisionProvider` Protocol: one `generateContent` call with a JSON schema, versioned system instruction `notes-revision-v1`, no automatic retry | Created by `configured_provider()` only when `MENTORA_AI_PROVIDER=gemini` |

## 6. C4 Level 3: frontend components (web application)
Performed: Lam Chi Hao (AI-assisted), Le Nguyen Anh Tri | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

**Frontend, FG1 sign-in and onboarding:**

```mermaid
flowchart LR
    login["login/page.tsx"]
    cb["auth/callback/page.tsx"]
    onb["onboarding/page.tsx"]
    nav["components/Navbar.tsx"]
    sess["lib/session.ts"]
    onbl["lib/onboarding.ts<br/>validation"]
    papi["lib/learning-api.ts,<br/>credentials-api.ts"]
    sb["lib/supabase.ts"]
    http["lib/api.ts"]
    apiS["API server<br/>/api/auth, /api/me"]
    sauth["Supabase Auth"]
    login --> sess
    login -->|"signInWithOAuth"| sb
    cb -->|"exchangeCodeForSession"| sb
    cb --> http
    onb --> sess & onbl & papi
    nav -->|"signOut"| sess
    sess & papi --> http
    http -->|"access token"| sb
    sb -->|"HTTPS, PKCE"| sauth
    http -->|"fetch, cookie and Bearer"| apiS
```

**Frontend, FG2 discovery and connections:**

```mermaid
flowchart LR
    disc["discover/page.tsx"]
    prof["mentors/[id]/page.tsx"]
    conn["connections/page.tsx"]
    mine["profile/page.tsx"]
    book["booking/page.tsx"]
    cards["components/discovery/<br/>cards, RequestsPile"]
    ca["components/connections/<br/>ConnectAction.tsx"]
    usec["lib/use-connections.ts"]
    prev["lib/mentor-preview.ts,<br/>fit-reasons.ts"]
    dapi["lib/discovery-api.ts"]
    capi["lib/connection-api.ts"]
    pfapi["lib/profile-api.ts"]
    http["lib/api.ts"]
    apiS["API server<br/>/api/mentors, /api/connections"]
    disc --> cards & prev & dapi
    prof --> dapi & prev
    disc & prof & conn & book --> ca & usec
    mine --> pfapi
    ca & usec --> capi
    dapi & capi & pfapi --> http
    http -->|"fetch /api"| apiS
```

| Component | Responsibility | Relationships |
| --- | --- | --- |
| `login/page.tsx` | Sign-in screen: Google through Supabase (`signInWithOAuth`, PKCE) when `/api/auth/config` reports it enabled, otherwise the API's `/api/auth/google/start`; demo accounts only when the server enables them | `session.ts` for config and demo login, `supabase.ts` for the redirect |
| `auth/callback/page.tsx` | Finishes the Supabase redirect (`exchangeCodeForSession`), then asks `/api/me` whether onboarding is needed | `supabase.ts`, `api.ts` |
| `onboarding/page.tsx` | First-time role choice (learner or mentor), display name, and either a learning need or mentor help tags and bio | `session.ts.completeOnboarding`, `onboarding.ts` validation, profile and credential clients |
| `Navbar.tsx` | Role-aware navigation, sign-out, count of pending connection requests | `session.ts`, `use-connections.ts` |
| `discover/page.tsx` | Need-first search: query from the URL, paged results, compare grid, fit reasons, connect or book actions | `discovery-api.ts.searchMentors`, discovery components, `ConnectAction`, `use-connections.ts` |
| `mentors/[id]/page.tsx` | Public mentor profile: stored headline, experience, languages, track record, credential badge, reputation | `discovery-api.ts`, `mentor-lookup.ts`, `TrustLadder`, `review-api.ts` |
| `connections/page.tsx` | Learner's sent requests and mentor's inbox: accept, decline, remove | `connection-api.ts`, `use-connections.ts` |
| `feed/page.tsx` | Three-column study feed: the viewer's card, community posts, and suggested mentors; composer, Helpful, replies, author delete, and an "unavailable" state if the feed call fails | `feed-api.ts`, `Composer`, `PostCard`, `discovery-api.ts`, `use-connections.ts` |
| `profile/page.tsx` | Mentor edits and publishes their stored profile | `profile-api.ts` (`/api/mentors/me/profile`) |
| `booking/page.tsx` | Week grid of a connected mentor's open times; hold and confirm; shows the connect action when not connected | `WeekGrid`, `ConnectAction`, `use-connections.ts` |
| `ConnectAction.tsx` | One button that shows the current connection state (none, pending, accepted, declined) and performs the next step | `connection-api.ts` |
| `session.ts` | Session and auth client: `loadSession`, `getAuthConfig`, `demoLogin`, `signOut` (Supabase sign-out plus `POST /api/logout`), `completeOnboarding`, safe `next` redirects | `api.ts`, `supabase.ts` |
| `discovery-api.ts`, `connection-api.ts`, `profile-api.ts`, `feed-api.ts`, `learning-api.ts`, `credentials-api.ts` | Typed request and response shapes per feature; no business rules | All go through `api.ts` |
| `use-connections.ts` | React hook that loads the caller's connections once and shares them with pages and components | `connection-api.ts` |
| `mentor-preview.ts`, `mentor-lookup.ts`, `fit-reasons.ts` | Turn API results into card view models and plain-language fit reasons; no sample data | Used by discovery pages |
| `supabase.ts` | Creates the browser Supabase client from `NEXT_PUBLIC_SUPABASE_URL` and `NEXT_PUBLIC_SUPABASE_ANON_KEY`, or returns null | Used by `api.ts`, login, callback, presence |
| `api.ts` | The only HTTP client: same-origin `/api` calls, attaches the Supabase access token, turns error details into `ApiError(message, status, code)` | Every typed client |

## 7. Deployment
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

```mermaid
flowchart TB
    subgraph device["User device"]
        browser["Web browser<br/>runs the Next.js client bundle"]
    end
    subgraph vercel["Vercel project mentora-vn (functions in Tokyo, hnd1)"]
        edge["Vercel routing<br/>vercel.json rewrites"]
        fe["Service frontend<br/>Next.js 16 server and static assets"]
        be["Service backend<br/>Python 3.14 function, FastAPI app mentora.main:app"]
    end
    subgraph supabase["Supabase project (database observed in Tokyo)"]
        pooler["Session pooler :5432"]
        pg[("PostgreSQL<br/>schema from backend/migrations")]
        sauth["Supabase Auth<br/>Google provider"]
        sstore["Supabase Storage<br/>bucket course-resources"]
        srt["Supabase Realtime"]
    end
    gemini["Google Gemini API<br/>generativelanguage.googleapis.com"]
    google["Google accounts"]
    browser -->|"HTTPS :443"| edge
    edge -->|"/* "| fe
    edge -->|"/api/*"| be
    be -->|"PostgreSQL over TLS, sslmode=require"| pooler --> pg
    be -->|"HTTPS"| sauth
    be -->|"HTTPS"| sstore
    be -->|"HTTPS"| gemini
    browser -->|"HTTPS OAuth redirect"| sauth
    sauth -->|"OAuth 2.0"| google
    browser -.->|"WSS presence"| srt
```

| Node | Service used | What runs there | Protocols |
| --- | --- | --- | --- |
| User device | Any modern browser | The React client bundle served by Next.js | HTTPS to Vercel; HTTPS redirect to Supabase Auth; WSS to Supabase Realtime for presence |
| Vercel project `mentora-vn` (`https://mentora-vn.vercel.app`) | Vercel Hobby, multi-service project defined by `vercel.json` | Service `frontend` (Next.js) for every other path; service `backend` (FastAPI as a Python function, entrypoint `mentora.main:app`) for `/api/...`. One domain, so the API is same-origin and needs no CORS | HTTPS in; PostgreSQL over TLS and HTTPS out from the backend |
| Supabase project | Supabase Free: Postgres, Auth, Storage, Realtime | PostgreSQL with Mentora's schema and RLS (Data API disabled); Auth with the Google provider; Storage bucket `course-resources` (used when `MENTORA_USE_SUPABASE_STORAGE=1`); Realtime presence channels | PostgreSQL protocol through the session pooler on port 5432 with `sslmode=require`; HTTPS REST; WSS |
| Google Gemini API | Google AI Studio key held only in Vercel environment variables | `generateContent` for the configured model | HTTPS JSON with the `x-goog-api-key` header |
| Developer machine (local) | Docker or Podman via `compose.yaml`; `scripts/dev.py` | Next.js on 127.0.0.1:3039, Uvicorn/FastAPI on 127.0.0.1:8039, PostgreSQL 17.11 on 127.0.0.1:55440 with volume `sprint4-data` | HTTP on loopback; `next.config.ts` rewrites `/api/...` to `API_ORIGIN` (default `http://127.0.0.1:8039`) |
| GitHub Actions | Ubuntu 24.04 runners | `ci.yml`: Ruff, pytest against a PostgreSQL 17.11 service, ESLint, Next.js build. `docs.yml`: `scripts/doccheck.py` | HTTPS |

Every cold start of the backend function runs `migrate()`, which applies only files not yet recorded in `schema_migrations` (by name and checksum), each in its own transaction with a 5 s lock timeout. Secrets (`DATABASE_URL`, Supabase keys, Gemini key, Google client secret) live only in the Vercel and Supabase dashboards and in ignored local `.env` files. The runbook and the evidence log are in `docs/deployment.md`.

## 8. Architectural patterns and design patterns
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

### 8.1 Architectural patterns

Mentora is a **client–server** system built around one shared **repository**, the PostgreSQL database. The server inside is **layered**. The other two patterns of the course describe Mentora less well; the table says why.

```mermaid
flowchart LR
    subgraph client["Clients"]
        browser["Browser<br/>Next.js screens"]
    end
    subgraph server["Server: one API, three layers"]
        l1["Interface layer<br/>features/*/api.py"]
        l2["Business layer<br/>features/*/service.py"]
        l3["Data layer<br/>features/*/repository.py"]
        l1 --> l2 --> l3
    end
    repo[("Shared repository<br/>PostgreSQL: data, constraints, row-level security")]
    browser -->|"request and response, /api"| l1
    l3 -->|"SQL"| repo
```

| Pattern | Used? | Where, or why not | Advantage for Mentora | Cost we accept |
| --- | --- | --- | --- | --- |
| **Client–server** | Yes, main pattern | The browser asks, `backend/mentora/main.py` answers. All clients use the same `/api` | Rules and private data stay in one place that people cannot change | If the API is down, nothing works; each action needs the network |
| **Repository** (shared data) | Yes, main pattern | All nine functional groups share one PostgreSQL database and do not send data to each other. Booking, study room, reviews and progress read the same rows | A review can check the real session; progress needs no copy of the data; one transaction can span several groups | The database is a single point of failure; a schema change can affect several groups, so migrations only add |
| **Layered** | Yes, inside the server | `api.py` → `service.py` → `repository.py`; no layer is skipped, and SQL never appears above the last one | Each layer is tested and replaced alone | Three files even for a small feature |
| **MVC** | Partly, on the client only | A page holds its state and handles events, components show it, and `src/lib/*-api.ts` is the model. There are no controller classes, because React joins view and controller | Several views of the same data, for example booking as a list and as a week | We do not claim MVC for the whole system |
| **Pipe and filter** | No | Mentora is interactive. Only the AI revision has a similar shape: notes → input check → provider → output check → stored result. It is one function, not independent filters | — | — |

The word *repository* has two meanings here. The **architectural pattern** is the shared database. The **design pattern** in the next section is the class that holds the SQL of one functional group.

### 8.2 Design patterns

| Pattern | Where in the code | Problem it solves | Trade-off |
| --- | --- | --- | --- |
| Client–Server | `frontend/src/lib/api.ts` ↔ `backend/mentora/main.py`; identity only from `core/security.current_user` | The browser is untrusted, so identity, ownership and rules live on the server | The client repeats some validation for instant feedback |
| Layered feature packages | `features/<fg>/api.py`, `service.py`, `repository.py` | Each FG can be changed without touching the others | Cross-FG rules (booking needs connections) call another FG's repository directly |
| Service Layer | `AuthService`, `LearningService`, `ConnectionService`, `BookingService`, … | One public method per use-case step owns authorization, lock order and the transaction | Services own transactions directly instead of a unit-of-work object |
| Repository | `AuthRepository`, `LearningRepository`, `ConnectionRepository`, `BookingRepository`, … | Parameterised SQL in one place, on the caller's connection; never commits or authorizes | Concrete methods, no generic CRUD base |
| Strategy | `learning/matching.py`: `MatchingStrategy` Protocol, `StoredProfileStrategy` | Ranking can be replaced without changing search; ranking never depends on AI | Word overlap is relevance, not semantic understanding |
| Adapter | `ai/adapter.py` (`RevisionProvider`, `GeminiProvider`), `auth/provider.py` (`GoogleProvider`), `core/supabase_auth.py`, `resources/storage.py` (`LocalResourceStorage`, `SupabaseResourceStorage`) | External systems sit behind one small interface; tests inject fakes | Each adapter maps provider errors to Mentora error codes by hand |
| Composition root | `main.py` builds services and wires routers | Tests swap collaborators, for example `main.learning.provider_factory` | Module-level singletons |
| Row-level security identity | `core/db.act_as` + policies in the migration files | The database itself refuses rows that do not belong to the caller, even if a query is wrong | Policies must avoid recursion between tables (`003_mentor_profile_compat.sql`) |

### 8.3 How the layers work together: booking a time

```mermaid
sequenceDiagram
    actor L as Learner
    participant W as Web page
    participant A as booking/api.py
    participant S as BookingService
    participant R as Repositories
    participant D as PostgreSQL
    L->>W: choose a time
    W->>A: POST /api/slots/id/hold
    A->>A: current_user from the session
    A->>S: hold_slot(user, slot)
    S->>R: connection accepted?
    S->>R: lock the slot row
    R->>D: SELECT ... FOR UPDATE
    alt free
        S->>R: hold for ten minutes
        S-->>W: 200, end of the hold
        L->>W: topic, confirm
        W->>A: POST /api/bookings
        A->>S: confirm_booking(user, slot, topic)
        S->>R: booking and study room, one transaction
        S-->>W: 201, booking
    else taken
        S-->>W: 409 and a message
    end
```

The unique index on confirmed bookings is a second guard: even with an error in the service, the database refuses a double booking.

## 9. Security and privacy
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

- **No passwords.** Sign-in is Google only, through Supabase Auth (or the API's own Google OAuth flow as a fallback). Mentora stores no password, so it has no password hashing and no reset flow.
- **Tokens.** Supabase access tokens are verified with Supabase on each API request. Legacy session tokens are random, sent only in the `mentora_session` cookie (`HttpOnly`, `SameSite=Strict`, `Secure` on HTTPS, 8-hour default lifetime) and stored only as SHA-256 hashes.
- **Roles.** Onboarding accepts only `learner` or `mentor`. The administrator role is assigned separately. A Supabase identity links to an existing account only when Supabase confirms the e-mail address.
- **Authorization.** Services check the role and participation for every use case. Rows of other users return 404, not 403, so their existence does not leak. PostgreSQL RLS repeats the participant rule underneath.
- **Requests.** State-changing requests from a foreign `Origin` are rejected with 403, and every response is `Cache-Control: no-store`.
- **Discovery requires sign-in.** `/api/mentors` needs a signed-in user, because many learners are minors and mentor profiles are peer students. A public catalogue is a recorded future option, not an oversight.
- **Secrets** are read from environment variables only. GitGuardian scans every pull request.

## 10. AI integration limits
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

| Limit | Value in code |
| --- | --- |
| Provider | Google Gemini only, enabled only when `MENTORA_AI_PROVIDER=gemini`; otherwise every AI request returns 503 `provider_not_configured` |
| Model | `MENTORA_AI_MODEL`; no default model (the example file uses `gemini-3.5-flash-lite`, which the free tier can use) |
| Key | `MENTORA_GEMINI_API_KEY`, server only, sent in the `x-goog-api-key` header |
| Timeout | `MENTORA_AI_TIMEOUT_SECONDS`, 1–45 s, default 20 s; no automatic retry |
| Output | JSON schema enforced; at most 4096 output tokens; responses over 64 KiB, refusals and malformed JSON are rejected (502 or 422) |
| Quota | Per workspace: one pending request at a time (409), at most three requests in 60 s (429 `revision_rate_limit`); abandoned requests expire after 60 s |
| Input | Only the selected saved notes of a completed session, after both participants consent; no names, profile, brief or whiteboard |
| Safety | Versioned system instruction treats notes as data and refuses homework or exam solutions; a narrow input check rejects obvious injection or homework requests (422 `unsafe_source`) |
| Cost | Not measured in money. On the free tier, `gemini-3.5-flash-lite` answered the PA5 test cases on 2026-12-24 at no charge; the PA4 call (2026-11-15) had timed out |

## 11. Data model for the PA4 groups
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

```mermaid
erDiagram
    users ||--o{ sessions : "signs in"
    users ||--o{ identities : "linked Google identity"
    users ||--o| mentor_profiles : "mentor owns"
    users ||--o{ credentials : "mentor submits"
    credentials ||--o{ credential_decisions : "admin decides"
    users ||--o{ connections : "learner asks / mentor answers"
    users ||--o{ slots : "mentor publishes"
    slots ||--o| bookings : "one confirmed"
    users ||--o{ bookings : "learner books"
    bookings ||--o| workspaces : "opens"
    bookings ||--o| session_briefs : "learner writes"
    bookings ||--o| reviews : "learner reviews"
```

`users.role` is one of learner, mentor or admin. `connections` holds one live (pending or accepted) row per learner–mentor pair, enforced by a partial unique index. `mentor_profiles` stores the card fields (headline, experience, languages, courses, subjects, published), and `mentor_track_record()` computes completed sessions from bookings and workspaces. RLS is enabled on `connections`, `mentor_profiles`, `credentials`, `credential_decisions`, `identities`, `bookings`, `workspaces`, `session_briefs`, `reviews` and the other feature tables. `users`, `sessions` and `slots` have no RLS policy: the API reads them only through service methods, and public mentor reads go through security-definer functions or the published-profile filter. The migrations that shaped FG1 and FG2 are `003_auth_identity.sql`, `004_profiles_credentials.sql`, `005_credential_decisions.sql`, `007_supabase_auth.sql`, `010_connections.sql`, `010_mentor_profile_details.sql`, `011_mentor_track_record.sql` and `012_connections_reconcile.sql`. `014_account_status.sql` adds `users.suspended_at` and the audit table `account_actions`, which only administrators can read and add to.
