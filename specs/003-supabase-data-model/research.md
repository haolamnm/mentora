# Phase 0 Research: Supabase-ready mentorship data foundation

**Feature**: [spec.md](spec.md)  
**Date**: 2026-11-15

## Data and repository facts

- The source CSVs contain 1,811 student-directory rows, 420 tutor-listing rows, and 518 class-request rows. The student numbers are eight-character identifiers; the roster emails are unique and already lowercase.
- Tutor listings have 11 graduation-year values of `0`; these are unknown years. Class rows have two source domains, three raw statuses, and 199 blank delivery modes. The selected status mapping yields 248 open and 270 assigned records.
- The materials tree contains 18 subject/level directories, 240 PDFs, and one HTML file. Some directory labels and filenames disagree on grade, so directory names are provenance, not authoritative taxonomy.
- Existing application identity is `users(id text, name text, role text)`. Existing sessions, slots, bookings, mentor profiles, workspaces, and revision requests reference text IDs. `current_user()` resolves the cookie to `users`; `act_as()` sets `mentora.user_id` under `mentora_app`.
- Existing `mentor_profiles` is keyed by a required `user_id` and stores `bio`, `courses text[]`, `subjects text[]`, `school_level`, and `published`. Discovery joins to `users` and reads `users.role`; profile writes upsert by `user_id`. It cannot represent unclaimed imported profiles without an additive key/ownership redesign.
- The repo requires idempotent `backend/migrations/NNN_*.sql`, uses local PostgreSQL 17, and runs pytest against a disposable database. Supabase is the target platform, not a verified deployment in the architecture document.

## Decisions

### Decision: Keep FastAPI as the only application data path

**Decision**: Browser requests continue through Next.js and FastAPI. FastAPI remains responsible for authentication context, service authorization, transactions, and database access. Do not add browser reads/writes through the Supabase Data API for this feature.

**Rationale**: `AGENTS.md` and the backend architecture require a Client–Server boundary and a single service-layer owner for authorization and transactions. Supabase documentation supports direct Postgres connections for trusted servers and explains that publishable-key/Data API access is safe only with correct RLS and least-privilege grants. A second browser-to-database path would split business authorization and transaction ownership.

**Alternatives considered**: Direct Supabase Data API from the browser was rejected because it bypasses the existing FastAPI use-case boundary. Supabase Edge Functions were rejected because they add another server-side execution path without a requirement for this feature.

**References**: [Supabase securing your data](https://supabase.com/docs/guides/database/secure-data); [direct Postgres RLS example](https://supabase.com/docs/guides/ai/rag-with-permissions).

### Decision: Preserve existing text user IDs; do not create parallel `app_users`

**Decision**: Supabase Auth is the production authentication authority per the constitution; FastAPI validates the production identity and maps its verified subject through `auth_identities` to the one Mentora application principal, `users.id text`. Treat the existing `users` table as the app-user entity. Add `user_roles` and the identity mapping; roster links reference the same internal text user ID. The synthetic cookie remains local/demo-only. Do not store provider tokens or passwords, and do not copy provider email into another account table.

**Rationale**: Existing foreign keys across sessions, slots, bookings, mentor profiles, workspace versions/consents, and revision requests use text IDs. Changing those keys would require coordinated changes to RLS settings, demo IDs, auth, service code, and tests. A second UUID `app_users` table would create two competing principals. Supabase Auth's UUID subject can be mapped to a separate app ID; production use is gated until FastAPI verifies the provider token and resolves the mapping. Local/demo sessions do not become a production identity source.

**Alternatives considered**: Converting every existing user key to UUID was rejected for this additive data-foundation feature. Making `auth.users.id` the app principal directly was rejected because it would couple current business IDs and RLS context to an auth migration. Keeping the synthetic cookie as a production auth source was rejected because the constitution selects Supabase Auth. Keeping `users.role` as the permanent role source was rejected because the spec requires multi-role accounts; it remains only as a migration compatibility field until consumers move.

**References**: [Supabase managing user data](https://supabase.com/docs/guides/auth/managing-user-data); [Supabase JWTs](https://supabase.com/docs/guides/auth/jwts).

### Decision: Keep the current direct-Postgres RLS identity context

**Decision**: Continue setting `mentora.user_id` transaction-locally from FastAPI's resolved `users.id`, and execute restricted repository work as `mentora_app`. RLS role checks use `user_roles`. Do not depend on `auth.uid()` for psycopg connections because the HTTP JWT is not automatically attached to a direct database connection.

**Rationale**: This matches `core/db.py` and existing policy behavior. Supabase documents custom session variables for direct Postgres access; its `auth.uid()` behavior is automatically populated for the Data API path. All new roster and private-data policies must be tested through the restricted role and actor context.

**Alternatives considered**: Migrating all queries to Supabase Data API/JWT claims was rejected to preserve the architecture. Query-only owner filters without RLS were rejected because they remove the database defense-in-depth required by the constitution.

**References**: [Supabase direct Postgres RLS example](https://supabase.com/docs/guides/ai/rag-with-permissions); [Supabase RLS guide](https://supabase.com/docs/guides/database/postgres/row-level-security); [Supabase secure data](https://supabase.com/docs/guides/database/secure-data).

### Decision: Keep `backend/migrations/` as the sole migration source

**Decision**: Add the next numbered SQL migrations to `backend/migrations/`. Keep the existing Python migration runner authoritative for local and test schemas. Hosted deployment must run that same migration source in a controlled one-shot migration job with privileged credentials; the application runtime remains non-owning. Do not duplicate the files under `supabase/migrations/` or run Supabase CLI migrations against the same database.

**Rationale**: This follows `AGENTS.md`, `backend/README.md`, and the existing migration/test runner. Supabase supports Postgres-compatible external migration tools; using both the Python runner and Supabase CLI without shared history would create two independent migration ledgers and possible double application.

**Alternatives considered**: Supabase CLI as migration owner was rejected for this feature because changing runner paths, startup behavior, deployment workflow, and existing schema history is outside scope. A later, deliberate migration-system change may select the CLI, but must first reconcile history and stop the Python runner from applying hosted migrations.

**References**: [Supabase database migrations](https://supabase.com/docs/guides/deployment/database-migrations); [Supabase shared responsibility](https://supabase.com/docs/guides/deployment/shared-responsibility-model); [Supabase custom migrations with branching](https://supabase.com/docs/guides/deployment/branching/working-with-branches).

### Decision: Use private Cloudflare R2 for hosted files

**Decision**: Keep file metadata, review state, and classifications in Postgres. Use a private R2 bucket for approved hosted files, and allow an external URL only when the original publisher permits link-out. FastAPI authorizes downloads and issues short-lived R2 signed URLs. The 241 local materials remain quarantined until source and redistribution rights are reviewed. Do not store file bytes or signed URLs in Postgres.

**Rationale**: The project constitution explicitly selects Cloudflare R2 as the zero-egress asset store. Supabase Storage is a viable alternative with private-bucket RLS and signed URLs, but its free storage quota is much smaller and the actual aggregate file size has not been measured. R2 is also portable through its S3-compatible API; authorization must remain in FastAPI because R2 credentials do not enforce Mentora user policy.

**Alternatives considered**: Supabase Storage was rejected for the first release to follow the constitution and avoid choosing a second object-store policy. Public buckets were rejected because imported educational files and their source permissions are not yet reviewed. External URLs alone were rejected because they can expire or be publicly accessible outside Mentora.

**References**: [Cloudflare R2 pricing](https://developers.cloudflare.com/r2/pricing/); [R2 public access](https://developers.cloudflare.com/r2/buckets/public-buckets/); [R2 presigned URLs](https://developers.cloudflare.com/r2/api/s3/presigned-urls/); [R2 S3 compatibility](https://developers.cloudflare.com/r2/api/s3/api/); [Supabase private buckets](https://supabase.com/docs/guides/storage/buckets/fundamentals).

### Decision: Preserve privacy and import provenance without salary snapshots

**Decision**: Store normalized source attributes and source identifiers, batch metadata, checksums, and sanitized issue records. Do not persist entire CSV rows or salary values. Put exact addresses, raw source URLs, student context, and detailed requirements in a separate RLS-protected class-detail table. Keep schools as source text for v1; report unresolved taxonomy aliases rather than guessing.

**Rationale**: A full-row staging payload would unnecessarily duplicate personal data and would also retain salary fields the user explicitly excluded. Separating private class details prevents a public class projection from returning exact address/student text. Keeping school text avoids a premature institution catalogue for 324 free-text values.

**Alternatives considered**: Persisting raw full-row JSON for replay was rejected because it would store salary and duplicate sensitive data. Putting exact address and student details in the public class row was rejected because row-level policies govern rows, not individual returned columns.

### Decision: Evolve `mentor_profiles` rather than add a duplicate tutor table

**Decision**: Add an independent profile ID and optional unique owner to the existing `mentor_profiles` table. Imported rows start unclaimed and unpublished. A source/provenance child table holds source ID, URL, and import batch; a claim-request table records verification decisions. Existing array fields migrate into normalized taxonomy links and are removed only after all consumers switch.

**Rationale**: The current discovery and profile-save paths already use `mentor_profiles`; the existing primary key requires an owner and cannot represent imported listings. A second `tutor_profiles` table would split discovery and claim state. A stable profile ID allows imported rows to exist without an account while preserving existing owners.

**Alternatives considered**: A separate imported-tutor table was rejected because it would duplicate the profile lifecycle and require cross-table claim conversion. Reusing `user_id` as the sole profile key was rejected because unclaimed rows have no user ID.

### Decision: Normalize multi-role users and use source-scoped IDs

**Decision**: Backfill one `user_roles` row from every current scalar role, then make role membership the permission source. Keep provider/source IDs namespaced by source. Use a stable import batch and a source key for idempotency. Treat profile display name and account name as distinct concepts.

**Rationale**: Current authorization, mentor discovery, demo seeding, and RLS read the scalar `users.role`. A staged backfill plus consumer update preserves existing tests and supports multiple roles. Two class-listing domains mean an external ID alone is insufficient. A public tutor name may differ from a login/account name.

**Alternatives considered**: Keeping one scalar role was rejected because an account may be both learner and mentor. Matching external records by name/email was rejected because those values are not stable identifiers and must not auto-link accounts.

## Resolved feature assumptions and release gates

- Map both unassigned status labels to `open` and the assigned label to `assigned`; a data owner must approve this mapping before a publishable import.
- Keep school names as text. Add an institutions catalogue only if verified product queries need institution-level filtering.
- Store study assets in private R2 or link to an approved source; measure total bytes and verify the zero-cost budget before transfer.
- Do not expose third-party data until source-use and personal-data review is recorded.
- No unresolved technical unknowns remain for Phase 1. The status/rights reviews are release gates, not schema blockers.
