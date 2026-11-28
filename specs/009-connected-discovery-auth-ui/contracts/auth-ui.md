# Proposed contract: authentication endpoints consumed by the UI (for S4-05)
Performed: Claude Code assisting Tri Le. Reviewed: pending — Nguyen Minh Duc (S4-05 owner) and Hao Lam (contract owner). Edited: Tri Le.

This is the shape `frontend/src/lib/session.ts` calls today. It adapts the PA3 conventions in `backend/mentora/features/auth/` (roles `learner`/`mentor`, `mentora_session` HTTP-only cookie, `/api/me`, `/api/logout`) and the earlier SCRUM-40 design. Minh may change it; if so, only `session.ts` needs updating. Errors use the learning-core shape `{"detail": {"code": "...", "message": "..."}}`.

## Endpoints
Performed: Claude Code assisting Tri Le. Reviewed: pending. Edited: Tri Le.

| Method and path | Purpose | Responses the UI handles |
| --- | --- | --- |
| `GET /api/auth/config` (public) | Which sign-in methods exist | `200 {"google_enabled": bool, "demo_enabled": bool, "dispute_url": str or null}`. `404` → UI treats S4-05 as not deployed and falls back to `/api/demo/accounts`. |
| `GET /api/auth/google/start?next=/path` (public) | Starts OAuth (state, nonce, PKCE) | `302` to Google. Not configured → `302 /login?error=oauth_unavailable`. |
| `GET /api/auth/google/callback` (Google redirect) | Finishes OAuth, sets `mentora_session` | Success → `303` to `next`, or `/onboarding?next=…` for a new account. Cancel / consent denied → `303 /login?error=access_denied`. Other failure → `/login?error=oauth_failed`. Suspended → `/login?error=suspended` (no session). |
| `GET /api/me` (session) | Current user | `200 {"id","name","role","status","school_level","email"}` with `status ∈ pending/active/suspended`. `401 {"code":"not_authenticated"}` when no cookie, `401 {"code":"session_expired"}` when the cookie is expired or unknown. |
| `POST /api/auth/onboarding` (session, status `pending`) | Sets role and profile basics | Body `{"role": "learner"|"mentor", "school_level": "high_school"|"university", "display_name": str(1–80), "next": "/path"?}`. `200 {"user": User, "redirect_to": "/path"}`. `409 {"code":"already_onboarded"}`, `422` for `role: "admin"` or bad fields, `401`. |
| `POST /api/logout` (session) | Ends session | `200`/`204`, cookie cleared. |

## Rules the UI relies on
Performed: Claude Code assisting Tri Le. Reviewed: pending. Edited: Tri Le.

- The server decides identity from the cookie; the UI never sends a user ID.
- `admin` is rejected by the server even if a client sends it.
- `next`/`redirect_to` must be a same-site path; the UI also checks this (`safeNext`).
- After onboarding, a mentor's teaching scope is saved with the existing `PUT /api/mentors/me/profile`.
- Demo login (`/api/demo/*`) stays behind `MENTORA_DEMO_AUTH=1` only.
