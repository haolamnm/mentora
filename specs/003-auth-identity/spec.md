# Feature specification: Google sign-in and server-owned onboarding
Performed: Nguyen Minh Duc (AI-assisted) | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

Created 2026-11-15. Sprint 4 lane: SCRUM-57 (S4-05), FG1 / UC-01. Implements the identity policy already written in `docs/requirements/vision_document.md` and `specs/constitution.md` Rule 5 (Google OAuth SSO); it does not change that policy.

## Stories and acceptance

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

No identity claim is read from a request body. The authorization code is exchanged server-side over TLS and the profile is read from Google's userinfo endpoint with the resulting access token, so no client-supplied token is verified or trusted. State is a single-use random value stored as a SHA256 hash. Sessions already exist in PA3; this work keeps their hashed-token storage and adds a configurable lifetime.

Real Google verification requires `MENTORA_GOOGLE_CLIENT_ID`, `MENTORA_GOOGLE_CLIENT_SECRET` and a redirect URI registered in the Google Cloud console. Without them the API reports `provider_not_configured` (503) and `/api/auth/providers` says `google: false`; it never falls back to a fake identity outside test code.

Remaining, explicitly outside this task:

- The styled sign-in and onboarding screens (`/login`, `/onboarding`, `/auth/callback`) are specified in `009-connected-discovery-auth-ui` (Tri Le).
- Administrator rights are assigned separately: `users.role` allows `admin` since `backend/migrations/004_profiles_credentials.sql`, an administrator sets it in the database, and onboarding can never select it (`role` is `Literal["learner", "mentor"]`). Credential review is SCRUM-68 (`005-credential-review`).
- Account suspension (UC-01 alternative 4d) is specified in `specs/015-account-suspension/`.
- Email/password authentication is not implemented because the requirement documents specify Google SSO.

## Update 2026-11-16: Supabase Auth bridge

The browser now owns a Supabase Auth session for real Google sign-in. It sends the access token as `Authorization: Bearer …`; the backend verifies it through Supabase's `/auth/v1/user` endpoint and maps the Supabase subject (`id`) to the app `users.id`. A first-time user is returned as `status: "pending"` by `/api/me`; `POST /api/auth/onboarding` creates the app row with the Supabase subject as its id and the chosen learner/mentor role. The Supabase `auth.users` row is the Google identity; the app keeps ownership of roles, onboarding and RLS (`mentora.user_id`).

The legacy demo session cookie and the backend-owned Google OAuth flow remain available as fallbacks during the migration. `/api/auth/config` exposes `supabase_google_enabled` separately; the UI uses Supabase Auth only when the Supabase project has the Google provider enabled, otherwise it keeps the backend flow. Enabling the provider and the exact callback URLs are documented in `docs/deployment.md`.

Account linking follows the same rule as the backend flow: only a confirmed email may match a provisioned app row. Supabase's `email_confirmed_at` is required before `users.email` is used, so an unconfirmed address is ignored and can never inherit an existing role.

Covered by `backend/tests/test_supabase_auth.py`: pending `/me`, onboarding creating an active app user with the subject id, a 403 for protected routes before onboarding, invalid-token rejection, idempotent onboarding, verified-email linking, unverified-email takeover refusal and the legacy demo path. The real Google provider is still a dashboard prerequisite; the tests use a verified Supabase token/identity, not a fake app identity.

## Detailed specification of the final product

Written on 2026-12-24 from the merged code and the PA5 test cases. The text above is the original specification and is kept as it was, so this part documents the behaviour; it did not guide the first implementation.

### User stories

| ID | Story | Priority |
| --- | --- | --- |
| US1 | A person with a Google account gets into Mentora without a new password. | P1 |
| US2 | A new person chooses learner or mentor and a display name. | P1 |
| US3 | A person signs out, and nobody can continue on that device. | P1 |
| US4 | A person who opened a link comes back to it after sign-in. | P2 |

### Functional requirements

- **FR-001**: Identity comes only from a verified Supabase token or from the server's session cookie, never from a request body or address.
- **FR-002**: A sign-in attempt and a sign-up ticket each work once and expire.
- **FR-003**: The role is learner or mentor. `admin` is refused with 422.
- **FR-004**: The display name has 1–80 characters. It is the name the person typed, not the Google name.
- **FR-005**: An existing account is linked by email only if the provider confirmed that email. A second Google identity with the same email is refused.
- **FR-006**: The session cookie is `HttpOnly` and `SameSite=Strict`, and `Secure` on HTTPS. The database stores only a hash of the token.
- **FR-007**: Signing out ends the presented session. Sessions on other devices stay.
- **FR-008**: The return address must be a path inside Mentora. Another site, a sign-in page, an API address and hidden control characters are refused.
- **FR-009**: A suspended account is stopped at the next request with a reason (`specs/015-account-suspension/`).

### Edge cases

- The person refuses consent at Google: the page says so, and nothing is stored.
- A callback address is opened twice: the second time is refused.
- The browser removes a tab from `/<tab>/example.com`, which would make it another site (BUG-11).

### Data

Tables: `users`, `identities`, `oauth_states`, `signup_tickets`, `sessions`.

### Success criteria

| ID | Criterion | Checked by |
| --- | --- | --- |
| SC-001 | 0 accounts with a role the person was not allowed to choose | TC-01-04 |
| SC-002 | 0 return addresses outside Mentora for 5,000 random inputs | `frontend/tests/lib.test.ts` |
| SC-003 | 0 private routes answer without a session | TC-01-10, `test_api_surface.py` |

### Acceptance scenarios

These scenarios are the executed system test cases, so they show what the product does now. `scripts/test_docs.py` keeps the table up to date.

#### UC-01

<!-- generated: scenarios UC-01 -->

| Case | Given | When | Then | Run 10 |
| --- | --- | --- | --- | --- |
| TC-01-01 | A Google account Mentora has never seen, named 'Nguyễn Văn An'. Google sign-in is answered by a stand-in for Google's consent screen. | 1. Enter a landing question and continue with Google. 2. Choose 'I'm stuck on something'. 3. Change the display name to 'An Pham'. 4. Check the original need, edit it and finish. | Step 4 shows the exact landing question. A learner account named 'An Pham' exists and mentor search opens with the edited need. | Pass |
| TC-01-02 | A valid sign-up ticket. | 1. Finish onboarding with the mentor role. 2. Read the current account. | HTTP 201; the account has the mentor role and is active. | Pass |
| TC-01-03 | An account created earlier with the same Google account. Google sign-in is answered by a stand-in for Google's consent screen. | 1. Continue with Google. | The user is signed in without the onboarding steps. | Pass |
| TC-01-04 | A valid sign-up ticket. | 1. Send the onboarding request with role 'admin'. 2. Count administrators before and after. | The request is refused and no administrator is created. | Pass |
| TC-01-05 | Signed out. Google sign-in is answered by a stand-in for Google's consent screen. | 1. Continue with Google. 2. Refuse consent at Google. | The sign-in page says the person cancelled and nothing was saved. | Pass |
| TC-01-06 | A sign-in attempt that already succeeded. | 1. Open the same Google callback address again. | Return to the sign-in page with an error; no session cookie is set. | Pass |
| TC-01-07 | A sign-up ticket that was already used. | 1. Finish onboarding again with the same ticket. | HTTP 409 "This sign-up expired or was already used." | Pass |
| TC-01-08 | On onboarding step 2. | 1. Replace the display name with spaces. 2. Continue. | The step stays open and shows "Enter the name other people will see." | Pass |
| TC-01-09 | A session that expired. | 1. Open /booking?course=cs162. | The sign-in page says the session expired and keeps the address as the return target. | Pass |
| TC-01-10 | Signed out. | 1. Request bookings, slots, mentors, connections, progress, reviews, resources, the feed and the credential queue. | Every request answers HTTP 401. | Pass |
| TC-01-11 | Signed in on two devices. | 1. Choose Sign out on the first. 2. Reuse its old cookie. 3. Use the second device. | The old cookie answers HTTP 401; the second device stays signed in. | Pass |
| TC-01-12 | Signed in. | 1. Open /login?next=//example.com. | The browser stays on Mentora. | Pass |
| TC-01-13 | An account linked to Google account A. | 1. Sign in with Google account B that reports the same email. | Return to the sign-in page with account_exists; no session. | Pass |
| TC-01-14 | Signed in as an administrator. | 1. Open the Mentora home address. | The administration page opens. | Pass |
| TC-01-15 | Signed in as a learner. | 1. Open /login?next=/%09/example.com. 2. Open /login?next=/%0D/example.com. | The browser stays on Mentora both times. | Pass |

<!-- /generated -->
