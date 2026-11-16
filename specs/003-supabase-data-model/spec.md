# Feature Specification: Supabase-ready mentorship data foundation

**Feature Branch**: `003-supabase-data-model`

**Created**: 2026-11-15

**Status**: Draft

**Input**: User description: "Design the Mentora database per AGENTS.md and Supabase, based on `Data/raw/user.csv`, `Data/raw/tutor.csv`, `Data/raw/course.csv`, and the revised 3NF data plan. Import the three CSV files without losing important information. Do not store passwords or login-provider credentials. Do not store salary. Booking, payment, messaging, and reviews are out of scope."

## Context and scope

Mentora needs a durable data foundation for three source datasets: a student roster (1,811 rows), imported tutor profiles (420 rows), and tutoring-class requests (518 rows), plus study materials grouped by subject and level. The foundation must preserve provenance, normalize repeated labels into shared catalogues, and expose only the information each audience is allowed to see.

This feature defines **what** the data foundation must guarantee. It does not define tables, columns, SQL, or provider-specific implementation details; those belong in `plan.md`. The target database platform is Supabase PostgreSQL as required by the project constitution, while the existing FastAPI service remains the server-side owner of authorization and transactions. The plan must reconcile the two without creating a second source of truth or exposing privileged credentials to the browser.

**In scope:** account and role records without credentials; student roster records; tutor profiles and their subjects, levels, and areas; class requests and applications; study-resource metadata; shared subject, level, and area catalogues with aliases; import provenance and quality reporting; row-level access rules for roster and private data.

**Out of scope:** booking sessions, payments, messaging, reviews, progress analytics, live collaboration, AI generation, and any public exposure of the source roster.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Import the three source datasets safely and repeatably (Priority: P1)

An administrator imports the roster, tutor listings, and class requests into the platform. The import preserves every meaningful source value, reports anything it cannot classify, and can be run again without creating duplicates.

**Why this priority**: Nothing else can be built until the source data is stored correctly and can be trusted. A partial or lossy import would poison every later feature.

**Independent Test**: Run the import against an empty database, compare row counts and sampled values with the CSV files, then run the same import again and confirm that no duplicate records appear.

**Acceptance Scenarios**:

1. **Given** an empty database and the three source files, **When** the administrator runs the import, **Then** 1,811 roster records, 420 tutor profiles, and 518 class requests are stored, and every stored row can be traced to its source file, source identifier, and import batch.
2. **Given** a completed import, **When** the same files are imported again, **Then** the record counts do not change and no source record is duplicated.
3. **Given** a row whose subject, level, or area label has no catalogue alias, **When** the import runs, **Then** the row is still stored with its original text and the label appears in a review report rather than being silently dropped or guessed.
4. **Given** a row that cannot be parsed safely, **When** the import runs, **Then** the batch is marked as partial, the failed row is identified, and previously imported rows remain intact.
5. **Given** the source files contain salary columns, **When** the import runs, **Then** no salary amount is stored and the platform records that fees are agreed outside the system.
6. **Given** a graduation year of `0` in a tutor row, **When** the row is stored, **Then** the graduation year is treated as unknown rather than as a real year.
7. **Given** an eight-digit student number, **When** it is stored, **Then** leading zeros are preserved exactly.

---

### User Story 2 - Discover mentors and open classes without exposing private data (Priority: P2)

A prospective learner searches published tutor profiles and open class requests. They see enough information to judge fit, but never see the roster, exact home addresses, student details, or private contact information.

**Why this priority**: Discovery is the first user-facing value of the data, but it must not leak personal data from the roster or the source listings.

**Independent Test**: Query published and open records as a learner, then query hidden, draft, unclaimed, and private records as the same learner; confirm only the permitted records and fields are visible.

**Acceptance Scenarios**:

1. **Given** a published tutor profile, **When** a learner views it, **Then** the learner sees the profile name, subjects, levels, areas, delivery mode, descriptive note, and a clear indication that an imported profile is externally sourced and not yet verified.
2. **Given** an unclaimed imported tutor profile, **When** a learner views it, **Then** the platform does not present the profile as a verified Mentora mentor or imply that the person has agreed to use the platform.
3. **Given** an open class request, **When** a learner views it, **Then** the learner sees the subject, level, coarse area, delivery mode, and a schedule summary, but not the exact address, student name, or student school.
4. **Given** a draft, hidden, or removed record, **When** any non-administrator searches, **Then** the record does not appear in results.
5. **Given** a roster record, **When** any non-administrator searches, **Then** no roster name, student number, or email is visible.
6. **Given** an imported listing whose source terms or personal-data review is unresolved, **When** the platform still holds it, **Then** it is not publicly displayed until an administrator approves it.

---

### User Story 3 - A tutor claims an imported profile and applies to a class (Priority: P3)

A real tutor proves ownership of an imported profile, receives the profile, and applies to open classes. Each class ends with at most one accepted tutor.

**Why this priority**: Imported profiles have no owner. Without a verified claim and a controlled application process, the platform cannot safely connect a class to a real person.

**Independent Test**: Claim an unclaimed profile, attempt to claim it a second time, apply to a class, accept one application, and confirm that the class stops accepting further accepted applications.

**Acceptance Scenarios**:

1. **Given** an unclaimed imported profile, **When** a tutor completes verification, **Then** exactly one account becomes the profile owner and the profile is marked as claimed.
2. **Given** a claimed profile, **When** another account attempts to claim it, **Then** the claim is rejected without revealing the owner's private data.
3. **Given** an open class, **When** a tutor applies, **Then** the application is stored once per tutor and class.
4. **Given** multiple pending applications for one class, **When** an administrator accepts one, **Then** the class becomes assigned and all other pending applications are closed.
5. **Given** an assigned class, **When** another tutor attempts to apply or be accepted, **Then** the platform rejects the action.
6. **Given** a rejected or withdrawn application, **When** the tutor applies again, **Then** the platform keeps at most one active application per tutor and class and records the new attempt without duplicating the active application.

---

### User Story 4 - A student contributes a study resource (Priority: P4)

A signed-in student contributes a study resource with a title, a short note, and a location, and classifies it by subject and level so other learners can find it.

**Why this priority**: Study materials are a secondary but useful part of the data foundation. They can be added after the core catalogues and imports are stable.

**Independent Test**: Create a resource as a contributor, classify it, view it as another learner, and confirm that an unclassified or unreviewed resource is not publicly listed.

**Acceptance Scenarios**:

1. **Given** a signed-in contributor, **When** they add a resource, **Then** the resource records a title, contributor, creation time, and a location that is either an external link or an object-storage reference.
2. **Given** a resource, **When** it is classified by subject and level, **Then** learners can find it through those catalogues.
3. **Given** a resource with no subject or level, **When** it is saved, **Then** it remains unpublished until an administrator or reviewer classifies it.
4. **Given** a resource location that already exists, **When** a contributor submits it again, **Then** the platform reports the duplicate instead of creating a second public entry.
5. **Given** a user who is not the contributor or an administrator, **When** they attempt to edit or delete the resource, **Then** the platform denies the action.

---

### User Story 5 - An administrator audits provenance and reverses a bad import (Priority: P5)

An administrator reviews import reports, investigates a suspicious batch, and removes a batch that was imported from the wrong file without damaging other batches.

**Why this priority**: Imported third-party data will change and may contain mistakes. Auditability and rollback are necessary for safe operations.

**Independent Test**: Import two batches, remove one, and confirm that only that batch's records disappear while the other batch and all manually created records remain.

**Acceptance Scenarios**:

1. **Given** any imported record, **When** an administrator inspects it, **Then** the source name, source identifier, source URL where available, import batch, and import time are visible.
2. **Given** a completed import, **When** the administrator opens the batch report, **Then** the report shows input row count, stored count, rejected count, unmapped labels, and duplicate-source findings.
3. **Given** a batch that must be reversed, **When** the administrator removes it, **Then** only records created by that batch are removed and records linked to other batches or real users are preserved or flagged for manual resolution.
4. **Given** a label that could not be mapped, **When** the administrator adds an alias, **Then** future imports map that label without changing previously stored rows.

### Edge Cases

- Source files contain a byte-order mark, Vietnamese diacritics, quoted commas, and inconsistent capitalization; parsing must preserve the original text and must not split a quoted institution name into separate list values.
- The same source identifier can appear in more than one source. Identity is the combination of source and source identifier, not the identifier alone.
- Class URLs come from two different source domains; the source must be derived from the URL rather than hard-coded to one provider.
- Status labels vary in case and punctuation. "LỚP CHƯA GIAO" and "Lớp đang cần Gia Sư." both mean the class has no tutor; "LỚP ĐÃ GIAO" means it has one. The merge must be confirmed by the data owner before publication.
- One class row uses a non-subject label ("Tin tuyển dụng"); it must be reported and excluded from subject matching, not stored as a subject.
- Graduation years can be `0`, blank, in the past, or in the future for current students; only plausible years are stored as years.
- The same tutor or class may list several subjects, levels, and areas in one free-text cell; each label must be split and mapped independently.
- Area names mix old and new administrative names, districts that were merged, and city aliases; ambiguous matches must be reported rather than guessed.
- Address text can describe an online class, a café, a convenience store, or a relative location rather than a street address; exact addresses must remain private until a tutor is assigned.
- Schedule text can be free-form or missing; an unparsed schedule must be preserved verbatim rather than discarded.
- Roster emails are all lowercase and follow the student-number domain pattern today, but the import must not assume that pattern for future institutions.
- A source record may disappear from a later export; the platform must distinguish "not present in this batch" from "deleted by the owner" and must not silently delete linked real-user data.
- An import can be interrupted mid-batch; a failed import must not leave a batch half-reported as complete.
- A public listing may contain a real person's name from a third-party site; licensing and personal-data review must complete before publication.

## Requirements *(mandatory)*

### Functional Requirements

**Data model and integrity**

- **FR-001**: The data foundation MUST represent accounts, roles, roster entries, tutor profiles, class requests, class applications, study resources, shared catalogues, aliases, and import batches as distinct concepts.
- **FR-002**: The foundation MUST store no passwords, password hashes, login-provider access tokens, refresh tokens, or provider secrets.
- **FR-003**: The foundation MUST NOT store monthly salary or per-session salary. Fee agreement MUST remain outside the system.
- **FR-004**: Roster entries MUST remain separate from platform accounts and MUST NOT create accounts automatically.
- **FR-005**: A roster entry MUST link to at most one verified account, and that link MUST require an explicit verification step.
- **FR-006**: Student numbers MUST be stored as text and MUST preserve leading zeros.
- **FR-007**: A tutor profile MUST support an optional owner account. An imported profile MUST remain valid with no owner.
- **FR-008**: A tutor profile MUST be ownable by at most one account at a time.
- **FR-009**: A class request MUST have exactly one lifecycle state: open or assigned.
- **FR-010**: A class application MUST have at most one active record per class and tutor, and a class MUST have at most one accepted application. Historical attempts MAY be retained separately.
- **FR-011**: Accepting an application and marking the class assigned MUST be one atomic outcome; a failure MUST leave neither change applied.
- **FR-012**: The foundation MUST provide shared catalogues for subjects, teaching levels, and areas, with aliases so equivalent source labels resolve to the same catalogue entry.
- **FR-013**: Areas MUST support a parent-child hierarchy; the hierarchy MUST NOT rely on a separate "kind" attribute to distinguish cities from districts.
- **FR-014**: Roles MUST be stored as data, not as a fixed single column on the account record.

**Import and provenance**

- **FR-015**: Every imported record MUST retain its source name, source identifier, import batch, and import time.
- **FR-016**: The same source record MUST be importable repeatedly without creating duplicates.
- **FR-017**: A single import MUST either complete as a reported batch or fail without being reported as complete; a partial batch MUST identify the affected rows.
- **FR-018**: The import MUST preserve original source text when normalization is uncertain, while storing a normalized value only when the mapping is reliable.
- **FR-019**: The import MUST produce a report containing input counts, stored counts, rejected counts, duplicate findings, and unmapped subject, level, and area labels.
- **FR-020**: The import MUST treat graduation year `0` and other implausible years as unknown, not as real years.
- **FR-021**: The import MUST derive the class source from the listing URL and MUST keep the source identifier scoped to that source.
- **FR-022**: The import MUST reject or quarantine labels that are not valid subjects instead of storing them as subjects.
- **FR-023**: The import MUST keep exact address, student information, and requirement text available to administrators but unavailable to public discovery.
- **FR-024**: An administrator MUST be able to review an import batch and remove only that batch's imported records without deleting records from other batches or real-user data.

**Discovery and privacy**

- **FR-025**: Public discovery MUST show only published tutor profiles and open class requests that have passed source and personal-data review.
- **FR-026**: Public discovery MUST label imported, unclaimed tutor profiles as externally sourced and unverified.
- **FR-027**: Public discovery MUST NOT expose roster names, student numbers, roster emails, exact addresses, student details, or private contact information.
- **FR-028**: Public class discovery MUST show a coarse area and schedule summary rather than the exact address and raw student description.
- **FR-029**: Hidden, draft, removed, or unapproved records MUST be invisible to non-administrators.
- **FR-030**: A search with no results MUST show an explicit empty state and a way to clear filters, and an unmatched catalogue label MUST NOT cause a search failure.

**Ownership, applications, and resources**

- **FR-031**: Claiming an imported profile MUST require verification and MUST result in exactly one owner.
- **FR-032**: A second claim on an owned profile MUST be rejected without disclosing the owner's private information.
- **FR-033**: An application MUST record pending, accepted, rejected, or withdrawn status, and an accepted application MUST close the class to further acceptances.
- **FR-034**: Study-resource metadata MUST record a title, contributor, creation time, and location; file contents MUST NOT be stored as relational database blobs.
- **FR-035**: A study resource MAY be unclassified, but MUST remain unpublished until it has a subject or level classification and passes review.
- **FR-036**: Only the contributor or an administrator MAY edit or delete a study resource.

**Access control and platform alignment**

- **FR-037**: The foundation MUST enforce row-level access rules so that roster data is administrator-only, private class details are hidden from unassigned users, and public records are readable only when approved.
- **FR-038**: Privileged database credentials MUST remain server-side and MUST NOT be shipped to the browser.
- **FR-039**: Timestamps MUST be stored in a single reference time zone and presented in the user's local context.
- **FR-040**: The data foundation MUST be deployable on the project's approved managed PostgreSQL platform and MUST retain its access rules when deployed there.
- **FR-041**: The foundation MUST document every intentional deviation from third normal form and the compensating safeguard for that deviation.
- **FR-042**: The existing FastAPI service and the new data foundation MUST have one declared source of truth for identity, authorization, and writes; the plan MUST name it before implementation.
- **FR-043**: A class request MAY link to a requesting account, and imported requests MUST remain valid without one.
- **FR-044**: Catalogue entry names MUST be unique within their scope (global for subjects and levels, parent-relative for areas), and each alias MUST resolve to exactly one catalogue entry.
- **FR-045**: The roster MUST reject duplicate student numbers and duplicate emails, and MUST store roster emails in lowercase.
- **FR-046**: Every stored record MUST have a creation timestamp, and every mutable record MUST have an update timestamp.

### Key Entities

- **Account and identity**: A person who can sign in. Accounts have a display name, status, roles, and optional linked external identities. Credentials and provider secrets are not part of this entity.
- **Student roster entry**: A student number, full name, email, import provenance, and an optional verified account link. It is private administrative data, not a public profile.
- **Tutor profile**: A person offering tutoring, with name, occupation status, school, major, graduation year, delivery mode, note, source, source URL, publication status, and optional owner account.
- **Class request**: A tutoring need with source, source URL, open or assigned status, area, delivery mode, weekly session count, session length, schedule text, student and requirement notes, and linked subjects and levels.
- **Class application**: The relationship between one tutor and one class, with a status and an audit trail.
- **Subject, teaching level, and area**: Shared catalogues used for search, matching, and classification. Areas form a hierarchy. Aliases connect source labels to catalogue entries.
- **Study resource**: A contributor-supplied study artifact with a title, note, location, contributor, and optional subject and level classifications.
- **Import batch**: A record of one import run, including source, file checksum, counts, status, and error or unmapped-label summary.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A clean import stores 1,811 roster entries, 420 tutor profiles, and 518 class requests with zero unexplained row loss.
- **SC-002**: Re-running the same import produces zero new records and zero duplicate source identifiers.
- **SC-003**: 100% of imported records are traceable to a source, source identifier, import batch, and import time.
- **SC-004**: 100% of source labels that cannot be mapped are reported; after review, the unresolved-label count is zero or every remaining label has a documented decision.
- **SC-005**: The stored class status distribution is exactly 248 open and 270 assigned after the confirmed status mapping.
- **SC-006**: 100% of student numbers retain their original eight-character form, 100% of roster emails are lowercase, and zero graduation years equal `0`.
- **SC-007**: Zero salary values are stored in the database.
- **SC-008**: A non-administrator query for roster data returns zero rows, and a non-administrator query for private class details returns zero exact-address or student-detail values.
- **SC-009**: A published tutor profile and an open class are discoverable by subject, level, and area in under one second for the full imported dataset in the project's reference test environment.
- **SC-010**: A tutor can claim at most one imported profile, and a class can have at most one accepted application under concurrent attempts.
- **SC-011**: Removing one import batch leaves all records from other batches and all manually created records intact.
- **SC-012**: Every intentional third-normal-form exception in the final design has a written rationale and a safeguard.

## Assumptions

- The target platform is Supabase PostgreSQL, as required by the project constitution. The existing FastAPI service remains the server-side owner of identity and authorization during the transition; the plan must state whether Supabase Auth or the existing session mechanism is authoritative before any real user data is stored.
- The source files are the only initial data source. The roster is entirely HCMUS today, so an institution catalogue is deferred; school names remain free text with 324 distinct values in the tutor data.
- The class-status merge is accepted as `open` for both "LỚP CHƯA GIAO" and "Lớp đang cần Gia Sư.", and `assigned` for "LỚP ĐÃ GIAO". The data owner must reconfirm this meaning before public launch.
- Study-resource metadata lives in the database and file contents live in external or object storage; the database does not store PDF blobs.
- Import is an administrator-only, server-side operation. It is not a public API.
- Personal names and contact details from third-party listings are personal data. Publication waits for source-usage and personal-data review.
- Exact addresses and student descriptions are private. A coarse area is sufficient for public discovery.
- Vietnamese labels may differ by case, diacritics, and spacing; alias matching normalizes those differences while preserving the original display text.
- Source identifiers are stable within a source but not across sources.
- Duplicate person names are allowed; a name is not an identity key.
- The existing demo accounts and synthetic sessions may remain for course demonstrations, but they must not be mixed with imported real-person data in a public environment.
- Times are stored in a single reference time zone and displayed in `Asia/Ho_Chi_Minh` for local users unless a user-specific time zone is introduced later.
- The platform has no payment, booking, messaging, review, or AI feature in this scope.

## Dependencies and constraints

- The project constitution requires PostgreSQL row-level security, zero-cost operation, and no public training on student data.
- `AGENTS.md` requires idempotent migrations, service-layer authorization, repository-owned SQL, and tests that exercise real database behavior.
- The existing architecture document describes FastAPI, psycopg, PostgreSQL, and participant-scoped RLS. The new data foundation must not duplicate or bypass those controls.
- The current demo stack runs local PostgreSQL 17. Supabase is the target platform, not a deployed environment yet.
- The plan must define how Supabase migrations, row-level security policies, Auth linkage, and object storage are applied, and how the FastAPI service connects to them without creating a second identity or authorization path.
- `AGENTS.md` requires idempotent migrations and a single migration path. The plan must decide whether Supabase migrations or `backend/migrations/NNN_*.sql` are authoritative and must avoid applying both.
- The source files are untrusted input: 1,811 roster rows, 420 tutor rows, 518 class rows, 241 study files, 324 distinct school strings, two class-source domains, 11 zero graduation years, and 199 blank delivery modes.
- Third-party listing terms and Vietnamese personal-data rules must be reviewed before any imported profile is displayed publicly.

## Open decisions to confirm before import

1. **Status meaning**: Confirm that "LỚP CHƯA GIAO" and "Lớp đang cần Gia Sư." are the same open state and that "LỚP ĐÃ GIAO" is assigned.
2. **Resource location**: Confirm external links only, object storage, or both. The default assumption is metadata plus external or object storage, never database blobs.
3. **Institution catalogue**: Confirm that free-text school names are acceptable for the first release, or add an institution catalogue before import.
