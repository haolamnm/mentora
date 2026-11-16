# Data Model: Supabase-ready mentorship data foundation

**Feature**: [spec.md](spec.md)  
**Plan decisions**: [research.md](research.md)

## Model boundary

This is an additive model on the current Mentora database. It does not create a second account table: existing `users.id text` remains the application principal. Supabase Auth is an external authentication provider whose verified subject can map to that principal. FastAPI remains the only application data path and establishes the RLS actor context on each transaction.

The current `mentor_profiles` table becomes the shared internal/imported tutor-profile entity. Existing rows retain their owner; imported listings begin with no owner and cannot be published until source review. Public discovery and private source/student data are separated so a public row read cannot reveal exact addresses or roster data.

## Entity relationship overview

```mermaid
erDiagram
    USERS ||--o{ USER_ROLES : has
    USERS ||--o{ AUTH_IDENTITIES : maps
    USERS ||--o| STUDENT_DIRECTORY : verified_link

    IMPORT_BATCHES ||--o{ STUDENT_DIRECTORY : imports
    IMPORT_BATCHES ||--o{ MENTOR_PROFILE_SOURCES : imports
    IMPORT_BATCHES ||--o{ CLASSES : imports
    IMPORT_BATCHES ||--o{ RESOURCES : indexes
    IMPORT_BATCHES ||--o{ IMPORT_ISSUES : reports

    MENTOR_PROFILES ||--o| MENTOR_PROFILE_SOURCES : provenance
    MENTOR_PROFILES ||--o{ MENTOR_PROFILE_CLAIMS : claimed_by
    USERS ||--o{ MENTOR_PROFILE_CLAIMS : requests
    MENTOR_PROFILES ||--o{ MENTOR_PROFILE_SUBJECTS : offers
    SUBJECTS ||--o{ MENTOR_PROFILE_SUBJECTS : classifies
    MENTOR_PROFILES ||--o{ MENTOR_PROFILE_LEVELS : teaches
    TEACHING_LEVELS ||--o{ MENTOR_PROFILE_LEVELS : classifies
    MENTOR_PROFILES ||--o{ MENTOR_PROFILE_AREAS : serves
    AREAS ||--o{ MENTOR_PROFILE_AREAS : classifies

    AREAS ||--o{ AREAS : parent
    SUBJECTS ||--o{ SUBJECT_ALIASES : alias
    TEACHING_LEVELS ||--o{ LEVEL_ALIASES : alias
    AREAS ||--o{ AREA_ALIASES : alias

    CLASSES ||--o| CLASS_PRIVATE_DETAILS : protects
    CLASSES ||--o{ CLASS_SUBJECTS : needs
    SUBJECTS ||--o{ CLASS_SUBJECTS : classifies
    CLASSES ||--o{ CLASS_LEVELS : targets
    TEACHING_LEVELS ||--o{ CLASS_LEVELS : classifies
    CLASSES ||--o{ CLASS_APPLICATIONS : receives
    MENTOR_PROFILES ||--o{ CLASS_APPLICATIONS : applies
    CLASS_APPLICATIONS ||--o{ APPLICATION_EVENTS : history

    USERS ||--o{ RESOURCES : contributes
    SUBJECTS ||--o{ RESOURCES : classifies
    TEACHING_LEVELS ||--o{ RESOURCES : classifies
```

## Entities

### Existing account and identity entities

| Entity | Fields and constraints | Notes |
|---|---|---|
| `users` (existing) | `id text` PK; `name text`; transitional `role text` | Keep IDs stable. Do not create `app_users`. Do not add a duplicate email field: the current account table has no email, roster email stays in `student_directory`, and provider email is managed by the provider. |
| `user_roles` | `user_id text` FK to `users`; `role` in `learner`, `mentor`, `admin`; composite PK `(user_id, role)`; `created_at` | Backfill current roles before switching checks. This becomes the authority for authorization. Remove `users.role` only after all SQL, RLS, seed, and service consumers move. |
| `auth_identities` | `id uuid` PK; `user_id text` FK; `provider text`; `provider_subject text`; `created_at`; unique `(provider, provider_subject)` | Stores only identity mapping, never tokens or credentials. Supabase Auth UUID subjects can be stored as text to map to existing internal IDs. No email-based automatic account linking. |
| `student_directory` | `id uuid` PK; `student_number text` unique; `full_name text`; normalized lowercase `email text` unique; `verified_user_id text` unique nullable FK to `users`; `import_batch_id uuid` FK; `imported_at timestamptz` | Admin-only. Account linkage is populated only after explicit verification. Roster import does not create accounts. |

### Import audit and catalogues

| Entity | Fields and constraints | Notes |
|---|---|---|
| `import_batches` | UUID PK; source/file name; SHA-256; state (`running`, `completed`, `partial`, `failed`, `rolled_back`); input/insert/update/reject counts; operator; start/finish timestamps | One record per source file and checksum. Replaying the same completed checksum is a no-op. Never store a full CSV row or salary value here. |
| `import_issues` | UUID PK; batch FK; row number; entity type; field; issue code; raw taxonomy label where safe; resolution state; timestamp | Admin-only, stores only the minimum value needed to resolve an unmapped label. Do not copy names, student notes, addresses, or salary into issue messages. |
| `subjects` | UUID PK; unique display name; created/updated timestamps | Canonical subject dictionary. |
| `teaching_levels` | UUID PK; unique name; category (`grade`, `preschool`, `exam_prep`, `special`); sort order | Separates grade levels from labels such as exam preparation and specialty tracks. |
| `areas` | UUID PK; name; nullable parent FK to `areas`; unique normalized name within parent scope | Parent node represents city/province; children represent districts/areas. No `kind` column. |
| `subject_aliases`, `level_aliases`, `area_aliases` | Alias ID; canonical FK; display alias; normalized alias unique within its catalogue; source/locale optional | Alias matching normalizes case, whitespace, and Vietnamese diacritic variants while preserving the display label. Ambiguous aliases are not accepted. |

Each imported source entity retains both its first and most recent import-batch reference. On rollback, delete only records first created and last seen in the target batch that have no account claim or user edits. If a record was seen in a later batch, claimed, or edited, preserve it and create an admin review issue instead of deleting it. This lets batch rollback avoid cascading into real-user data without retaining raw CSV snapshots.

### Tutor profiles and provenance

| Entity | Fields and constraints | Notes |
|---|---|---|
| `mentor_profiles` (existing, evolved) | New stable UUID `id` PK; nullable `user_id text` FK to `users`, unique when non-null; public name; bio/note; occupation status; school and major text; nullable graduation year; nullable delivery mode; publication state; source-review state; created/updated timestamps | One table for internal and imported tutors. Existing profiles get IDs and public names backfilled. Imported profiles have no owner until a verified claim is approved. Valid publication states: draft/published/hidden; review states: pending/approved/rejected. |
| `mentor_profile_sources` | `profile_id uuid` PK/FK; `source text`; `source_id bigint`; private source URL; source occupation/status text if needed; import-batch FK; unique `(source, source_id)` | Admin/provenance data is separated from public profile fields. Imported `Mã số` is source-scoped. Manual profiles need no source row. |
| `mentor_profile_subjects` | Composite PK `(profile_id, subject_id)` | Replaces multi-valued subject arrays after backfill. |
| `mentor_profile_levels` | Composite PK `(profile_id, level_id)` | Maps the `Nhận dạy` labels except `Online`, which maps to delivery mode. |
| `mentor_profile_areas` | Composite PK `(profile_id, area_id)` | A profile can teach in multiple areas. |
| `mentor_profile_claims` | UUID PK; profile FK; claimant user FK; state (`pending`, `approved`, `rejected`, `withdrawn`); submitted/reviewed timestamps; reviewer FK; unique active claim per profile | Do not store identity-document images or unnecessary proof payloads. Approval assigns `mentor_profiles.user_id` in one transaction; the unique owner constraint prevents double claims. |

Existing `courses` and `subjects` arrays are backfilled into canonical `mentor_profile_subjects` links through approved aliases; duplicate canonical subjects collapse to one link. Existing `school_level` maps to `mentor_profile_levels`. The `/api/mentors?course=` filter remains as a compatibility alias to canonical subject matching, and the existing `courses` response field is projected from those canonical subject labels during client migration. Keep the old columns only as a temporary compatibility surface while all consumers are switched; do not leave them as a second permanent catalogue.

`mentor_profiles.origin` is a safe public value (`mentora` or `external`) used to label imported listings. `mentor_profile_sources` remains admin-only and holds the external source key and URL; the API does not need to read source details to identify an unverified imported profile.

### Class requests and applications

| Entity | Fields and constraints | Notes |
|---|---|---|
| `classes` | UUID PK; nullable requester FK to `users`; source-scoped `source` + `source_id bigint` unique; state (`open`, `assigned`); nullable coarse `area_id`; nullable delivery mode; nullable sessions/week and minutes/session; safe schedule summary; import-batch FK; timestamps | No salary fields. Parse frequency/duration only when reliable. Public queries never return private detail columns or source URL. |
| `class_private_details` | `class_id` PK/FK; exact address; raw schedule; student context; detailed requirements; source URL; timestamps | Separate RLS policy: admin, original requester, and assigned tutor only. Unparsed source text is preserved here, not dropped into a public note. |
| `class_subjects` | Composite PK `(class_id, subject_id)` | `Môn` values; unrecognized labels are reported, not promoted to subjects. |
| `class_levels` | Composite PK `(class_id, level_id)` | Supports more than one grade or exam-preparation level. |
| `class_applications` | UUID PK; class FK; tutor-profile FK; state (`pending`, `accepted`, `rejected`, `withdrawn`); note; timestamps; unique `(class_id, tutor_profile_id)` | Only a claimed profile owned by the acting mentor may apply. One current application per pair. |
| `application_events` | UUID PK; application FK; actor user FK; prior/new state; timestamp | Immutable history for moderation and reapplication without duplicate current applications. |

`class_private_details.source_status` retains the original source status label; `classes.status` is the normalized state used by policy and discovery. This allows mapping audits without exposing source detail in public responses.

For a locally assigned class, the `assigned` state and accepted application represent the same outcome and must be written in one transaction. An imported row may already be `assigned` even though the source does not identify a tutor; do not synthesize a local application for it. A partial unique index allows at most one accepted application per class. Concurrent acceptances lock the class row before updating applications.

### Resources

| Entity | Fields and constraints | Notes |
|---|---|---|
| `resources` | UUID PK; title; note; location kind (`r2_object`, `external_url`); nullable R2 object key or external URL (exactly one); contributor FK; nullable subject/level FKs; review/publication state; MIME type, byte size and checksum for hosted files; import-batch FK/source path where applicable; timestamps | Postgres stores metadata only. Keep R2 private and do not persist signed URLs. External URLs require publisher/source review. Unclassified or unreviewed resources remain unpublished. |

## Exact validation and state constraints

- `users.status` is `active`, `suspended`, or `deleted`; existing users backfill to `active`. `user_roles.role` is `learner`, `mentor`, or `admin`.
- Subject, level, area, and alias display/normalized values are non-empty. Subject and teaching-level names are unique globally; area names are unique within their parent scope; normalized aliases are unique within each alias catalogue.
- `teaching_levels.category` is `grade`, `preschool`, `exam_prep`, or `special`. An area may have a null parent only for a root location.
- `student_directory.student_number` is non-empty text and unique. Roster email is stored lowercase and unique. `verified_user_id` is nullable and unique when present. Do not enforce the current eight-digit/student-domain pattern on future roster sources.
- `mentor_profiles.user_id` is nullable and unique when present. `origin` is `mentora` or `external`; normalized occupation is `student`, `teacher`, or `graduate`; delivery mode is `online`, `offline`, or `both`, or null. Graduation year is null or between 1900 and 2100; source `0` maps to null. `bio` length is 0–2000 characters. Publication state is `draft`, `published`, or `hidden`; review state is `pending`, `approved`, or `rejected`. A profile is publicly visible only when review is approved and publication state is published.
- `classes.status` is `open` or `assigned`. Class delivery mode is `online` or `offline`, or null. `sessions_per_week` and `minutes_per_session` are positive small integers or null. The requesting account is nullable for imported rows. `classes.source` and positive `source_id` are both null or both present, with uniqueness on `(source, source_id)`.
- `mentor_profile_claims.state` is `pending`, `approved`, `rejected`, or `withdrawn`; at most one pending claim exists per profile and an account owns at most one profile. A claim stores no identity-document image or proof payload.
- `class_applications.state` is `pending`, `accepted`, `rejected`, or `withdrawn`; `(class_id, tutor_profile_id)` is unique; only one application per class may be accepted; application note length is 0–2000 characters. A reapplication reuses the current application and appends an `application_events` row.
- `resources.location_kind` is `r2_object` or `external_url`, and exactly one matching location value is present. `resources.review_state` is `pending`, `approved`, or `rejected`; publication state is `draft`, `published`, or `hidden`. A resource is public only when approved, published, and classified by at least one of subject or level.
- `import_batches.state` is `running`, `completed`, `partial`, `failed`, or `rolled_back`. Failed rows are identified by row number without copying personal or salary values into issue text.

## Source mapping rules

| Source | Mapping |
|---|---|
| `user.csv` | Ignore `STT`; store `MSSV` as text, `Họ và Tên` as Unicode full name, and lowercase `Email`. Enforce unique student number and email. Do not create `users` rows. |
| `tutor.csv` | `Mã số` plus `trungtamdaykem.com` source; translate `Sinh viên`, `Giáo viên`, `Đã tốt nghiệp` to occupation codes; `Năm tốt nghiệp = 0` becomes null; split only list fields after CSV quoting is parsed; map `Online` to delivery mode; retain school/major/note text; unresolved aliases generate issues. |
| `course.csv` | Source derived from URL domain; source ID is numeric and unique within source; statuses map to open/assigned only after owner approval; parse valid subjects/levels; `Tin tuyển dụng` is reported, not a subject; coarse area is public while full address/student/requirement details remain private; schedule remains raw if unparsed. Salary columns are dropped before persistence, staging, or logging. |
| `Data/raw/materials/` | Index only reviewed materials. Keep original relative path as provenance, derive canonical tags only after review, compute checksum/type/size, and store approved bytes in private R2. Do not assume folder level is correct for the document. |

## Validation and RLS rules

- `student_number` is text; roster emails are lowercase and unique; graduation year is null or plausible, never zero.
- Source ID uniqueness is `(source, source_id)`, not source ID alone. The import checksum is idempotent; changed files update source-controlled fields but never overwrite owner, claim, moderation, or user-managed content.
- Application uniqueness is `(class_id, tutor_profile_id)`; at most one accepted application per class. Claim approval sets a single profile owner atomically.
- `classes.sessions_per_week` and `minutes_per_session` are nullable positive small integers. Unknown or free-form values remain in private raw schedule text.
- New private tables enable RLS. Policies use the transaction-local internal user ID. Grants and policies are tested separately.
- The runtime database role cannot own tables, bypass RLS, or perform DDL. Migration/import roles are separate. Outsiders to private rows receive the existing non-disclosing 404 behavior at the API boundary.
- R2 is private. FastAPI checks resource publication and user access before returning a short-lived signed GET URL; signed URLs are bearer credentials and are not stored or logged.

### Indexes

- Unique lowercased roster email and unique student number.
- `user_roles(role, user_id)` for role membership checks; the primary key also supports per-user role lookup.
- Unique profile owner when `user_id` is not null; unique source key on `(source, source_id)`; profile discovery index on publication/review state.
- Reverse lookup indexes on every taxonomy join table, e.g. `(subject_id, profile_id)` and `(area_id, profile_id)`, in addition to each composite primary key.
- Class listing index on `(status, area_id, created_at)` and reverse taxonomy indexes on class-subject/class-level links.
- Partial unique index on `class_applications(class_id)` where state is accepted; supporting indexes on `(class_id, state)` and `(tutor_profile_id, state)`.
- Import issue index on `(batch_id, resolution_state)` and resource discovery index on `(publication_state, subject_id, level_id, created_at)`.

### RLS policy structure

- Enable RLS and separately grant the minimum SQL privileges. RLS alone does not remove table/column grants.
- Use the existing transaction-local internal actor setting for owner/participant checks; never trust actor IDs supplied by request bodies.
- Admin checks in policies must avoid recursive `user_roles` policy evaluation. Use a narrowly scoped helper with a fixed `search_path` or an equivalent proven policy design, and restrict helper execution privileges.
- `mentor_profile_sources`, `student_directory`, and `import_issues` are admin-only. Public profile rows are visible only when both review and publication states permit them.
- `class_private_details` is visible only to admins, the requester, or the tutor with the accepted application. The public list path reads `classes` without joining this table.
- `class_applications` are visible to the applicant, class requester, and admin; only an owned, verified profile can submit an application.
- R2 authorization is not inherited from Postgres RLS; FastAPI performs the matching resource check before signing a URL.

## Intentional 3NF exceptions

1. `mentor_profiles.public_name` may differ from `users.name`; one is a public tutor name, the other is the account name. Keep both meanings explicit and never use either as a join key.
2. `classes.status` duplicates a local accepted-application state for efficient, stable list filtering and preserves an external source's assigned state even when the tutor is unknown. Local acceptance updates both within one transaction; an imported assigned class has no synthetic application. An invariant test checks the local consistency rule.
3. A temporary legacy `users.role` compatibility field may coexist during the role-table migration. It is not part of the target model and is removed after all consumers use `user_roles`.

School and institution names remain source text for v1; they do not carry dependent institution attributes, so a separate institution table is deferred rather than partially populated.
