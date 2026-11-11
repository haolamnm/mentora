---

description: "Task list for SCRUM-40 Google SSO authentication & role onboarding"
---

# Tasks: Google SSO Authentication & Role Onboarding

**Input**: Design documents from `src/specs/001-auth-role-setup/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/auth-api.md, quickstart.md

**Tests**: Requested by the ticket (pytest + TestClient, Google verification mocked). Test tasks are listed before implementation inside each story.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1–US6)
- Paths are relative to the repository root

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [x] T001 Copy team migrations unchanged from `origin/docs/pa3-database-clean` into `database/`
- [x] T002 Initialize FastAPI project with uv in `src/backend/pyproject.toml` (fastapi, uvicorn, sqlalchemy, pydantic-settings, pyjwt, google-auth, httpx, psycopg, email-validator; dev: pytest)
- [x] T003 [P] Initialize Next.js 16.4.1 app in `src/frontend/` (package.json versions copied from `ui-prototype/package.json`, tsconfig, eslint config, Meowtor assets)
- [x] T004 [P] Add `.env.example` files in `src/backend/` and `src/frontend/`; update root `.gitignore` for `.venv`, `.next`, `node_modules`, `.env*`, `*.db`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

- [x] T005 Implement `Settings` (pydantic-settings, production guard for dev login and JWT secret length) in `src/backend/app/config.py`
- [x] T006 Implement engine/session with per-transaction `service_role` claim (PG) and SQLite bootstrap in `src/backend/app/db.py`
- [x] T007 [P] Implement ORM models mirroring `001_initial_schema.sql` in `src/backend/app/models.py`
- [x] T008 [P] Implement lookup + demo seeding and `set-status` CLI in `src/backend/app/seed.py` and `src/backend/app/cli.py`
- [x] T009 [P] Implement JWT encode/decode, cookie set/clear helpers and `safe_next()` in `src/backend/app/security.py`
- [x] T010 [P] Implement Origin-check CSRF middleware in `src/backend/app/csrf.py`
- [x] T011 Implement `ApiError` + `get_current_user` (401/403 suspended, cookie clearing) + `require_role()` in `src/backend/app/deps.py`
- [x] T012 Implement app factory (CORS locked to `FRONTEND_ORIGIN` with credentials, CSRF middleware, error handlers, `/api/health`) in `src/backend/app/factory.py` (ASGI entrypoint `src/backend/app/main.py`)
- [x] T013 [P] Implement Pydantic schemas (`UserOut`, `LoginResult`, `OnboardingIn`, `DevLoginIn`, `GoogleLoginIn`) in `src/backend/app/schemas.py`
- [x] T014 Implement `find_or_create_user`, `complete_login` (status routing + audit), `record_audit` in `src/backend/app/services/auth_service.py`
- [x] T015 Configure `/api/*` rewrite to `BACKEND_URL` and Tailwind turbopack rule in `src/frontend/next.config.ts`
- [x] T016 [P] Port design tokens from `ui-prototype/src/app/globals.css` into `src/frontend/src/app/globals.css` and create root layout in `src/frontend/src/app/layout.tsx`
- [x] T017 Implement server DAL `getMe()` / `requireRole()` / `getAuthConfig()` in `src/frontend/src/lib/auth.ts` and shared redirect helpers in `src/frontend/src/lib/routes.ts`
- [x] T018 Implement optimistic cookie guard in `src/frontend/src/proxy.ts` (Next 16 replacement for middleware)
- [x] T019 Create pytest fixtures (SQLite temp DB, settings override, client, Google verifier mock, user factory) in `src/backend/tests/conftest.py`

**Checkpoint**: Foundation ready - user story implementation can now begin

---

## Phase 3: User Story 1 - First-time sign-in and role onboarding (Priority: P1) 🎯 MVP

**Goal**: New identity → pending account + cookie → `/onboarding` → active mentee/mentor dashboard.

**Independent Test**: Quickstart Q1; `tests/test_auth_flow.py::test_first_time_login_onboarding_to_dashboard`.

### Tests for User Story 1

- [x] T020 [P] [US1] Test first-time login → pending → onboarding → role dashboard, audit rows written, in `src/backend/tests/test_auth_flow.py`
- [x] T021 [P] [US1] Test onboarding rejects `admin`, rejects second onboarding (409), in `src/backend/tests/test_auth_flow.py`

### Implementation for User Story 1

- [x] T022 [US1] Implement `onboard_user()` (role/status update, profile create, audit, re-issue cookie) in `src/backend/app/services/auth_service.py`
- [x] T023 [US1] Implement `POST /api/auth/dev-login`, `POST /api/auth/onboarding`, `GET /api/auth/me`, `GET /api/auth/config` in `src/backend/app/routers/auth.py`
- [x] T024 [US1] Implement `GET /api/mentee/dashboard` and `GET /api/mentor/dashboard` with `require_role` in `src/backend/app/routers/dashboards.py`
- [x] T025 [P] [US1] Build `/login` page (Google button, error banner, dev panel) in `src/frontend/src/app/login/page.tsx` and `src/frontend/src/components/DevLoginForm.tsx`
- [x] T026 [P] [US1] Build `/onboarding` page with Mentee/Mentor role cards + school level in `src/frontend/src/app/onboarding/page.tsx` and `src/frontend/src/components/OnboardingForm.tsx`
- [x] T027 [US1] Build `/mentee` and `/mentor` dashboards with shared `AppShell` in `src/frontend/src/app/mentee/page.tsx`, `src/frontend/src/app/mentor/page.tsx`, `src/frontend/src/components/AppShell.tsx`

**Checkpoint**: US1 fully functional via dev sign-in

---

## Phase 4: User Story 2 - Returning user sign-in with deep-link return (Priority: P1)

**Goal**: Active users skip onboarding; safe `next` honoured.

**Independent Test**: Quickstart Q2; `test_returning_user_goes_to_dashboard`, `test_next_param_*`.

### Tests for User Story 2

- [x] T028 [P] [US2] Test returning user skips onboarding and `last_login_at` updates in `src/backend/tests/test_auth_flow.py`
- [x] T029 [P] [US2] Test `safe_next()` rejects `//evil`, `https://…`, `/api/…`, other-role prefixes in `src/backend/tests/test_security.py`

### Implementation for User Story 2

- [x] T030 [US2] Thread `next` through dev-login/google-login/onboarding and the OAuth state cookie in `src/backend/app/routers/auth.py`
- [x] T031 [US2] Preserve `?next=` from proxy redirect through `/login` → `/onboarding` in `src/frontend/src/app/login/page.tsx` and `src/frontend/src/components/OnboardingForm.tsx`
- [x] T032 [US2] Redirect already-signed-in users away from `/login` and `/onboarding` (server-confirmed, loop-free) in `src/frontend/src/app/login/page.tsx` and `src/frontend/src/app/onboarding/page.tsx`

**Checkpoint**: US1 + US2 work independently

---

## Phase 5: User Story 3 - Role-protected areas (Priority: P1)

**Goal**: `require_role` on the API and `/forbidden` in the UI.

**Independent Test**: Quickstart Q3; `tests/test_rbac.py`.

### Tests for User Story 3

- [x] T033 [P] [US3] Test unauthenticated → 401, mentee → mentor/admin 403 `forbidden_role`, pending → 403 `onboarding_required`, admin → overview 200, tampered/expired JWT → 401 in `src/backend/tests/test_rbac.py`

### Implementation for User Story 3

- [x] T034 [US3] Implement `GET /api/admin/overview` in `src/backend/app/routers/dashboards.py`
- [x] T035 [P] [US3] Build `/admin` dashboard in `src/frontend/src/app/admin/page.tsx`
- [x] T036 [P] [US3] Build `/forbidden` page in `src/frontend/src/app/forbidden/page.tsx`

**Checkpoint**: Role separation enforced in API and UI

---

## Phase 6: User Story 4 - Suspended account interceptor (Priority: P2)

**Goal**: Suspended users blocked at login and mid-session with a dispute link.

**Independent Test**: Quickstart Q4/Q5; `test_suspended_*`.

### Tests for User Story 4

- [x] T037 [P] [US4] Test suspended login → 403 `account_suspended` + `dispute_url`, no cookie, audit `auth.login_denied_suspended`; suspended mid-session → 403 + cookie cleared in `src/backend/tests/test_auth_flow.py`

### Implementation for User Story 4

- [x] T038 [US4] Return `account_suspended` with `DISPUTE_CONTACT_URL` from login and `get_current_user`, clearing cookie, in `src/backend/app/services/auth_service.py` and `src/backend/app/deps.py`
- [x] T039 [P] [US4] Build friendly `/suspended` page with Meowtor and dispute contact link in `src/frontend/src/app/suspended/page.tsx`
- [x] T040 [US4] Route `account_suspended` from DAL and dev-login form to `/suspended` in `src/frontend/src/lib/auth.ts` and `src/frontend/src/components/DevLoginForm.tsx`

---

## Phase 7: User Story 5 - Failed sign-in and sign-out (Priority: P2)

**Goal**: Google code flow with state/PKCE/nonce, 400 on bad tokens, error banner, logout.

**Independent Test**: Quickstart Q6/Q7; `tests/test_google.py`.

### Tests for User Story 5

- [x] T041 [P] [US5] Test `google-login` invalid token → 400 `oauth_failed`, valid (mocked) token → 200 + cookie, unverified email → 400 in `src/backend/tests/test_google.py`
- [x] T042 [P] [US5] Test `google/start` sets state cookie + PKCE params; callback with mismatched state → `/login?error=oauth_failed`; callback success (mocked exchange) → cookie + redirect in `src/backend/tests/test_google.py`
- [x] T043 [P] [US5] Test cookie flags (HttpOnly, SameSite=Lax, Path=/, Secure when enabled), logout clears cookie, CSRF Origin check rejects cross-site POST in `src/backend/tests/test_security.py`

### Implementation for User Story 5

- [x] T044 [US5] Implement Google auth URL builder, PKCE, code exchange and ID-token verification in `src/backend/app/services/google_oauth.py`
- [x] T045 [US5] Implement `GET /api/auth/google/start`, `GET /api/auth/google/callback`, `POST /api/auth/google-login`, `POST /api/auth/logout` in `src/backend/app/routers/auth.py`
- [x] T046 [P] [US5] Implement Sign-out button in `src/frontend/src/components/SignOutButton.tsx` and error banner messages on `/login`

---

## Phase 8: User Story 6 - Developer sign-in for local demos (Priority: P3)

**Goal**: Dev sign-in gated by env, impossible in production.

**Independent Test**: `test_dev_login_disabled_returns_404`, `test_production_refuses_dev_login`.

- [x] T047 [P] [US6] Test dev-login disabled → 404 and production + dev-login → settings error in `src/backend/tests/test_security.py`
- [x] T048 [US6] Show "Dev sign-in" panel only when `/api/auth/config` reports it enabled in `src/frontend/src/app/login/page.tsx`

---

## Phase 9: Polish & Cross-Cutting Concerns

- [x] T049 [P] Write `src/README.md` (run both apps, env vars, Google OAuth client setup, Supabase migration, tests)
- [x] T050 Run `uv run pytest`, `npm run lint`, `npm run build`
- [x] T051 Run quickstart.md validation end-to-end (both servers, dev sign-in through the Next.js rewrite)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: no dependencies
- **Foundational (Phase 2)**: depends on Setup — blocks all stories
- **US1 (Phase 3)**: depends on Foundational; MVP
- **US2, US3 (Phases 4–5)**: depend on Foundational; reuse US1 login endpoints for their tests
- **US4, US5 (Phases 6–7)**: depend on Foundational; US5's Google path reuses `complete_login` from T014
- **US6 (Phase 8)**: depends on T023
- **Polish (Phase 9)**: after all stories

### Within Each User Story

- Tests written first and observed failing, then implementation
- Services before endpoints; endpoints before pages

### Parallel Opportunities

- T003/T004 alongside T002; T007–T010, T013 in parallel
- Frontend page tasks marked [P] in different files can proceed while backend tests run

## Parallel Example: User Story 1

```bash
Task: "T020 first-time flow test in src/backend/tests/test_auth_flow.py"
Task: "T025 /login page in src/frontend/src/app/login/page.tsx"
Task: "T026 /onboarding page in src/frontend/src/app/onboarding/page.tsx"
```

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Phase 1 + Phase 2
2. Phase 3 (dev sign-in → onboarding → dashboard)
3. Validate with Quickstart Q1

### Incremental Delivery

1. US2 deep-links → US3 role guards → US4 suspension → US5 Google + logout → US6 dev gating
2. Each story adds one quickstart row (Q2–Q8) that must keep passing

## Notes

- [P] tasks = different files, no dependencies
- Commit after each logical group
