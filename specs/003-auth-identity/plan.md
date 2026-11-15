# Implementation plan: Google sign-in and server-owned onboarding
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

## Layers
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

- `backend/migrations/003_auth_identity.sql` — additive `users.email`/`users.onboarded_at`, unique verified email, `identities`, `oauth_states`, `signup_tickets`. Idempotent; PA3 tables untouched.
- `backend/mentora/features/auth/provider.py` — **Adapter** `GoogleProvider` (authorization-code flow, server-side exchange, userinfo read, stable `ProviderError`) plus `configured_provider()`.
- `backend/mentora/features/auth/repository.py` — identity/session SQL on the caller's connection.
- `backend/mentora/features/auth/service.py` — **Service Layer** owning authorization, transaction scope, account linking and session issue; no transaction is held across the provider call.
- `backend/mentora/features/auth/api.py` — thin routes; `auth_router(service)` matches the other feature packages.
- `backend/mentora/core/config.py` — Google client id/secret/redirect URI, app URL, session hours. `core/security.py` still owns cookie→user resolution.

## Flow
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

1. `GET /api/auth/google/start` stores a hashed single-use state (10 min) and 302s to Google.
2. Google returns `code`/`state` to `GET /api/auth/google/callback`; the state is consumed inside its own transaction, then the code is exchanged without an open transaction.
3. Known `(provider, subject)` → issue session, 302 to `/learn`.
4. Unknown identity with a verified email that already belongs to a provisioned account → link the identity once, issue session. Different subject on an account that already has an identity → 409 `account_exists`.
5. Unknown identity otherwise → 15-minute single-use sign-up ticket, 302 to `/signin?ticket=…`. No account exists yet.
6. `POST /api/auth/onboarding {ticket, role}` consumes the ticket, inserts the user with the chosen role, links the identity and issues the session. Role is a `Literal["learner","mentor"]`, so `admin` is rejected by validation.

## Risks and mitigations
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

- Open redirect: the callback redirects to fixed configured paths only; no user-supplied `next` is honoured.
- CSRF: unguessable single-use state plus the existing foreign-origin rejection on mutating requests, `SameSite=Strict` cookies.
- Double onboarding: ticket consumption is an `UPDATE … WHERE used_at IS NULL` inside the service transaction, and `one_identity_per_provider_account` makes a second account for the same identity impossible. `UniqueViolation` maps to 409, not a 500.
- Transaction scope: provider network calls run outside the database transaction, as the learning feature already requires.
- Test isolation: `backend/tests/conftest.py` now truncates identity tables with the existing disposable database; no test touches `mentora_s4`.

## Verification
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

`cd backend && uv run ruff check . && uv run ruff format --check . && uv run pytest -q` against PostgreSQL from `compose.yaml`. The browser flow (real Google redirect) is verified separately once credentials exist, and that evidence is recorded in the Jira comment.
