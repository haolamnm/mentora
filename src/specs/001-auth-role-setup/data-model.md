# Data Model: Google SSO Authentication & Role Onboarding

Source of truth: `database/migrations/001_initial_schema.sql` (team migration,
copied unchanged from `origin/docs/pa3-database-clean`). The ORM in
`src/backend/app/models.py` mirrors these tables; it does **not** create them in
PostgreSQL. In SQLite (local dev/tests) `create_all()` builds an equivalent schema.

## roles (lookup)

| Column | Type | Notes |
| --- | --- | --- |
| id | smallint identity PK | |
| code | text unique | `mentee`, `mentor`, `admin` |
| description | text | |

## account_status (lookup)

| Column | Type | Notes |
| --- | --- | --- |
| id | smallint identity PK | |
| code | text unique | `active`, `pending`, `suspended` |
| description | text | |

## users

| Column | Type | Notes / rules used by this feature |
| --- | --- | --- |
| id | uuid PK | JWT `sub` |
| email | text, unique on `lower(email)` | looked up case-insensitively; stored as received from Google (lower-cased) |
| student_id | text null | not set by this feature |
| full_name | text not blank | Google `name` (fallback: email local part) |
| role_id | smallint FK roles | **NOT NULL** → new users get placeholder `mentee` until onboarding |
| account_status_id | smallint FK account_status | new users `pending`; onboarding → `active`; admin sets `suspended` |
| last_login_at | timestamptz | updated on each successful sign-in |
| created_at / updated_at | timestamptz | `updated_at` maintained by trigger (PG) / ORM `onupdate` (SQLite) |

### State transitions (account_status)

```text
            first sign-in                onboarding (mentee|mentor + school_level)
(none) ───────────────────▶ pending ───────────────────────────────────────────▶ active
                               │                                                   │
                               └──────────── admin action ───────▶ suspended ◀─────┘
                                                                     │
                                              admin action (UC-11) ──┘──▶ active
```

- `pending` users may only call `/api/auth/me`, `/api/auth/onboarding`, `/api/auth/logout`.
- `suspended` users get no session; any request with an old cookie → `403 account_suspended` and cookie cleared.
- Role changes after onboarding are admin-only (enforced by `protect_privileged_fields()` trigger in PG and by `409 already_onboarded` in the API).

## profiles (1:1 users, created at onboarding)

| Column | Type | Value written by onboarding |
| --- | --- | --- |
| user_id | uuid PK/FK users | user id |
| display_name | text not blank | `display_name` from request or `users.full_name` |
| school_level | text check in (`high_school`,`university`) | from request |
| is_mentor | bool | `role == "mentor"` |
| is_verified | bool | always `false` (admin-only, UC-10) |
| school_name, bio, subjects, hourly_rate, avatar_url | | left default/null (UC-06 scope); `avatar_url` = Google `picture` if available |

## audit_logs (append-only)

| action | entity_type | actor_id | entity_id | payload |
| --- | --- | --- | --- | --- |
| `auth.user_created` | `user` | new user | new user | `new_values: {email, role, status}`, `metadata: {method}` |
| `auth.login` | `user` | user | user | `metadata: {method: google\|dev, first_login}` |
| `auth.login_denied_suspended` | `user` | user | user | `metadata: {method}` |
| `auth.onboarding_completed` | `user` | user | user | `old_values: {role, status}`, `new_values: {role, status, school_level}` |
| `auth.logout` | `user` | user | user | `{}` |

## Session token (not persisted)

JWT HS256: `{ sub: uuid, role: mentee|mentor|admin, status: pending|active, iat, exp, iss: "mentora-api" }`.
Cookie `mentora_session`; OAuth round-trip cookie `mentora_oauth` (signed JWT with
`state`, `nonce`, `code_verifier`, `next`; 10 min; Path `/api/auth/google`).

## Type mapping (PostgreSQL ↔ SQLite)

| PG | SQLAlchemy | SQLite variant |
| --- | --- | --- |
| uuid | `Uuid` | CHAR(32) |
| smallint/bigint identity | `SmallInteger`/`BigInteger` | `INTEGER` (autoincrement) |
| jsonb | `JSONB` | `JSON` |
| text[] | `ARRAY(Text)` | `JSON` |
| timestamptz | `DateTime(timezone=True)` | same |
