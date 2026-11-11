# Mentora database

The PostgreSQL migrations in `migrations/` are ordered and idempotent:

1. `001_initial_schema.sql` creates the tables, indexes, triggers, helper
   functions, and strict RLS policies.
2. `002_seed_data.sql` inserts deterministic demo accounts and profiles.

Run them with a PostgreSQL 16 client, in filename order:

```powershell
Get-Content database\migrations\001_initial_schema.sql, database\migrations\002_seed_data.sql |
    psql "$env:DATABASE_URL"
```

The seed accounts are profile fixtures only; no passwords or authentication
secrets are stored. In Supabase, connect these UUIDs to test identities through
the normal Auth flow before testing `auth.uid()`-equivalent request claims.
`request_user_id()` and `request_role()` read both the legacy
`request.jwt.claim.*` settings and the PostgREST `request.jwt.claims` JSON, so
the same policies work in a local `psql` session and behind Supabase.

## Policy and validation decisions

- Email is normalized by a unique `lower(email)` index. `student_id` has a
  partial unique index so accounts without one remain valid.
- The login lookup index covers normalized email, account status, and role.
  PostgreSQL still decides the plan with `EXPLAIN (ANALYZE, BUFFERS)`; a
  sub-5ms target also depends on connection pooling and network latency.
- The application should validate institutional domains such as
  `@clc.fitus.edu.vn` and `@hcmus.edu.vn` as an onboarding hint, not as a
  database rejection: the product explicitly supports personal Google
  accounts. Database constraints protect data shape and privileged fields,
  while policy decisions can evolve without blocking valid users. This is
  middleware/onboarding policy, not a database trigger.
- Unverified users cannot self-promote: `protect_privileged_fields()` rejects
  `is_verified = true` on profile INSERT as well as UPDATE unless the caller is
  an admin or `service_role`.
- `profiles` exposes only verified mentor cards publicly. Private user rows,
  profile updates, role/status writes, and audit logs are restricted by RLS.
  `service_role` and an authenticated admin bypass the normal user restrictions.
- The migration grants the minimum Data API privileges to `anon`,
  `authenticated`, and `service_role` when those Supabase roles exist. This is
  required because new Supabase projects no longer auto-expose tables; the
  conditional block keeps a plain PostgreSQL 16 container working unchanged.

## Verification

Both migration files were applied twice, in order, against PostgreSQL 16.15
with zero errors (also proving idempotency). The same session then confirmed:
anonymous reads return only verified mentor cards; anonymous reads of `users`
and `audit_logs` return zero rows; a mentee sees only their own `users` row and
their own profile plus verified mentor cards; role, account-status, and
verification escalation raise exceptions; and `service_role` sees every row.
