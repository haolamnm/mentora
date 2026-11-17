# Feature specification: Google sign-in and server-owned onboarding
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

Created 2026-11-15. Sprint 4 lane: SCRUM-57 (S4-05), FG1 / UC-01. Implements the identity policy already written in `docs/requirements/vision_document.md` and `specs/constitution.md` Rule 5 (Google OAuth SSO); it does not change that policy.

## Stories and acceptance
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

A returning person signs in with a personal or school Google account and lands in the app with a server-issued HTTP-only session. A first-time person signs in the same way, then chooses learner or mentor in a server-owned onboarding step before any account exists. The browser never sends a user id, role or provider subject.

Acceptance, each covered by an endpoint or database test in `backend/tests/test_auth.py`:

- New account: start → provider callback → onboarding (`learner` or `mentor`) → 201 with a working session.
- Returning account: start → callback → session with the same `users.id`, no second account.
- Expired session: a session row past `expires_at` yields 401 on every protected route.
- Forged identity or role: an `admin` role, an extra `user_id`/`name` field, or a missing ticket is 422 and does not consume the ticket.
- Single use: an OAuth state or sign-up ticket works once; a replay or an expired row yields 401/409.
- Account safety: a verified email links a provisioned account without a Google identity; a different Google subject claiming the same email is refused with 409 instead of taking over the account.
- Provider failure: a provider error becomes a stable error code in the redirect, never a raw provider message or credential.
- Logout revokes only the presented session; other sessions stay valid (PA3 behaviour preserved).
- Demo sign-in remains available only when `MENTORA_DEMO_AUTH=1`.

## Constraints and remaining scope
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

No identity claim is read from a request body. The authorization code is exchanged server-side over TLS and the profile is read from Google's userinfo endpoint with the resulting access token, so no client-supplied token is verified or trusted. State is a single-use random value stored as a SHA256 hash. Sessions already exist in PA3; this work keeps their hashed-token storage and adds a configurable lifetime.

Real Google verification requires `MENTORA_GOOGLE_CLIENT_ID`, `MENTORA_GOOGLE_CLIENT_SECRET` and a redirect URI registered in the Google Cloud console. Without them the API reports `provider_not_configured` (503) and `/api/auth/providers` says `google: false`; it never falls back to a fake identity outside test code.

Remaining, explicitly outside this task:

- A styled sign-in/onboarding screen is the connected-UI lane (Tri Le); this task ships the backend contract and a thin handoff page.
- Administrator rights are assigned separately (`users.role='admin'` arrives with SCRUM-59) and can never be self-selected here. Credential review is SCRUM-68.
- Email/password authentication is not implemented because the requirement documents specify Google SSO.

## Update 2026-11-16: Supabase Auth bridge
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

The browser now owns a Supabase Auth session for real Google sign-in. It sends the access token as `Authorization: Bearer …`; the backend verifies it through Supabase's `/auth/v1/user` endpoint and maps the Supabase subject (`id`) to the app `users.id`. A first-time user is returned as `status: "pending"` by `/api/me`; `POST /api/auth/onboarding` creates the app row with the Supabase subject as its id and the chosen learner/mentor role. The Supabase `auth.users` row is the Google identity; the app keeps ownership of roles, onboarding and RLS (`mentora.user_id`).

The legacy demo session cookie and the backend-owned Google OAuth flow remain available as fallbacks during the migration. `/api/auth/config` exposes `supabase_google_enabled` separately; the UI uses Supabase Auth only when the Supabase project has the Google provider enabled, otherwise it keeps the backend flow. Enabling the provider and the exact callback URLs are documented in `docs/deployment.md`.

Account linking follows the same rule as the backend flow: only a confirmed email may match a provisioned app row. Supabase's `email_confirmed_at` is required before `users.email` is used, so an unconfirmed address is ignored and can never inherit an existing role.

Covered by `backend/tests/test_supabase_auth.py`: pending `/me`, onboarding creating an active app user with the subject id, a 403 for protected routes before onboarding, invalid-token rejection, idempotent onboarding, verified-email linking, unverified-email takeover refusal and the legacy demo path. The real Google provider is still a dashboard prerequisite; the tests use a verified Supabase token/identity, not a fake app identity.
