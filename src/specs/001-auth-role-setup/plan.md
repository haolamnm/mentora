# Implementation Plan: Google SSO Authentication & Role Onboarding

**Branch**: `feat/scrum-40-auth` | **Date**: 2026-11-11 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `src/specs/001-auth-role-setup/spec.md`

## Summary

Deliver UC-01 end to end: a Next.js 16 web app (`src/frontend`) and a FastAPI
auth module (`src/backend`). Google sign-in uses the server-side Authorization Code
flow with `state` + PKCE + nonce; the backend verifies the Google ID token with
`google-auth`, finds or creates the user in the team's Supabase schema, records an
audit event, and issues a 60-minute HS256 JWT in an `HttpOnly; Secure;
SameSite=Lax` cookie. First-time users are `pending` and must pick Mentee/Mentor +
school level on `/onboarding`. A `require_role()` FastAPI dependency and a Next.js
`proxy.ts` + server-side DAL guard role areas; suspended accounts receive
`403 account_suspended` + `dispute_url` and are routed to `/suspended`. A dev-only
email sign-in reuses the same code path for local demos and tests.
Design decisions: see [research.md](./research.md) R1 (cookie vs Bearer, CSRF) and
R2 (redirect choreography).

## Technical Context

**Language/Version**: Python 3.12 (backend, managed by `uv`); TypeScript 5 / Node 20+ (frontend)

**Primary Dependencies**: FastAPI, Pydantic v2, pydantic-settings, SQLAlchemy 2.0, PyJWT, google-auth, httpx, uvicorn; Next.js 16.4.1 (App Router), React 19.3, Tailwind CSS 4, reicon-react

**Storage**: Supabase PostgreSQL 16 (schema from `database/migrations/001_initial_schema.sql`, psycopg 3 driver); SQLite for local dev/tests

**Testing**: pytest + FastAPI `TestClient` (httpx) with Google verification mocked; `next build` + `eslint`; manual/curl end-to-end through the Next.js rewrite

**Target Platform**: Linux container / DigitalOcean (API), Cloudflare Pages or Node (web); evergreen browsers

**Project Type**: Web application (frontend + backend)

**Performance Goals**: Auth check (`/api/auth/me`) < 50 ms server time; login page FCP < 1.5 s (UC-01)

**Constraints**: No tokens in JS-readable storage; no email-domain gating; $0/month (no paid identity provider); session ≤ 60 min

**Scale/Scope**: Course-scale (hundreds of users); 7 pages, 9 API endpoints

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Gate | Source | Status |
| --- | --- | --- |
| Frontend is Next.js 16 App Router + React 19 + TypeScript + Tailwind 4 | §3 | PASS |
| Backend is FastAPI with Pydantic validation | §3 | PASS |
| Data in Supabase PostgreSQL with RLS; schema not bypassed | §3, Rule 5.1 | PASS — ORM mirrors team migration; RLS untouched; backend uses `service_role` claim per transaction |
| Auth is Google OAuth SSO | §3 | PASS — dev sign-in is test-only and refused in production |
| No personal data to model training; minimal PII stored (email, name) | Rule 5.2 | PASS |
| $0/month architecture (no paid auth SaaS) | Rule 5.3 | PASS |
| Meowtor never replaces mentors / no AI tutoring in this feature | Principles 1–2 | N/A (mascot used only as illustration) |
| Inclusivity: high-school and university learners, no domain restriction | Rule 4.1, UC-01 | PASS |

Re-check after Phase 1 design: PASS (no violations; Complexity Tracking empty).

## Project Structure

### Documentation (this feature)

```text
src/specs/001-auth-role-setup/
├── spec.md
├── plan.md              # This file
├── research.md          # Phase 0: design decisions R1–R6
├── data-model.md        # Phase 1: entities mapped to the team schema
├── quickstart.md        # Phase 1: run + verify locally
├── contracts/
│   └── auth-api.md      # Phase 1: HTTP contract
├── checklists/
│   └── requirements.md
└── tasks.md             # Phase 2
```

### Source Code (repository root)

```text
database/                         # team migrations (copied from origin/docs/pa3-database-clean)
└── migrations/001_initial_schema.sql, 002_seed_data.sql

src/backend/
├── pyproject.toml / uv.lock / .env.example
├── app/
│   ├── factory.py / main.py      # create_app(): CORS, CSRF middleware, routers / ASGI entry
│   ├── config.py                 # pydantic-settings Settings
│   ├── db.py                     # engine/session, service_role claim, SQLite bootstrap
│   ├── models.py                 # Role, AccountStatus, User, Profile, AuditLog
│   ├── schemas.py                # Pydantic request/response models
│   ├── security.py               # JWT encode/decode, cookie helpers, safe_next
│   ├── csrf.py                   # Origin-check middleware
│   ├── deps.py                   # get_current_user, require_role, errors
│   ├── seed.py / cli.py          # lookup + demo seeding, set-status command
│   ├── services/
│   │   ├── auth_service.py       # find_or_create, complete_login, onboarding, audit
│   │   └── google_oauth.py       # auth URL, PKCE, code exchange, ID-token verify
│   └── routers/
│       ├── auth.py               # /api/auth/*
│       └── dashboards.py         # /api/mentee|mentor|admin/*
└── tests/
    ├── conftest.py
    ├── test_auth_flow.py
    ├── test_google.py
    ├── test_rbac.py
    └── test_security.py

src/frontend/
├── next.config.ts                # /api rewrite to FastAPI
├── src/proxy.ts                  # optimistic cookie guard (Next 16 "proxy")
├── src/lib/auth.ts, routes.ts, useGo.ts  # server DAL, shared safeNext, client nav
├── src/components/               # AppShell, SignOutButton, Meowtor, cards
└── src/app/
    ├── login/  onboarding/  suspended/  forbidden/
    └── mentee/  mentor/  admin/
```

**Structure Decision**: Web application layout under `src/` (`src/backend`,
`src/frontend`) as required by the ticket, keeping `ui-prototype/` untouched as the
visual reference. The team database migrations are copied into `database/` at the
repository root (unchanged) so the ORM has an in-branch source of truth.

## Complexity Tracking

> No constitution violations; nothing to justify.
