# Data Model: canonical catalogue

**Date**: 2026-11-16 | **Spec**: [spec.md](./spec.md) | **Plan**: [plan.md](./plan.md)

This is the structured form of the as-built diagram. It is the expected state after migrations `001`–`006` and the input to `backend/tests/test_schema_catalog.py`. Every table has RLS enabled. Extension-owned objects in `public` (from `btree_gist`) are excluded.

## 1. Identity, session and booking

| Table | Primary key | Key columns and rules | Access | Status |
|---|---|---|---|---|
| `users` | `id text` | `name`, `role` (legacy), `status in (active,suspended,deleted)` | self, booking participant, published mentor, admin | as-built |
| `sessions` | `token_hash text` | `user_id → users`, `expires_at` | server-only (no `mentora_app` policy) | as-built |
| `user_roles` | `(user_id, role)` | `role in (learner,mentor,admin)`, `created_at` | self, admin | as-built |
| `slots` | `id text` | `mentor_id → users`, `starts_at`, `ends_at`, `held_by`, `held_until`, no overlapping slots per mentor | mentor, holder, booking participant, admin | as-built |
| `bookings` | `id text` | `slot_id → slots`, `learner_id`, `mentor_id`, `class_id uuid NULL → classes`, `status in (confirmed,cancelled)`, one confirmed booking per slot | learner/mentor participant | as-built; `class_id` added by 005 |

## 2. Mentor profiles and claims

| Table | Primary key | Key columns and rules | Access | Status |
|---|---|---|---|---|
| `mentor_profiles` | `id uuid` | `user_id text UNIQUE → users`; `bio`; legacy `courses` array; `published`; `public_name` (projection of `users.name`); `occupation in (student,teacher,graduate)`; `school`; `major`; `graduation_year 1900..2100` nullable; `email` (contact, e.g. `ten@gmail.com`); `publication_state in (draft,published,hidden)`; `review_state in (pending,approved,rejected)`; first/last import batch; timestamps. Subjects and levels live in `mentor_profile_subjects`/`mentor_profile_levels`. | published+approved or owner; owner-mentor/admin writes | as-built; `010` merged `source_note` into `bio` and dropped the arrays/delivery mode |
| `mentor_profiles_ordered` (view) | — | `id`, `name` (from `public_name`/`users.name`), `email`, then the remaining profile columns; `security_invoker` keeps RLS | follows `mentor_profiles` | created by `014` |
| `mentor_profile_sources` | `profile_id uuid` | `source_id bigint > 0 UNIQUE`, `import_batch_id` | admin only | as-built; `source`/`source_url` dropped by `011` |
| `mentor_profile_subjects` | `(profile_id, subject_id)` | both uuid FKs | follows profile | as-built |
| `mentor_profile_levels` | `(profile_id, level_id)` | both uuid FKs | follows profile | as-built |
| `mentor_profile_areas` | `(profile_id, area_id)` | both uuid FKs | follows profile | as-built (diagram calls it `mentor_areas`) |

Note: `claim_mentor_profile(placeholder, claimant)` is the only ownership transfer; it moves `mentor_profiles.user_id` and deletes the placeholder account in one transaction.

## 3. Roster and classes

| Table | Primary key | Key columns and rules | Access | Status |
|---|---|---|---|---|
| `student_directory` | `id uuid` | `student_number text UNIQUE`, `full_name`, `email text UNIQUE` lowercase, first/last batch, `imported_at` | admin only; no client policy | as-built |
| `classes` | `id uuid` | `requester_id text NULL → users`, `source_id bigint UNIQUE`, `status in (open,assigned)`, `area_id uuid → areas`, `sessions_per_week`, `schedule_summary`; private columns `address`, `schedule`, `requirements`; first/last batch, timestamps | requester/admin only (base table); public discovery reads `class_listings` | merged by `009` |
| `class_listings` (view) | — | `id`, `status`, `area_id`, `sessions_per_week`, `schedule_summary`, `subjects[]`, `levels[]` for `status='open'` | public read | created by `009` |
| `class_subjects` | `(class_id, subject_id)` | uuid FKs | follows class | as-built |
| `class_levels` | `(class_id, level_id)` | uuid FKs | follows class | as-built |

## 4. Catalogues and aliases

| Table | Primary key | Key columns and rules | Access | Status |
|---|---|---|---|---|
| `subjects` | `id uuid` | `name text UNIQUE`, timestamps | public read | as-built |
| `teaching_levels` | `id uuid` | `name UNIQUE`, `category in (grade,preschool,exam_prep,special)` | public read | as-built |
| `areas` | `id uuid` | `name`, `parent_id → areas`; roots are cities, children districts; unique lower(name) per parent | public read | as-built (diagram says `int`) |
| `subject_aliases` | `id uuid` | `subject_id → subjects`, `label`, `normalized UNIQUE` | public read | as-built |
| `level_aliases` | `id uuid` | `level_id → teaching_levels`, `normalized UNIQUE` | public read | as-built |
| `area_aliases` | `id uuid` | `area_id → areas`, `normalized UNIQUE` | public read | as-built (diagram says alias PK) |

## 5. Import audit

| Table | Primary key | Key columns and rules | Access | Status |
|---|---|---|---|---|
| `import_batches` | `id uuid` | `file_checksum`, `state in (running,completed,partial,failed,rolled_back)`, counts, `operator`, timestamps | admin only | as-built |
| `import_issues` | `id uuid` | `batch_id → import_batches`, `row_number`, `entity`, `field`, `code`, `raw_label` | admin only | as-built |

## 6. Learning workspace and revisions

| Table | Primary key | Key columns and rules | Access | Status |
|---|---|---|---|---|
| `workspaces` | `id text` | `booking_id UNIQUE → bookings`, `current_version`, `completed_at`, `created_at` | booking participants | as-built |
| `workspace_versions` | `(workspace_id, version)` | `notes ≤ 12000`, `whiteboard jsonb`, `author_id`, `created_at` | booking participants | as-built |
| `workspace_consents` | `(workspace_id, user_id)` | `allowed`, `updated_at` | booking participants | as-built |
| `revision_requests` | `id uuid` | `workspace_id`, `requested_by`, `source_version`, `status in (pending,succeeded,failed)`, one pending per workspace | booking participants | as-built |
| `revision_assets` | `request_id uuid` | `workspace_id`, `source_version`, `source_sha256`, `provider`, `model`, `prompt_version`, `content jsonb` | booking participants | as-built |

## 7. Reconciliation status summary

| Status | Objects |
|---|---|
| As-built, name corrected | `mentor_profile_areas` (was `mentor_areas`), `mentor_profile_sources` (was inline profile columns) |
| As-built, column corrected | `class_private_details.student_info` was merged by `009`, then dropped by `012` |
| As-built, key corrected | `mentor_profiles.id uuid` PK + `user_id` unique; `areas.id uuid`; `area_aliases.id uuid` + `normalized` unique |
| Added by this repo's foundation | `classes`, `student_directory`, taxonomy joins |
| Absent today | `identities`/`auth_identities`, `credentials`, `credential_decisions`, `application_events`, `class_applications`, `mentor_profile_claims`, `resources`, `class_private_details` (merged into `classes` by `009`), `courses` (table), `oauth_states`, `signup_tickets`, `users.email`, `users.onboarded_at`, `teaching_scope`, `out_of_scope`, `mentor_contact`, `mentor_credential_status` |
| Retained exception | `mentor_profiles.courses`, `mentor_profiles.subjects` arrays (legacy contract) |

## 8. Data invariants verified

| Invariant | Check |
|---|---|
| 1,811 roster rows, unique `student_number`, lowercase unique email | dry-run + row counts |
| 420 tutor rows → 420 profiles + 420 placeholder accounts + 420 mentor role rows | import report + counts |
| 518 class rows → 248 `open` + 270 `assigned` | import report |
| 11 unknown graduation years | import report |
| No salary column anywhere | information_schema query |
| No roster-created account | join count on `users` vs roster |
