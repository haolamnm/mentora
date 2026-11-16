# Contract: expected schema inventory

The rebuilt database (migrations `001`–`006`) must expose exactly these `public` tables. Extension-owned objects (from `btree_gist`) are excluded. Any addition or removal must update `spec.md`, `data-model.md` and `backend/tests/test_schema_catalog.py` in the same change.

## Expected tables (27)

```text
areas
bookings
class_levels
class_subjects
classes
import_batches
import_issues
level_aliases
mentor_profile_areas
mentor_profile_levels
mentor_profile_sources
mentor_profile_subjects
mentor_profiles
revision_assets
revision_requests
sessions
slots
student_directory
subject_aliases
subjects
teaching_levels
user_roles
users
workspace_consents
workspace_versions
workspaces
```

## Expected key columns and types

| Table | Column | Type | Nullable | Note |
|---|---|---|---|---|
| `mentor_profiles` | `id` | uuid | no | PK |
| `mentor_profiles` | `user_id` | text | yes | unique owner (placeholder for imports) |
| `mentor_profile_sources` | `source_id` | bigint | no | unique |
| `classes` | `id` | uuid | no | PK |
| `classes` | `source_id` | bigint | yes | unique when present |
| `classes` | `area_id` | uuid | yes | FK `areas` |
| `student_directory` | `student_number` | text | no | unique, leading zeros |
| `student_directory` | `email` | text | no | unique, lowercase |
| `bookings` | `class_id` | uuid | yes | FK `classes` |
| `areas` | `id` | uuid | no | PK (not int) |
| `area_aliases` | `normalized` | text | no | unique |
| `import_batches` | `id` | uuid | no | PK |

## Expected state domains

| Table | Column | Allowed values |
|---|---|---|
| `users` | `status` | `active`, `suspended`, `deleted` |
| `classes` | `status` | `open`, `assigned` |
| `mentor_profiles` | `publication_state` | `draft`, `published`, `hidden` |
| `mentor_profiles` | `review_state` | `pending`, `approved`, `rejected` |
| `import_batches` | `state` | `running`, `completed`, `partial`, `failed`, `rolled_back` |

## Public views

`mentor_profiles_ordered` exposes `id`, `name`, `email` first, then the remaining profile columns; `security_invoker` keeps `mentor_profiles` RLS. `class_listings` exposes only `id`, `status`, `area_id`, `sessions_per_week`, `schedule_summary`, `subjects[]`, `levels[]` for `status='open'`. It must never expose `address`, `schedule`, `student_context`, `requirements`, `source_url`.

## Invariants

- Every table above has `relrowsecurity = true`.
- `student_directory`, `classes`, `mentor_profile_sources`, `import_batches`, `import_issues` have **no** `mentora_app` policy that permits a public read. `auth_identities`, `mentor_profile_claims`, `class_applications` and `resources` are dropped by `007`.
- `sessions` has **no** `mentora_app` policy at all.
- No table has a column matching `%lương%` or `%salary%`.
- `users.role` still exists.
- `007_role_cleanup.sql` does not exist.

## Checks

```sql
-- exact table set
select tablename from pg_tables where schemaname='public' order by 1;

-- any table without RLS (must be empty)
select tablename from pg_tables where schemaname='public' and rowsecurity=false;

-- salary columns (must be empty)
select table_name,column_name from information_schema.columns
where table_schema='public' and (column_name ilike '%lương%' or column_name ilike '%salary%');
```

## Client contract preserved

Checked 2026-11-16 against `backend/mentora/features/learning/models.py` and the wired routers in `backend/mentora/main.py`:

- `/api/mentors` still returns `user_id`, `name`, `bio`, `courses`, `subjects`, `school_level`, `published`, `match`.
- `/api/bookings` and workspace/revision payloads are unchanged; `bookings.class_id` is optional and never required by a request.
- `PUT /api/mentors/me/profile` still returns only `user_id`, `bio`, `courses`, `subjects`, `school_level`, `published`.
- No route was added or removed by this feature.

This feature changes documentation and schema tests only.
