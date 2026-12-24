# Tasks: Google sign-in and server-owned onboarding (FG1, SCRUM-57)
Performed: Nguyen Minh Duc (AI-assisted) | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

**Input**: `specs/003-auth-identity/spec.md`, `plan.md`

**Prerequisites**: PA3 session cookies and `users` table (`001-session-booking`)

> Rewritten on 2026-11-28 into the Spec Kit task format; the earlier table version is in Git history. Every ticked task names the file that proves it.

## Format: `[ID] [P?] [Story] Description`

- **[Story]**: US1 new account, US2 returning account, US3 account safety, US4 sign-out and expiry, US5 Supabase Auth bridge

## Phase 1: Foundational

- [x] T001 `users.email`, `users.onboarded_at`, `identities`, `oauth_states`, `signup_tickets` in `backend/migrations/003_auth_identity.sql`
- [x] T002 [P] Lock identity tables away from Supabase's public roles in `backend/migrations/006_lock_auth_tables.sql`
- [x] T003 [P] Config `MENTORA_GOOGLE_CLIENT_ID`, `MENTORA_GOOGLE_CLIENT_SECRET`, `MENTORA_GOOGLE_REDIRECT_URI`, `MENTORA_APP_URL`, `MENTORA_SESSION_HOURS` in `backend/mentora/core/config.py` and `backend/.env.example`
- [x] T004 Adapter `GoogleProvider` with stable `ProviderError` in `backend/mentora/features/auth/provider.py`

## Phase 2: User Story 1 - New account (P1)

- [x] T005 [P] [US1] Test `test_new_google_account_completes_server_owned_onboarding` in `backend/tests/test_auth.py`
- [x] T006 [US1] State and ticket handling in `backend/mentora/features/auth/repository.py` (single-use `UPDATE … RETURNING`)
- [x] T007 [US1] `start`, `callback`, `onboard` in `backend/mentora/features/auth/service.py`; routes `GET /api/auth/google/start`, `GET /api/auth/google/callback`, `POST /api/auth/onboarding`

## Phase 3: User Story 2 - Returning account (P1)

- [x] T008 [US2] Test `test_returning_account_signs_in_without_onboarding`; callback issues the session and redirects to `/learn`

## Phase 4: User Story 3 - Account safety (P1)

- [x] T009 [P] [US3] Tests for linking, takeover refusal, forged role and identity, single-use and expired tickets and state in `backend/tests/test_auth.py`
- [x] T010 [US3] Role allow-list `Literal["learner", "mentor"]` in `backend/mentora/features/auth/models.py`; 409 `account_exists` mapping in the service

## Phase 5: User Story 4 - Sign-out and expiry (P2)

- [x] T011 [US4] Tests `test_expired_session_is_rejected`, `test_logout_revokes_only_the_current_session`, `test_session_cookie_is_http_only`, and `test_auth_booking_regression.py::test_expired_session_rejected_on_every_protected_route`
- [x] T012 [US4] `POST /api/auth/logout` and the HTTP-only, `SameSite=Strict` session cookie in `backend/mentora/features/auth/api.py`

## Phase 6: User Story 5 - Supabase Auth bridge (P1)

- [x] T013 [P] [US5] Tests in `backend/tests/test_supabase_auth.py` (pending until onboarding, invalid token, idempotent onboarding, verified-email linking, unverified-email refusal, legacy demo session)
- [x] T014 [US5] Bearer-token verification against Supabase in `backend/mentora/core/supabase_auth.py`; Supabase subject mapped through `users.auth_user_id` (`backend/migrations/007_supabase_auth.sql`)
- [x] T015 [US5] `GET /api/auth/config` exposing `supabase_google_enabled`

## Phase 7: Polish

- [x] T016 Sign-in, onboarding and callback screens (`009-connected-discovery-auth-ui`)
- [x] T017 API contract section in `docs/pa4-implementation/api-contracts.md`
- [x] T018 Account suspension: built in `specs/015-account-suspension/` (UC-16)

## PA5 (2026-12-24)

- [x] P5-1 Keep the display name the person typed (BUG-01) and explain a refusal at Google (BUG-02)
- [x] P5-2 Refuse hidden control characters in the return address (BUG-11)
- [x] P5-3 Alternative flows of UC-01 executed as system tests
