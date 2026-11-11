# Feature Specification: Google SSO Authentication & Role Onboarding

**Feature Branch**: `feat/scrum-40-auth` (Jira SCRUM-40 / PA3-CODE-03)

**Created**: 2026-11-11

**Status**: Implemented

**Input**: User description: "Implement full-stack authentication: Google SSO login, secure HTTP-only cookies, role onboarding (Mentee vs Mentor), role-protected routes, and a suspended-account interceptor with a friendly dispute contact link. Connect a Next.js 16 frontend with a FastAPI backend auth router: token exchange, JWT cookie issuance, onboarding role selection, route guards. DoD: end-to-end working auth flow."

**Traceability**: UC-01 "Sign In with Google Account" (`docs/requirements/use_cases.md`), SAD §4.1 "Student Login and Role Onboarding" (`docs/analysis-and-design/software_architecture_document.md`), Constitution Principle 5 and §3 stack boundaries (`src/constitution.md`).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - First-time sign-in and role onboarding (Priority: P1)

A learner who has never used Mentora clicks "Sign in with Google", picks any Google
account (personal or school-issued, no domain restriction), and is taken to a short
onboarding screen where they choose whether they are a **Mentee** (looking for help)
or a **Mentor** (offering help) and their school level (**High school / THPT** or
**University / ĐH**). After confirming, they land on the dashboard for the role they chose.

**Why this priority**: Without this journey nobody can enter the product; every other
use case (UC-02 … UC-11) has "user is authenticated" as a precondition.

**Independent Test**: With an empty user table, sign in as a new identity, complete
onboarding as Mentee + High school, and observe the Mentee dashboard greeting the user.

**Acceptance Scenarios**:

1. **Given** no account exists for `minhtran2009@gmail.com`, **When** the user completes Google sign-in, **Then** an account is created in the *pending* state, a session cookie is issued, and the user is sent to `/onboarding`.
2. **Given** a pending account, **When** the user submits role = Mentee and school level = High school, **Then** the account becomes *active* with role *mentee*, a profile is created, and the user is sent to `/mentee`.
3. **Given** a pending account, **When** the user submits role = Mentor and school level = University, **Then** the account becomes *active* with role *mentor*, the profile is marked as a (not yet verified) mentor, and the user is sent to `/mentor`.
4. **Given** a pending account, **When** a crafted request tries to choose role = *admin*, **Then** the request is rejected and the account stays pending.
5. **Given** an already-onboarded account, **When** the onboarding endpoint is called again, **Then** it is rejected (role changes are an admin-only action).

---

### User Story 2 - Returning user sign-in with deep-link return (Priority: P1)

A returning Mentee or Mentor signs in and goes straight to their dashboard. If they
originally tried to open a protected page (for example a bookmarked `/mentor/...`
URL) they are returned to that page after signing in, as long as it belongs to their role.

**Why this priority**: The majority of sign-ins are returning users; skipping
onboarding and honouring deep links is the core "it just works" experience.

**Independent Test**: Seed an active mentee, open `/mentee` while signed out, confirm
redirect to `/login?next=/mentee`, sign in, confirm arrival at `/mentee`.

**Acceptance Scenarios**:

1. **Given** an active mentee, **When** they sign in from `/login`, **Then** they are sent to `/mentee` without seeing onboarding.
2. **Given** a signed-out visitor opening `/mentee`, **When** the page is requested, **Then** they are redirected to `/login?next=%2Fmentee` and, after sign-in, returned to `/mentee`.
3. **Given** a `next` value that is an absolute or protocol-relative URL (e.g. `//evil.example`), **When** sign-in completes, **Then** it is ignored and the user goes to their role dashboard (no open redirect).

---

### User Story 3 - Role-protected areas (Priority: P1)

Each role has its own area (Mentee, Mentor, Admin). A user can only open the area of
their own role; trying another area shows a friendly "You don't have access" page in
the UI and returns `403` from the API.

**Why this priority**: Role separation is a security invariant (Constitution Principle 5)
and a prerequisite for admin-only features (UC-10, UC-11).

**Independent Test**: Sign in as a mentee, open `/admin` and `/mentor`, observe
`/forbidden`; call `GET /api/admin/overview` and observe `403`.

**Acceptance Scenarios**:

1. **Given** a signed-in mentee, **When** they open `/admin`, **Then** they see the Forbidden page.
2. **Given** a signed-in mentee, **When** they call a mentor-only or admin-only API, **Then** the API returns `403` with code `forbidden_role`.
3. **Given** no session, **When** any protected API is called, **Then** it returns `401` with code `not_authenticated`.
4. **Given** a pending (not yet onboarded) user, **When** they call a dashboard API or open a dashboard page, **Then** the API returns `403 onboarding_required` and the UI sends them to `/onboarding`.

---

### User Story 4 - Suspended account interceptor (Priority: P2)

An administrator has suspended an account (e.g. after a report). When that person
signs in — or is already signed in and keeps browsing — they are not let in. Instead
they see a calm "Account under review" page with the Meowtor mascot and a clear link
to contact the moderation team to dispute the decision.

**Why this priority**: Required by UC-01 alt-flow 4a and moderation (UC-11), but
only affects a small number of users.

**Independent Test**: Mark a user suspended, sign in as them, observe `/suspended`
with a working dispute link; call `GET /api/auth/me` with a pre-existing cookie and
observe `403 account_suspended` with `dispute_url`.

**Acceptance Scenarios**:

1. **Given** a suspended account, **When** the user signs in, **Then** no session cookie is issued and the user is sent to `/suspended`.
2. **Given** a user with a valid cookie who has since been suspended, **When** any protected API is called, **Then** it returns `403` with body `{code: "account_suspended", dispute_url: ...}` and the session cookie is cleared.
3. **Given** the Suspended page, **When** the user clicks "Contact the review team", **Then** the configured dispute contact (mailto/form URL) opens.

---

### User Story 5 - Failed sign-in and sign-out (Priority: P2)

If Google sign-in fails or is cancelled the user sees a "Sign-in failed, please try
again" banner on the login page. Signed-in users can sign out from any dashboard,
which removes the session.

**Why this priority**: Required by UC-01 alt-flow 3b; sign-out is a basic hygiene need.

**Independent Test**: Submit an invalid Google ID token → `400`; open
`/login?error=oauth_failed` → banner visible; click Sign out → cookie cleared, `/api/auth/me` → `401`.

**Acceptance Scenarios**:

1. **Given** an invalid, expired or wrong-audience Google token, **When** it is exchanged, **Then** the API returns `400` with code `oauth_failed` and the UI shows the banner.
2. **Given** the user cancels on the Google consent screen or the OAuth `state` does not match, **When** Google redirects back, **Then** the user lands on `/login?error=oauth_failed`.
3. **Given** a signed-in user, **When** they sign out, **Then** the session cookie is expired and subsequent protected requests return `401`.

---

### User Story 6 - Developer sign-in for local demos (Priority: P3)

Developers and graders without Google OAuth credentials can sign in locally with an
email + name through a clearly labelled "Dev sign-in" panel. It uses exactly the
same account creation, suspension and session logic as Google sign-in, and is
impossible to enable in production.

**Why this priority**: Enables end-to-end demos and automated tests; not user-facing.

**Independent Test**: With `AUTH_DEV_LOGIN_ENABLED=true`, the panel appears and works;
with it unset the panel is hidden and `POST /api/auth/dev-login` returns `404`.

**Acceptance Scenarios**:

1. **Given** dev login is disabled, **When** `POST /api/auth/dev-login` is called, **Then** it returns `404`.
2. **Given** `ENVIRONMENT=production` and `AUTH_DEV_LOGIN_ENABLED=true`, **When** the backend starts, **Then** it refuses to start.

### Edge Cases

- Email case differences (`Minh@Gmail.com` vs `minh@gmail.com`) map to the same account (case-insensitive unique email).
- Google account with an unverified email (`email_verified=false`) is rejected as `oauth_failed`.
- Expired or tampered session JWT → treated as signed out (`401`), cookie cleared.
- A JWT issued before onboarding still says `status=pending`; the server re-reads status/role from the database on every request, so promotions, demotions and suspensions take effect immediately; onboarding re-issues the cookie.
- Cross-site form POST to a state-changing endpoint (CSRF) → rejected `403 csrf_failed` by the Origin check, and the SameSite=Lax cookie is not attached anyway.
- Stale cookie on `/login` must not cause a redirect loop: `/login` only redirects away after the server confirms the session.
- `next` parameter pointing to another role's area is dropped in favour of the user's own dashboard.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST allow sign-in with any Google account; no email-domain restriction at any layer.
- **FR-002**: System MUST verify Google identity server-side (ID token signature, issuer, audience, expiry, nonce, `email_verified`) and protect the OAuth round-trip with a `state` value bound to the browser.
- **FR-003**: System MUST find the user by case-insensitive email, or create a new user with status *pending* on first sign-in.
- **FR-004**: System MUST issue the session as a signed JWT (claims `sub`, `role`, `status`, `iat`, `exp`) stored only in an `HttpOnly`, `Secure` (configurable for localhost), `SameSite=Lax`, `Path=/` cookie; tokens MUST NOT be exposed to JavaScript or stored in localStorage.
- **FR-005**: Session lifetime MUST be short (default 60 minutes).
- **FR-006**: Pending users MUST complete onboarding by choosing role *mentee* or *mentor* and school level *high_school* or *university*; *admin* MUST NOT be self-selectable; onboarding MUST be accepted only while status is *pending*.
- **FR-007**: System MUST expose `GET /api/auth/me` returning the current user's id, email, name, role, status and school level.
- **FR-008**: System MUST enforce role-based access on the API via a reusable `require_role` guard returning `401 not_authenticated`, `403 onboarding_required`, `403 forbidden_role` or `403 account_suspended` as appropriate.
- **FR-009**: Suspended users MUST receive `403` with `{code: "account_suspended", dispute_url}`; no session is issued at sign-in and any existing session cookie is cleared.
- **FR-010**: The web app MUST intercept requests to protected pages, redirecting signed-out visitors to `/login?next=<path>`, pending users to `/onboarding`, suspended users to `/suspended`, and wrong-role users to `/forbidden`.
- **FR-011**: After sign-in the system MUST route: first-time → `/onboarding` → role dashboard; returning → sanitized `next` (same-origin relative path permitted for the role) or role dashboard; suspended → `/suspended`.
- **FR-012**: State-changing API requests (POST/PUT/PATCH/DELETE) MUST be rejected unless their `Origin` (or `Referer`) matches the configured frontend origin.
- **FR-013**: System MUST record `auth.user_created`, `auth.login`, `auth.login_denied_suspended`, `auth.onboarding_completed` and `auth.logout` events in `audit_logs`.
- **FR-014**: Failed or cancelled Google sign-in MUST show "Sign-in failed, please try again" on the login page (`400 oauth_failed` from the API).
- **FR-015**: Users MUST be able to sign out, which expires the session cookie.
- **FR-016**: A developer-only email sign-in MUST exist behind `AUTH_DEV_LOGIN_ENABLED=true`, MUST reuse the same find-or-create and session code path, and MUST be impossible to enable when `ENVIRONMENT=production`.

### Key Entities *(include if feature involves data)*

- **User**: a person identified by email; has full name, a role (mentee/mentor/admin), an account status (active/pending/suspended), last sign-in time.
- **Role**: lookup of the three platform roles.
- **Account Status**: lookup of active / pending / suspended.
- **Profile**: one per onboarded user; display name, school level (high_school/university), mentor flag, verification flag (admin-only).
- **Audit Log**: append-only record of who did what to which entity and when.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A first-time user can go from the login page to their role dashboard in under 60 seconds and at most 3 interactions after Google consent (choose role, choose level, confirm).
- **SC-002**: A returning user reaches their dashboard with zero extra screens after Google consent.
- **SC-003**: 100% of protected API endpoints reject unauthenticated (401) and wrong-role (403) calls in the automated test suite.
- **SC-004**: 0 session tokens are readable from client-side JavaScript (cookie is HttpOnly; verified by automated test of cookie flags).
- **SC-005**: A suspended user is blocked on their very next request after suspension (no waiting for token expiry).

## Assumptions

- Any Google account may sign in (UC-01); institutional domains are only an onboarding hint, never a gate (database README).
- The database schema is the team's `database/migrations/001_initial_schema.sql`; this feature does not change it. Because `users.role_id` is `NOT NULL`, a pending user is stored with the placeholder role *mentee* until onboarding sets the real role.
- Suspension is performed by an administrator (UC-11, out of scope here); local development provides a seeded suspended demo account and a CLI command to change a user's status.
- The Cloudflare Worker edge proxy and rate limiting described in UC-01 are deployment concerns outside this feature; locally the Next.js rewrite plays the same-origin proxy role.
- Real Google OAuth credentials are supplied per environment; local demos use the dev sign-in.
