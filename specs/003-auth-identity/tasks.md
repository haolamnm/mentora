# Tasks: Google sign-in and server-owned onboarding (SCRUM-57)
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

| Task | Implementation / evidence |
| --- | --- |
| Schema | `backend/migrations/003_auth_identity.sql`; re-runs on PA3 data and on an empty database |
| Provider adapter | `backend/mentora/features/auth/provider.py`; `GoogleProvider` + `ProviderError`; fake provider only in tests |
| Repository | `backend/mentora/features/auth/repository.py`; single-use state/ticket `UPDATE … RETURNING`, hashed session tokens |
| Service | `backend/mentora/features/auth/service.py`; role allow-list, account-linking rules, 409/401 mapping |
| Routes | `GET /api/auth/providers`, `GET /api/auth/google/start`, `GET /api/auth/google/callback`, `POST /api/auth/onboarding`, `POST /api/auth/logout`; legacy `/api/demo/*`, `/api/logout` and `/api/me` preserved |
| Config | `MENTORA_GOOGLE_CLIENT_ID`, `MENTORA_GOOGLE_CLIENT_SECRET`, `MENTORA_GOOGLE_REDIRECT_URI`, `MENTORA_APP_URL`, `MENTORA_SESSION_HOURS` in `backend/.env.example` |
| Tests | `backend/tests/test_auth.py` — 18 cases: new/returning account, linking, takeover refusal, forged role/identity, replay, expiry, provider failure/unconfigured, expired session, logout isolation, cookie flags |
| Frontend handoff | Redirect contract only (`/signin?ticket=…`, `/signin?error=<code>`, `/learn`); the styled sign-in/onboarding screen remains the connected-UI lane (Tri Le, no page exists yet) |
| Docs | `specs/003-auth-identity/{spec,plan,tasks}.md`, `docs/pa4-implementation/api-contracts.md` auth section |

Human peer PR approval remains required; real Google redirect evidence is attached to Jira, not claimed before it exists.
