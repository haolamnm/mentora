# Feature Specification: Database schema reconciliation and as-built diagram

**Feature Branch**: `design_data`

**Created**: 2026-11-16

**Status**: Draft

**Input**: Supplied ER diagram ("Sơ đồ database Mentora (hiện tại)") plus the supplied datasets in `Data/raw/`; reconcile it with the schema the repository actually builds and document the as-built database.

## Context and scope

Three descriptions of the Mentora database currently disagree:

1. the **live Supabase database** captured in the supplied ER diagram (`identities`, `credentials`, `credential_decisions`, `courses`, `oauth_states`, `signup_tickets`, `users.email`, `onboarded_at`, `teaching_scope`, `out_of_scope`);
2. the **repository migrations** `backend/migrations/001`–`007` (no `auth_identities` after the trim, no table `courses`, `mentor_profile_sources`, `mentor_profile_areas`, `users` without `email`);
3. the **data files** in `Data/raw/` (`user.csv`, `tutor.csv`, `course.csv`).

This feature makes one canonical, reviewable reference for the as-built schema, states exactly where each supplied data field lands, and defines the corrections needed so the live database, the repository migrations and the diagram describe the same system. It preserves the existing client contract and privacy rules. It does not add user-facing features.

Relationship to earlier specs: `specs/003-supabase-data-model` designed the data foundation; `specs/004-supabase-schema-reset` resets and rebuilds the database; this spec is the authoritative map of what exists after that rebuild and the reconciliation rules for drift.

## Supplied data (verified 2026-11-16)

| File | Rows | Columns |
|---|---|---|
| `Data/raw/user.csv` | 1,811 | `STT`, `MSSV`, `Họ và Tên`, `Email` — 1,811 unique student numbers, no empty emails |
| `Data/raw/tutor.csv` | 420 | `Mã số`, `Tên gia sư`, `Hiện là`, `Trường`, `Chuyên ngành`, `Năm tốt nghiệp`, `Nhận dạy`, `Các môn`, `Khu vực`, `Thông tin khác`, `URL hồ sơ` |
| `Data/raw/course.csv` | 518 | `Mã lớp`, `Trạng thái`, `Môn`, `Lớp`, `Địa chỉ`, `Lương/tháng (đ)`, `Lương/buổi (đ)`, `Số buổi`, `Thời gian`, `Thông tin HS`, `Yêu cầu`, `Hình thức`, `URL` |

Observed: states are 270 assigned / 248 open (199 requested + 49 unassigned); 11 graduation years are `0`; 135 tutors list `Online`; both salary columns are populated and must never be stored; 199 open rows have a blank delivery form; addresses cover Ho Chi Minh City, Ha Noi, Da Nang and Can Tho.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - One as-built schema reference (Priority: P1)

A developer, reviewer or course assessor opens the spec and sees an ER diagram that matches the database the migrations actually produce, including the identity, catalogue, class, claim and resource entities. Names and key types in the diagram are correct, and objects that do not exist are marked absent rather than drawn as real.

**Why this priority**: Every later decision (RLS, imports, API projections, grading evidence) depends on knowing what the schema really is. A wrong diagram is worse than none.

**Independent Test**: Apply migrations `001`–`006` to a disposable database, compare the information schema with the diagram entity by entity, and confirm zero missing or invented tables, columns and key types.

**Acceptance Scenarios**:

1. **Given** the rebuilt database, **When** the diagram is compared with `information_schema`, **Then** every table and column shown exists with the shown cardinality, and every table in `public` appears.
2. **Given** the supplied diagram's objects that the repository does not create (`identities`, `credentials`, `credential_decisions`, `courses`, `oauth_states`, `signup_tickets`), **When** the reader reaches the reconciliation table, **Then** each is explicitly marked absent, renamed, or scheduled, with a reason.
3. **Given** the trimmed identity table, **When** the reader checks the diagram, **Then** neither `identities` nor `auth_identities` is drawn, and both are listed as absent in the reconciliation table.

---

### User Story 2 - Reconcile drift without breaking the client (Priority: P2)

The operator decides, per drifted object, whether the live database keeps it, renames it, or drops it, and records that decision. Existing API routes, session sign-in and profile publishing keep working for every retained object.

**Why this priority**: A blind rename (`mentor_areas` vs `mentor_profile_areas`) silently breaks code and tests. The reconciliation must be additive or aliased, not guessed.

**Independent Test**: Run the existing backend suites against a reclaimed schema and sign in, publish a profile and book a slot; every retained object keeps the column names the services read.

**Acceptance Scenarios**:

1. **Given** a live-only object, **When** the reconciliation table marks it "keep", **Then** a migration preserves it with its data and the code path that reads it is named.
2. **Given** a live-only object marked "drop", **When** the reset runs, **Then** no service, test or documented API reads it.
3. **Given** a name mismatch, **When** the reconciliation is applied, **Then** a compatibility view or explicit migration maps the old name to the canonical one rather than changing the contract silently.
4. **Given** the reconciliation is complete, **When** `uv run pytest -q` runs, **Then** booking, learning and data-foundation suites pass on the test database.

---

### User Story 3 - Every supplied data field has a destination (Priority: P3)

An operator can trace each column of `user.csv`, `tutor.csv` and `course.csv` to a schema field or to an explicit exclusion, including the salary columns that must never be stored.

**Why this priority**: The import is only auditable if the data-to-schema mapping is explicit. Ambiguous destinations cause silent data loss or leaks.

**Independent Test**: Walk the mapping table with the three files and confirm every source column is either mapped, derived, or listed as excluded with a reason.

**Acceptance Scenarios**:

1. **Given** the roster file, **When** the mapping is read, **Then** each column maps to a roster field, no account is created, and leading zeros are preserved.
2. **Given** the tutor file, **When** the mapping is read, **Then** provenance, occupation, school, major, graduation year, delivery mode, subjects, levels and areas all have destinations and salary is absent.
3. **Given** the course file, **When** the mapping is read, **Then** public fields and private fields are separated and both salary columns are marked excluded.
4. **Given** a source label that maps to no catalogue entry, **When** the import runs, **Then** the label is reported and never stored as a new catalogue entry.

---

### User Story 4 - Corrections land safely (Priority: P4)

Any schema correction defined by this feature is rehearsed on a non-production database, verified against the diagram and the tests, and only then applied to the live project under the same owner gate as the rebuild.

**Why this priority**: The live database may hold the only copy of some rows. Corrections must be reversible and proven before they touch production.

**Independent Test**: Apply the corrections to the rehearsal database, confirm the diagram and tests still agree, restore the pre-change backup, and confirm the original state returns.

**Acceptance Scenarios**:

1. **Given** a correction migration, **When** it is applied twice, **Then** the second run is a no-op.
2. **Given** a correction that drops an object, **When** it runs, **Then** a backup exists and the documented restore path reproduces the prior schema.
3. **Given** the live project, **When** the correction is proposed, **Then** written owner approval names the project ref and lists the objects affected.

---

### User Story 5 - Privacy is visible in the model (Priority: P5)

The diagram and accompanying notes make it obvious which entities are public, which are private, and which are server-only, so a reader cannot accidentally expose the roster or private class details.

**Why this priority**: The schema is used as a review artifact; privacy must be part of the map, not a footnote in code.

**Independent Test**: For each entity, the access note states public read, owner read, admin-only or server-only, and matches the RLS policy in the rebuilt database.

**Acceptance Scenarios**:

1. **Given** the roster, **When** a reader checks the diagram, **Then** it is marked admin-only with no client policy.
2. **Given** private class details, **When** a reader checks the diagram, **Then** they are marked requester/accepted-mentor/admin only.
3. **Given** imported mentor profiles, **When** a reader checks the diagram, **Then** visibility requires published and approved, and unclaimed imports are labelled externally sourced.

### Edge Cases

- The live database genuinely contains tables the repository does not know (for example `credentials`): the reconciliation must preserve or explicitly retire them, never let the rebuild silently delete data the owner still needs.
- The live database uses a different key type than the repository (for example integer area ids versus uuid): a compatibility mapping must be defined or the diagram corrected to the repository type; no silent type coercion.
- A view or column named in the old diagram does not exist anywhere (`mentor_contact`, `mentor_credential_status`): it is marked absent and not created by this feature.
- The same object has two names (`mentor_areas` / `mentor_profile_areas`): the reconciliation table records one canonical name and one compatibility path.
- A supplied data column has no destination (salary): it is excluded explicitly and never mapped to a nullable column "for later".
- A catalogue label resolves differently after a diagram correction: the import report is the authority, not the diagram.

## Requirements *(mandatory)*

### Functional Requirements

**Canonical model**

- **FR-001**: The specification MUST contain the as-built ER diagram for the schema produced by migrations `001`–`007`, split into the existing session/workspace area and the data-foundation area.
- **FR-002**: Every entity in the diagram MUST show its real primary key type, foreign keys, uniqueness rules and state columns.
- **FR-003**: Every table in `public` after the rebuild MUST appear in the diagram, including identity, role, catalogue, alias and import-audit tables.
- **FR-004**: Objects that do not exist in the repository MUST NOT be drawn as existing; they MUST be listed in a reconciliation table with status `absent`, `renamed` or `scheduled`.
- **FR-005**: The canonical entity names MUST be the repository's names: `mentor_profile_sources`, `mentor_profile_areas`, `mentor_profile_subjects`, `mentor_profile_levels`.
- **FR-006**: The documentation MUST record that no salary column exists in any table.

**Reconciliation**

- **FR-007**: A reconciliation table MUST list each object from the supplied diagram that differs from the repository, with its status, the reason, the code or test that depends on it, and the migration that resolves it.
- **FR-008**: The system MUST prefer additive changes or compatibility views over renames that break existing readers.
- **FR-009**: A reconciliation decision MUST name the affected API route, service or test when the object is retained.
- **FR-010**: Corrections MUST be idempotent and rehearsed on a non-production database before any live application.
- **FR-011**: The live application of corrections MUST require written owner approval naming the project and the affected objects, consistent with `specs/004-supabase-schema-reset`.
- **FR-012**: The reconciliation MUST NOT change the shape of any existing API response consumed by the frontend.

**Supplied data mapping**

- **FR-013**: The specification MUST map every column of `user.csv`, `tutor.csv` and `course.csv` to a destination field, a derived value, or an explicit exclusion.
- **FR-014**: The mapping MUST preserve the verified counts: 1,811 roster rows, 420 tutor rows, 518 class rows, 248 open and 270 assigned classes, and 11 unknown graduation years.
- **FR-015**: The mapping MUST exclude `Lương/tháng (đ)` and `Lương/buổi (đ)` from storage and from reports.
- **FR-016**: The mapping MUST keep exact addresses, raw schedules, student context and requirements in private details, never in publicly readable columns.
- **FR-017**: The mapping MUST state that roster rows never create accounts and that imported tutors start unpublished and unreviewed.

**Privacy and verification**

- **FR-018**: Every entity MUST carry an access note: public, owner, requester/participant, admin-only or server-only.
- **FR-019**: The roster and private class details MUST be documented as having no client policy.
- **FR-020**: The diagram and notes MUST be verified against the rebuilt database's catalogue and RLS flags, not hand-asserted.
- **FR-021**: The feature MUST NOT modify anything under `frontend/`.

### Key Entities

- **Account**: platform identity with a legacy single role column and role rows; imported tutors get placeholder accounts.
- **Mentor profile**: one entity for real and imported mentors, with provenance, review/publication state and an optional owner.
- **Provenance record**: source id per imported profile (`mentor_profile_sources`).
- **Roster entry**: private student data, never an account.
- **Class request**: public listing plus private details, lifecycle `open|assigned`.
- **Catalogue entry**: subject, teaching level with category, or hierarchical area; aliases resolve source labels.
- **Import batch and issue**: audit of each run and its unresolved labels.
- **Booking**: session booking, optionally linked to a class.
- **Workspace and revision**: private two-person session artefacts.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of tables and columns in the rebuilt `public` schema appear in the as-built diagram, and 0 objects are drawn that do not exist.
- **SC-002**: 100% of supplied data columns have a mapping row: mapped, derived, or excluded with a reason; 0 salary values mapped anywhere.
- **SC-003**: The reconciliation table covers 100% of objects that differ between the supplied diagram and the repository, with 0 unresolved entries.
- **SC-004**: All booking, learning and data-foundation tests pass after reconciliation, and `git diff --stat frontend/` is empty.
- **SC-005**: Every entity's access note matches the RLS state of the rebuilt database (0 mismatches).
- **SC-006**: Applying the correction migrations twice leaves the schema unchanged on the second run.
- **SC-007**: A reader can answer "where does `MSSV` / `Mã số` / `Mã lớp` / salary go?" from the spec alone, without reading code.

## Assumptions

- The repository migrations remain the source of truth for the rebuilt database; the supplied diagram is treated as evidence about the live database and is corrected where it differs.
- Existing client-facing response shapes are fixed and take priority over diagram naming.
- The supplied `Data/raw/` files are the only data inputs for this feature; there is no `materials/` directory.
- The live destructive or corrective step remains gated exactly as in `specs/004-supabase-schema-reset`: rehearsal first, written owner approval, verified backup.
- Tables named only by the old diagram (`credentials`, `credential_decisions`, `courses`, `oauth_states`, `signup_tickets`) are not introduced unless the reconciliation explicitly schedules them; they are documented as absent today.
- Array columns retained for backend compatibility (`courses`, `subjects`) are documented as an intentional non-1NF exception, not promoted to normalized tables by this feature.

## Diagram: as-built schema, session and workspace area

> Verified against migrations `001`–`006`. Key types are the real types: text for legacy identity/session keys, uuid for new foundation tables.

```mermaid
erDiagram
  users ||--o{ user_roles : "vai trò"
  users ||--o| mentor_profiles : "hồ sơ mentor"
  users ||--o{ slots : "mentor_id"
  slots ||--o| bookings : "slot_id"
  users ||--o{ bookings : "learner_id, mentor_id"
  bookings ||--o| workspaces : "booking_id"
  workspaces ||--o{ workspace_versions : "phiên bản"
  workspaces ||--o{ workspace_consents : "đồng ý"
  users ||--o{ workspace_consents : "user_id"
  workspaces ||--o{ revision_requests : "yêu cầu sửa"
  revision_requests ||--o| revision_assets : "kết quả"

  users {
    text id PK
    text name
    text role "giữ lại, backend còn đọc"
    text status "active, suspended, deleted"
  }
  user_roles {
    text user_id PK, FK
    text role PK "learner, mentor, admin"
    timestamptz created_at
  }
  sessions {
    text token_hash PK
    text user_id FK
    timestamptz expires_at
  }
  slots {
    text id PK
    text mentor_id FK
    timestamptz starts_at
    timestamptz ends_at
    text held_by FK
    timestamptz held_until
  }
  bookings {
    text id PK
    text slot_id FK
    text learner_id FK
    text mentor_id FK
    uuid class_id FK "mới, nullable"
    text topic
    text notes
    text status
    timestamptz created_at
  }
  workspaces {
    text id PK
    text booking_id FK
    int4 current_version
    timestamptz completed_at
    timestamptz created_at
  }
  workspace_versions {
    text workspace_id PK, FK
    int4 version PK
    text notes
    jsonb whiteboard
    text author_id FK
    timestamptz created_at
  }
  workspace_consents {
    text workspace_id PK, FK
    text user_id PK, FK
    bool allowed
    timestamptz updated_at
  }
  revision_requests {
    uuid id PK
    text workspace_id FK
    text requested_by FK
    int4 source_version
    text status
    text error_code
    timestamptz created_at
    timestamptz updated_at
  }
  revision_assets {
    uuid request_id PK, FK
    text workspace_id FK
    int4 source_version
    text source_sha256
    text provider
    text model
    text prompt_version
    jsonb content
    timestamptz created_at
  }
```

## Diagram: as-built schema, data foundation area

```mermaid
erDiagram
  users |o--o| student_directory : "legacy link removed"
  users |o--o{ classes : "requester_id"
  users |o--o{ resources : "contributor_user_id"
  users ||--o{ mentor_profiles : "user_id (unique)"
  mentor_profiles ||--o{ mentor_profile_sources : "provenance"
  classes |o--o{ bookings : "class_id"
  classes }o--o| areas : "area_id"
  areas ||--o{ area_aliases : "nhãn gốc"
  areas ||--o{ mentor_profile_areas : ""
  mentor_profiles ||--o{ mentor_profile_areas : ""
  mentor_profiles ||--o{ mentor_profile_subjects : ""
  subjects ||--o{ mentor_profile_subjects : ""
  mentor_profiles ||--o{ mentor_profile_levels : ""
  teaching_levels ||--o{ mentor_profile_levels : ""
  classes ||--o{ class_subjects : ""
  subjects ||--o{ class_subjects : ""
  classes ||--o{ class_levels : ""
  teaching_levels ||--o{ class_levels : ""
  subjects ||--o{ subject_aliases : ""
  teaching_levels ||--o{ level_aliases : ""
  import_batches ||--o{ student_directory : "first/last batch"
  import_batches ||--o{ mentor_profiles : "first/last batch"
  import_batches ||--o{ classes : "first/last batch"
  import_batches ||--o{ import_issues : ""

  mentor_profiles {
    uuid id PK
    text user_id UK, FK "owner; placeholder for imports"
    text bio
    _text courses "legacy array"
    bool published
    text public_name "read projection"
    text occupation "student, teacher, graduate"
    text school
    text major
    smallint graduation_year "1900..2100 or null"
    text email "contact"
    text publication_state "draft, published, hidden"
    text review_state "pending, approved, rejected"
    uuid first_import_batch_id FK
    uuid last_import_batch_id FK
    timestamptz created_at
    timestamptz updated_at
  }
  mentor_profile_sources {
    uuid profile_id PK, FK
    bigint source_id UK
    uuid import_batch_id FK
    timestamptz created_at
  }
  student_directory {
    uuid id PK
    text student_number UK
    text full_name
    text email UK
    uuid first_import_batch_id FK
    uuid last_import_batch_id FK
    timestamptz imported_at
  }
  classes {
    uuid id PK
    text requester_id FK "null for imports"
    bigint source_id UK
    text status "open, assigned"
    uuid area_id FK
    smallint sessions_per_week
    text schedule_summary
    text address "private"
    text schedule "private"
    text requirements "private"
    uuid first_import_batch_id FK
    uuid last_import_batch_id FK
    timestamptz created_at
    timestamptz updated_at
  }
  class_subjects {
    uuid class_id PK, FK
    uuid subject_id PK, FK
  }
  class_levels {
    uuid class_id PK, FK
    uuid level_id PK, FK
  }
  mentor_profile_subjects {
    uuid profile_id PK, FK
    uuid subject_id PK, FK
  }
  mentor_profile_levels {
    uuid profile_id PK, FK
    uuid level_id PK, FK
  }
  mentor_profile_areas {
    uuid profile_id PK, FK
    uuid area_id PK, FK
  }
  subjects {
    uuid id PK
    text name UK
    timestamptz created_at
    timestamptz updated_at
  }
  teaching_levels {
    uuid id PK
    text name UK
    text category "grade, preschool, exam_prep, special"
    timestamptz created_at
    timestamptz updated_at
  }
  areas {
    uuid id PK
    text name
    uuid parent_id FK "city root, district child"
    timestamptz created_at
    timestamptz updated_at
  }
  subject_aliases {
    uuid id PK
    uuid subject_id FK
    text label
    text normalized UK
  }
  level_aliases {
    uuid id PK
    uuid level_id FK
    text label
    text normalized UK
  }
  area_aliases {
    uuid id PK
    uuid area_id FK
    text label
    text normalized UK
  }
  import_batches {
    uuid id PK
    text file_checksum
    text state "running, completed, partial, failed, rolled_back"
    int4 input_count
    int4 inserted_count
    int4 updated_count
    int4 rejected_count
    int4 issue_count
    text operator
    timestamptz started_at
    timestamptz finished_at
  }
  import_issues {
    uuid id PK
    uuid batch_id FK
    int4 row_number
    text entity
    text field
    text code
    text raw_label
    timestamptz created_at
  }
```

## Reconciliation table (supplied diagram vs repository)

Every row carries all fields required by `contracts/reconciliation-record.md`.

| Diagram object | Repository reality | Canonical name | Status | Reason | Consumer | Resolution | Live action |
|---|---|---|---|---|---|---|---|
| `identities` | Neither `identities` nor `auth_identities` exists after `007_trim_unused_tables.sql` | none | Absent | No service reads a provider identity table in this repo; auth uses `sessions` | none | Trimmed by `007`; diagram corrected | applied |
| `credentials`, `credential_decisions` | Do not exist; no service reads them | none | Absent | No consumer; claim function guards a future table | none | Documented absent; `claim_mentor_profile` checks `to_regclass('public.credentials')` | none |
| `courses` (table) | `mentor_profiles.courses text[]`; `courses.csv` is class data | `mentor_profiles.courses` | Retained exception | API returns `courses`; normalization would change the contract | `backend/mentora/features/learning/repository.py`, `/api/mentors` | Documented; taxonomy joins are the normalized truth | none |
| `oauth_states`, `signup_tickets` | Do not exist | none | Absent | No migration, no consumer | none | Documented absent | none |
| `mentor_areas` | `mentor_profile_areas(profile_id uuid, area_id uuid)` | `mentor_profile_areas` | Renamed | Matches profile table naming and uuid keys | `backend/mentora/features/directory/repository.py` | Diagram corrected | none |
| `mentor_profiles.source`, `source_id`, `import_batch_id` | `mentor_profile_sources(profile_id, source_id, import_batch_id)` | `mentor_profile_sources` | Moved | Provenance is its own table; `source` and `source_url` were dropped by `011`, so `source_id` is unique | `backend/mentora/features/directory/repository.py` | `011` | applied |
| `mentor_profiles.user_id` as PK | `mentor_profiles.id uuid` PK; `user_id text` unique owner | `mentor_profiles.id` | Key corrected | Imports need a profile row before an owner; placeholder accounts own it | `backend/tests/test_data_import.py`, `005_claims_applications.sql` | Diagram corrected | none |
| `teaching_scope`, `out_of_scope` | Do not exist; `subjects`/`courses` arrays and taxonomy joins exist | none | Absent | No consumer, no migration | none | Documented absent | none |
| `classes.source_url` | Dropped by `011` | none | Absent | The original URL is no longer stored | none | `011` | applied |
| `mentor_profiles.origin` | Dropped by `011` | none | Absent | Imported rows are recognised by their `ext-` placeholder owner | none | `011` | applied |
| `classes.user_modified_at` | Does not exist; `updated_at` exists | `classes.updated_at` | Renamed | Standard timestamp naming | none yet | Diagram corrected | none |
| `classes.review_state` | Does not exist; `classes.status in (open,assigned)` only | none | Absent | Publication review lives on mentor profiles; class visibility uses `status` | none | Documented absent | none |
| `class_private_details.student_info` | Merged into `classes` by `009`, then dropped by `012` | none | Absent | Raw student context is no longer stored | none | `012` | applied |
| `application_events` | Neither `application_events` nor `class_applications` exists after `007` | none | Absent | No application flow is wired into the API | none | Trimmed by `007`; diagram corrected | applied |
| `resources.location`, `uploaded_by`, `note` | `r2_object`/`external_url`, `contributor_user_id`, no `note` | `resources.r2_object` / `external_url` / `contributor_user_id` | Renamed | Exactly-one-location check; contributor matches account terminology | `backend/migrations/006_resources.sql` | Diagram corrected | none |
| `areas.id int`, `area_aliases.alias PK` | `areas.id uuid`; `area_aliases.id uuid` + `UNIQUE(normalized)` | `areas.id`, `area_aliases.id` | Key corrected | All foundation keys are uuid; aliases keep the source label and a normalized key | catalogue queries, importer | Diagram corrected | none |
| `user_roles` columns | `(user_id, role, created_at)` | `user_roles` | As-built | Confirmed against `003_data_foundation.sql` | `backend/mentora/features/auth/api.py` (`/api/me`) | none | none |
| `users.email`, `users.onboarded_at` | Do not exist; roster email is in `student_directory`; `created_at` absent | none | Absent | Accounts are created by sign-in; roster emails are private administrative data | none | Documented absent | none |
| `mentor_contact`, `mentor_credential_status` views | Do not exist | none | Absent | No column definitions in the diagram and no consumer | none | Documented absent | none |
| `student_directory`, `classes`, taxonomy joins | Created by `004` | same | As-built | Required by the imported data | importer, directory repository, tests | `009` merges the private detail columns into `classes` | applied |
| `class_private_details` (table) | Merged into `classes` by `009`; public projection is the `class_listings` view | `classes` | Merged | Row-level RLS cannot hide columns, so the base table stays private and the view exposes safe columns | directory service (when wired) | `009` | applied |
| `mentor_profile_claims`, `class_applications`, `resources` | Created by `005`/`006`, then dropped by `007` | none | Absent | No route or service consumes them in this project | none | Trimmed by `007`; diagram corrected | applied |

## Data-to-schema mapping

### `user.csv` → `student_directory`

| Source column | Destination | Rule |
|---|---|---|
| `STT` | — | Excluded (row ordinal only) |
| `MSSV` | `student_number` | Text, leading zeros preserved, unique |
| `Họ và Tên` | `full_name` | Required |
| `Email` | `email` | Lowercase, unique |

Never creates `users` rows.

### `tutor.csv` → `users` + `user_roles` + `mentor_profiles` + joins

| Source column | Destination | Rule |
|---|---|---|
| `Mã số` | `mentor_profile_sources.source_id` | bigint; placeholder id `ext-trungtamdaykem-<id>` |
| `Tên gia sư` | `users.name`, `mentor_profiles.public_name` | Projection; `users.name` authoritative |
| `Hiện là` | `mentor_profiles.occupation` | `student|teacher|graduate` |
| `Trường` | `mentor_profiles.school` | Text |
| `Chuyên ngành` | `mentor_profiles.major` | Text |
| `Năm tốt nghiệp` | `mentor_profiles.graduation_year` | `0`/blank/implausible → NULL |
| `Nhận dạy` | `mentor_profile_levels` | Split levels; the `Online` token is ignored after `010` |
| `Các môn` | `mentor_profile_subjects` | Alias-resolved |
| `Khu vực` | `mentor_profile_areas` | Alias-resolved district |
| `Thông tin khác` | `mentor_profiles.bio` | Private; merged from `source_note` by `010` |
| `URL hồ sơ` | — | **Excluded**: `source_url` dropped by `011` |
| (derived) | `mentor_profiles.email` | `ten@gmail.com` from the display name |

### `course.csv` → `classes` + joins

| Source column | Destination | Rule |
|---|---|---|
| `Mã lớp` | `classes.source_id` | Unique |
| `Trạng thái` | `classes.status` | `assigned` for `LỚP ĐÃ GIAO`; `open` for the other two; the raw label is not stored |
| `Môn` | `class_subjects` | Junk labels rejected and reported |
| `Lớp` | `class_levels` | Split; `Online` routed to delivery |
| `Địa chỉ` | `classes.address` | Private; coarse `area_id` derived |
| `Lương/tháng (đ)` | — | **Excluded, never stored** |
| `Lương/buổi (đ)` | — | **Excluded, never stored** |
| `Số buổi` | `sessions_per_week`, `schedule_summary` | Parsed; minutes are only in the summary string |
| `Thời gian` | `classes.schedule` | Private |
| `Thông tin HS` | — | **Excluded**: `student_context` dropped by `012` |
| `Yêu cầu` | `classes.requirements` | Private |
| `Hình thức` | — | **Excluded**: `delivery_mode` dropped by `013` |
| `URL` | — | **Excluded**: `source_url` dropped by `011` |

## Access notes shown on the model

| Entity | Public | Owner/participant | Admin | Server-only |
|---|---|---|---|---|
| `mentor_profiles` | published + approved | owner | yes | — |
| `student_directory` | no | no | yes | writes |
| `classes` | no (base is private) | requester | yes | — |
| `class_listings` (view) | open rows, coarse fields only | — | — | — |
| `mentor_profile_sources`, `import_batches`, `import_issues` | no | no | yes | writes |
| `users` | published mentors only | self/participants | yes | — |
| `sessions` | no | no | no | yes |
| catalogue tables | yes (read-only) | — | — | writes |

### Resolved decisions

- **Role of the supplied diagram**: treated as evidence about the live database. The repository migrations are the canonical target; every difference is recorded in the reconciliation table and resolved additively or by documentation, never by a silent rename.
- **Diagram-only objects**: not created by this feature. `credentials`, `credential_decisions`, `application_events`, a `courses` table, `oauth_states`, `signup_tickets`, `users.email`, `users.onboarded_at`, `teaching_scope`, `out_of_scope` and the two views are documented as absent today. They are created only if a named consumer appears in a future spec; the claim function already guards a future `credentials` table.
- **Live DDL scope**: repository migrations and a rehearsal only. Any live correction stays behind the same owner gate as `specs/004-supabase-schema-reset` (written approval, verified backup, rehearsal restore).
