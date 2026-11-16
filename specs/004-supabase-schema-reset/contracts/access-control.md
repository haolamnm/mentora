# Contract: roles, RLS and public projections

**Roles**: `postgres` (migration/privileged owner), `mentora_app` (runtime, `NOLOGIN`, entered with `SET LOCAL ROLE`), `anon`/`authenticated` (Supabase Data API — disabled for this project).

**Rule**: RLS is enabled on every table in `public`. No table is readable by `mentora_app` without a policy that names the condition. Server-only tables get no `mentora_app` policy at all.

## Access matrix (`mentora_app`)

| Table | SELECT | INSERT | UPDATE | DELETE | Policy intent |
|---|---|---|---|---|---|
| users | policy | — | — | — | self or booking/slot participant; admin sees all |
| user_roles | policy | — | — | — | self; admin all |
| auth_identities | — | — | — | — | server-only |
| sessions | — | — | — | — | server-only |
| slots | policy | policy | policy | — | mentor owns slot; participants read booked slot |
| bookings | policy | policy | policy | — | learner/mentor participant; learner inserts |
| mentor_profiles | policy | policy | policy | — | published+approved OR owner; owner-mentor/admin writes |
| mentor_profile_sources | — | — | — | — | admin only (server writes on privileged connection) |
| mentor_profile_claims | policy | policy | policy | — | claimant own pending; admin all |
| mentor_profile_subjects / _levels / _areas | policy | policy | policy | — | follow parent profile visibility |
| student_directory | — | — | — | — | admin only; no client policy |
| classes | policy | policy | policy | policy | `status='open'` OR requester OR admin; requester inserts/updates |
| class_private_details | policy | policy | policy | policy | requester or admin only |
| class_applications | policy | policy | policy | policy | own application; class requester/admin decide |
| class_subjects / class_levels | policy | policy | policy | — | follow parent class visibility |
| subjects / teaching_levels / areas | policy | — | — | — | read-only lookup data for every actor |
| subject_aliases / level_aliases / area_aliases | policy | — | — | — | read-only lookup data; admin edits via privileged service |
| import_batches / import_issues | — | — | — | — | admin only (server writes on privileged connection) |
| resources | policy | policy | policy | policy | contributor/admin own rows; public published+approved only |
| workspaces / workspace_versions / workspace_consents | policy | policy | policy | — | existing participant/consent rules, unchanged |
| revision_requests / revision_assets | policy | policy | policy | — | existing workspace-participant rules, unchanged |

“—” means no grant to `mentora_app`; the operation is performed on the privileged connection or is not a client operation.

## Public discovery projection

| Surface | Allowed | Never exposed |
|---|---|---|
| Mentor cards | `profile_id`, display name (users.name), occupation, school, major (coarse), subjects, levels, areas, delivery mode, externally-sourced/unverified label | roster fields, source URL, source note, exact address, contact details |
| Class list | coarse area, subjects, levels, sessions/week and minutes/session, approved schedule summary, open state | exact address, raw `Thời gian`, `Thông tin HS`, `Yêu cầu`, salary columns, original URL |
| Class private detail | requester, accepted mentor, admin | everyone else (404, not 403) |
| Imported profile | visible only when `publication_state='published'` AND `review_state='approved'` | draft/pending/hidden/rejected profiles |

## Verification probes

1. As `mentora_app` with a learner actor: `SELECT` on `student_directory`, `class_private_details` of an unowned class, `mentor_profile_sources`, and draft profiles returns zero rows.
2. As `mentora_app` with the owner actor: the same queries return only that actor's rows.
3. With the Supabase publishable key against `/rest/v1/<table>`: the Data API is disabled, so every table returns an error/no rows. If the Data API is ever enabled, the same RLS policies must still return zero rows for the roster and private tables.
4. `SELECT relname FROM pg_class ... WHERE relrowsecurity = false` over `public` tables returns zero rows.
