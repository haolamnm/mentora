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
  while policy decisions can evolve without blocking valid users.
- `profiles` exposes only verified mentor cards publicly. Private user rows,
  profile updates, role/status writes, and audit logs are restricted by RLS.
  `service_role` and an authenticated admin bypass the normal user restrictions.
