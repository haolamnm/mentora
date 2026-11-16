# Data Model: Supabase schema reset and rebuild

**Date**: 2026-11-16 | **Spec**: [spec.md](./spec.md) | **Plan**: [plan.md](./plan.md)

Conventions: primary keys on new tables are `uuid` with `gen_random_uuid()`; foreign keys to existing entities (`users`, `mentor_profiles`, `bookings`) are `text`; timestamps are `timestamptz` defaulting to `now()`; mutable rows carry `updated_at`. Every table in `public` has RLS enabled. Names follow the repository's drafted data-foundation migration.

## 1. Identity and access

### users (existing, rebuilt unchanged)

| Column | Type | Rules |
|---|---|---|
| id | text | PK; app ids like `mentor-hao`, imported ids `ext-<source>-<source_id>` |
| name | text | NOT NULL; authoritative display name (also for placeholders) |
| role | text | NOT NULL, `learner|mentor`; **legacy**, retained until a later migration |
| status | text | NOT NULL default `active`, `active|suspended|deleted` |

- Placeholder rows have no login identity and are excluded from real-user statistics by their `ext-` id prefix.
- RLS: enabled; self/admin read policy; no client insert/update path for placeholders.

### user_roles (existing)

`(user_id text → users, role text in learner|mentor|admin)`, PK `(user_id, role)`. Seeded from `users.role` by `003`. A placeholder mentor gets exactly one `mentor` row.

### auth_identities (existing)

`id uuid` PK, `user_id text → users ON DELETE CASCADE`, `provider`, `provider_subject`, `UNIQUE(provider, provider_subject)`. No `mentora_app` policy (server-only).

### sessions (existing)

`token_hash` PK, `user_id`, `expires_at`. No `mentora_app` policy (server-only).

## 2. Mentor profiles and provenance

### mentor_profiles (existing, additive)

Base (`002`): `user_id text PK → users`, `bio up to 2000`, `courses text[]`, `subjects text[]`, `school_level text`, `published boolean`.

`004` evolution: `id uuid PK`, `user_id` nullable + partial unique index, `origin in (mentora|external)`, `public_name`, `occupation in (student|teacher|graduate)`, `school`, `major`, `graduation_year 1900..2100`, `delivery_mode in (online|offline|both)`, `source_note`, `publication_state in (draft|published|hidden)`, `review_state in (pending|approved|rejected)`, `first_import_batch_id`, `last_import_batch_id`, `created_at`, `updated_at`.

- `public_name` is a read projection populated from `users.name` at import; `users.name` is authoritative. Documented as an intentional denormalization for discovery reads.
- Imported profile invariant: `origin='external'`, `user_id` = placeholder, `publication_state='draft'`, `review_state='pending'`, `published=false`.
- RLS: published+approved readable; owner readable; owner-with-mentor-role or admin writable.

### mentor_profile_sources (existing)

`profile_id uuid PK → mentor_profiles ON DELETE CASCADE`, `source text`, `source_id bigint > 0`, `source_url`, `import_batch_id`, `UNIQUE(source, source_id)`. This is the idempotency key for imported tutors. RLS: admin only.

### mentor_profile_subjects / mentor_profile_levels / mentor_profile_areas (existing)

Join tables `(profile_id, subject_id|level_id|area_id)` with reverse indexes. Read visibility follows the profile; write follows profile ownership/admin.

### mentor_profile_claims (new, `005`)

| Column | Type | Rules |
|---|---|---|
| id | uuid | PK |
| profile_id | uuid → mentor_profiles | NOT NULL |
| claimant_user_id | text → users | NOT NULL |
| state | text | `pending|approved|rejected|withdrawn` |
| note | text | length 0..2000 |
| created_at / decided_at | timestamptz | decision records time |

- At most one `pending` claim per profile (partial unique index).
- At most one approved claim per profile is enforced by the ownership unique index on `mentor_profiles.user_id`.
- RLS: claimant reads/writes own pending claim; admin reads/decides all.

### Claim state machine

```text
(none) --submit--> pending --approve--> approved  (profile.user_id moves to claimant; placeholder deleted)
                            |--reject--> rejected
                            |--withdraw (claimant)--> withdrawn
```

`claim_mentor_profile(placeholder_user_id, claimant_user_id)` (privileged only) succeeds only when:

1. the placeholder exists, has `role='mentor'`, and has no `auth_identities`;
2. the placeholder owns no `slots` and no `bookings` (as learner or mentor);
3. the placeholder has no credentials row when that table exists;
4. the claimant exists and owns no `mentor_profiles` row;
5. the profile is owned by the placeholder.

It then moves `mentor_profiles.user_id`, deletes the placeholder's `user_roles` and `users` row, and leaves `mentor_profile_sources` untouched. Any failure rolls back the whole function.

## 3. Student roster

### student_directory (existing)

`id uuid PK`, `student_number text UNIQUE`, `full_name`, `email text UNIQUE` (lowercase), `verified_user_id text UNIQUE → users`, `first/last_import_batch_id`, `imported_at`.

- Never creates `users` rows.
- Student numbers are text to preserve leading zeros.
- RLS: admin only; no client policy.

## 4. Classes and applications

### classes (existing)

`id uuid PK`, `requester_id text → users` (null for imports), `source`, `source_id`, `status in (open|assigned)`, `area_id uuid → areas`, `delivery_mode in (online|offline)` (null = unknown), `sessions_per_week`, `minutes_per_session`, `schedule_summary`, `first/last_import_batch_id`, timestamps.

- `UNIQUE(source, source_id) WHERE source IS NOT NULL`.
- `CHECK ((source IS NULL AND source_id IS NULL) OR (source IS NOT NULL AND source_id IS NOT NULL))`.
- RLS: open rows readable; requester/admin read; requester/admin write.

### class_private_details (existing)

`class_id uuid PK → classes ON DELETE CASCADE`, `source_status`, `address`, `schedule`, `student_context`, `requirements`, `source_url`, timestamps. RLS: requester or admin only.

### class_applications (new, `005`)

| Column | Type | Rules |
|---|---|---|
| id | uuid | PK |
| class_id | uuid → classes ON DELETE CASCADE | NOT NULL |
| mentor_id | text → mentor_profiles(user_id) | NOT NULL |
| state | text | `pending|accepted|rejected|withdrawn` |
| note | text | length 0..2000 |
| created_at / decided_at | timestamptz | |

- `UNIQUE(class_id, mentor_id)`.
- Partial unique index: at most one `accepted` per `class_id`.
- Accepting an application and setting `classes.status='assigned'` happen in one transaction; failure changes neither.

### bookings (existing, additive)

Add `class_id uuid NULL → classes(id) ON DELETE SET NULL`. All existing columns, the slot exclusion constraint and the one-confirmed-booking-per-slot index are unchanged.

### Class state machine

```text
open --accept one application--> assigned
assigned --(no reverse in this feature)--> assigned
```

## 5. Catalogues

### subjects / teaching_levels / areas (existing)

`subjects(name UNIQUE)`; `teaching_levels(name UNIQUE, category in grade|preschool|exam_prep|special, sort_order)`; `areas(name, parent_id → areas)` with root/child unique indexes on lower(name). Roots are cities (Ho Chi Minh City, Ha Noi, Da Nang, Can Tho); children are districts.

### subject_aliases / level_aliases / area_aliases (existing)

`(entry_id, label, normalized UNIQUE, source)`. The importer matches `normalize_label` (NFD, strip marks, casefold, collapse whitespace). Aliases are the only place a synonym can be resolved; no automatic catalogue insertion.

## 6. Import audit

### import_batches (existing)

`id uuid PK`, `source`, `file_checksum`, `state in (running|completed|partial|failed|rolled_back)`, `input_count`, `inserted_count`, `updated_count`, `rejected_count`, `issue_count`, `operator`, `started_at`, `finished_at`.

### import_issues (existing)

`id uuid PK`, `batch_id`, `row_number`, `entity`, `field`, `code`, `raw_label`, `resolved`, `created_at`. Reports expose only `row_number, entity, field, code` — never raw personal values.

## 7. Study resources (new, `006`)

| Column | Type | Rules |
|---|---|---|
| id | uuid | PK |
| title | text | NOT NULL, 1..300 |
| contributor_user_id | text → users | NOT NULL |
| subject_id | uuid → subjects | nullable |
| level_id | uuid → teaching_levels | nullable |
| location_kind | text | `r2_object|external_url` |
| r2_object | text | present only when `location_kind='r2_object'` |
| external_url | text | present only when `location_kind='external_url'` |
| checksum / size_bytes | text / bigint | for duplicate detection and inventory |
| review_state | text | `pending|approved|rejected` |
| publication_state | text | `draft|published|hidden` |
| created_at / updated_at | timestamptz | |

- Exactly one location: `CHECK` pairs `location_kind` with the matching non-null field.
- Publication requires `review_state='approved'` and at least one of `subject_id`/`level_id`.
- RLS: contributor reads/writes own unpublished rows; public reads only published+approved; admin decides.

## 8. Import mapping from supplied CSVs

### user.csv → student_directory (1,811)

| Source | Target |
|---|---|
| `MSSV` | `student_number` (text, leading zeros preserved) |
| `Họ và Tên` | `full_name` |
| `Email` | `email` (lowercased) |

No `users` rows are created.

### tutor.csv → users + user_roles + mentor_profiles + joins (420)

| Source | Target |
|---|---|
| `Mã số` | `mentor_profile_sources.source_id`; placeholder id `ext-trungtamdaykem-<id>` |
| `Tên gia sư` | `users.name` and `mentor_profiles.public_name` |
| `Hiện là` | `mentor_profiles.occupation` (`Sinh viên→student`, `Giáo viên→teacher`, `Đã tốt nghiệp→graduate`) |
| `Trường` / `Chuyên ngành` | `school` / `major` |
| `Năm tốt nghiệp` | `graduation_year`; `0`, blank or implausible → `NULL` |
| `Nhận dạy` | levels via `level_aliases`; token `Online` → `delivery_mode='online'`, never a level |
| `Các môn` | `mentor_profile_subjects` via `subject_aliases` |
| `Khu vực` | `mentor_profile_areas` via `area_aliases` (bare district names, city inferred by the catalogue) |
| `Thông tin khác` | `mentor_profiles.source_note` (private, not the public bio) |
| `URL hồ sơ` | `mentor_profile_sources.source_url` |

### course.csv → classes + class_private_details + joins (518)

| Source | Target |
|---|---|
| `Mã lớp` + URL host | `classes.source_id` + `classes.source`; placeholder-free |
| `Trạng thái` | `LỚP ĐÃ GIAO→assigned`; `Lớp đang cần Gia Sư.` and `LỚP CHƯA GIAO→open`; original kept in private `source_status` |
| `Môn` | `class_subjects`; junk labels such as “Tin tuyển dụng” are rejected and reported |
| `Lớp` | `class_levels` (multi-label split; `Online` tokens routed to delivery) |
| `Địa chỉ` | private `address`; a coarse `area_id` is derived only when a known district/city alias matches |
| `Lương/tháng (đ)`, `Lương/buổi (đ)` | **dropped before staging; never stored or reported** |
| `Số buổi` | `sessions_per_week`, `minutes_per_session`, `schedule_summary` (coarse public summary) |
| `Thời gian` / `Thông tin HS` / `Yêu cầu` | private `schedule` / `student_context` / `requirements` |
| `Hình thức` | `delivery_mode`; blank → `NULL` (unknown) |
| `URL` | private `source_url` |

### Expected totals

- roster input 1,811 → stored 1,811
- tutor input 420 → 420 profiles, 420 placeholder accounts, 420 `user_roles` mentor rows
- class input 518 → 248 `open` + 270 `assigned`
- 11 unknown graduation years (source value `0`)
- 0 stored salaries, 0 accounts created from the roster

## 9. Rebuild ordering and compatibility

Migrations apply in lexical order through `mentora.core.db.migrate()`:

1. `001_baseline` — users, sessions, slots, bookings, role, extension, base grants.
2. `002_learning` — mentor_profiles base, workspaces, versions, consents, revisions.
3. `003_data_foundation` — status, user_roles, auth_identities, catalogues, aliases, import audit, helper, starter taxonomy.
4. `004_tutor_directory_classes` — profile evolution, provenance, roster, classes, private details, taxonomy joins, RLS/grants.
5. `005_claims_applications` — claims, applications, `bookings.class_id`, claim function.
6. `006_resources` — resources.

`007_role_cleanup.sql` is intentionally absent. Any table or column read by `contracts/api-compat.md` must exist after step 6.
