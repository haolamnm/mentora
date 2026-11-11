# Contract: Auth & Role API

Base path: `/api` (served same-origin through the Next.js rewrite; FastAPI on `:8000` locally).

## Conventions

- **Session cookie**: `mentora_session=<JWT>; HttpOnly; Secure; SameSite=Lax; Path=/; Max-Age=3600`
  (`Secure` omitted only when `COOKIE_SECURE=false`, i.e. localhost).
- **CSRF**: every `POST/PUT/PATCH/DELETE` must carry `Origin` (or `Referer`) equal to
  `FRONTEND_ORIGIN`; otherwise `403 {"code":"csrf_failed"}`.
- **Error body** (all 4xx produced by this module):

```json
{ "code": "account_suspended", "message": "Your account is under review.", "dispute_url": "mailto:..." }
```

`dispute_url` is present only for `account_suspended`.

| HTTP | code | Meaning |
| --- | --- | --- |
| 400 | `oauth_failed` | Google token invalid/expired/wrong audience/unverified email, or bad OAuth state |
| 401 | `not_authenticated` | No/invalid/expired session cookie |
| 403 | `account_suspended` | User is suspended (cookie is cleared in the same response) |
| 403 | `onboarding_required` | User is `pending` and called a role endpoint |
| 403 | `forbidden_role` | Role not allowed for this endpoint |
| 403 | `csrf_failed` | Origin check failed |
| 404 | `not_found` | Dev login disabled |
| 409 | `already_onboarded` | Onboarding called for a non-pending user |
| 422 | `validation_error` | Body failed Pydantic validation (e.g. role `admin`) |

### `UserOut`

```json
{
  "id": "6f1c…",
  "email": "minhtran2009@gmail.com",
  "full_name": "Minh Tran",
  "role": "mentee",              // mentee | mentor | admin
  "status": "active",            // pending | active
  "school_level": "high_school", // high_school | university | null (pending)
  "display_name": "Minh Tran",   // null while pending
  "avatar_url": null
}
```

### `LoginResult`

```json
{ "user": UserOut, "redirect_to": "/onboarding", "first_login": true }
```

---

## Endpoints

### `GET /api/auth/config` — public

`200 {"google_enabled": bool, "dev_login_enabled": bool, "dispute_url": "..."}`

### `GET /api/auth/google/start?next=/path` — public

Generates `state`, `nonce`, PKCE verifier; sets `mentora_oauth` cookie (10 min,
HttpOnly, SameSite=Lax, Path=/api/auth/google); `302` to
`https://accounts.google.com/o/oauth2/v2/auth?response_type=code&client_id=…&redirect_uri=…&scope=openid%20email%20profile&state=…&nonce=…&code_challenge=…&code_challenge_method=S256&prompt=select_account`.
If Google is not configured: `302 /login?error=oauth_unavailable`.

### `GET /api/auth/google/callback?code=…&state=…` — public (Google redirect target)

- state mismatch / missing cookie / `error` param / exchange or verification failure → `303 /login?error=oauth_failed` (cookie `mentora_oauth` cleared)
- suspended → `303 /suspended` (no session; any session cookie cleared)
- otherwise → `Set-Cookie: mentora_session=…` and `303 <redirect_to>` (see research R2)

### `POST /api/auth/google-login` — public, CSRF-checked

Request `{"credential": "<Google ID token>"}` (shape used by a GIS button or the
Cloudflare Worker in SAD §4.1); optional `"next": "/path"`.

- `200 LoginResult` + `Set-Cookie`
- `400 oauth_failed`
- `403 account_suspended` (no cookie)

### `POST /api/auth/dev-login` — only if `AUTH_DEV_LOGIN_ENABLED=true` and `ENVIRONMENT!=production`

Request `{"email": "a@b.com", "name": "Minh Tran", "next": "/mentee"?}` → same
responses as `google-login`; `404 not_found` when disabled.

### `POST /api/auth/onboarding` — session required, status must be `pending`

Request:

```json
{ "role": "mentee", "school_level": "high_school", "display_name": "Minh" }
```

`role ∈ {mentee, mentor}` (anything else → `422`), `school_level ∈ {high_school, university}`,
`display_name` optional (1–80 chars). Optional `"next"`.

- `200 LoginResult` (status now `active`, cookie re-issued) with `redirect_to` = safe `next` or `/<role>`
- `401`, `403 account_suspended`, `409 already_onboarded`, `422`

### `GET /api/auth/me` — session required (pending allowed)

`200 UserOut` | `401 not_authenticated` (cookie cleared if present but invalid) | `403 account_suspended` (cookie cleared)

### `POST /api/auth/logout` — CSRF-checked

`204`, `Set-Cookie: mentora_session=""; Max-Age=0; …`. Records `auth.logout` if the session was valid.

### Role-protected examples (`require_role`)

| Endpoint | Allowed role | 200 body |
| --- | --- | --- |
| `GET /api/mentee/dashboard` | mentee | `{"role":"mentee","greeting":…,"widgets":[…]}` |
| `GET /api/mentor/dashboard` | mentor | `{"role":"mentor",…}` |
| `GET /api/admin/overview` | admin | `{"role":"admin","users_by_status":{…},"users_by_role":{…}}` |

Errors: `401 not_authenticated`, `403 onboarding_required`, `403 forbidden_role`, `403 account_suspended`.

### `GET /api/health` — public

`200 {"status":"ok"}`
