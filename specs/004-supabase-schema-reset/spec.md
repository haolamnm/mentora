# Feature Specification: Supabase schema reset and rebuild

**Feature Branch**: `design_data`

**Created**: 2026-11-16

**Status**: Draft

**Input**: User description: "Xóa toàn bộ dữ liệu hiện tại trong database Supabase, dựng lại theo thiết kế gộp (bảng hiện có cộng bảng mới), rồi nạp dữ liệu cào về trong `Data/raw/`."

## Context and scope

The Mentora Supabase project currently holds a schema that no longer matches the merged data design. This feature covers a **one-time, rehearsed, destructive rebuild of the `public` schema** followed by a controlled reload of catalogues and scraped data. It does not change the product's user-facing behaviour: every existing user journey (sign in, find a mentor, book a slot, use the workspace) must work after the rebuild exactly as before, and the client contract must not move.

Out of scope: any change under `frontend/`; changes to Supabase-managed schemas (`auth`, `storage`, `extensions`, `realtime`) or Supabase roles; importing material files under `Data/` (separate, gated phase; that directory does not exist yet); publishing scraped listings to the public.

### Execution gates

- **Phase A (default scope)**: repository changes plus a full rehearsal on a second project. The live main project is not modified.
- **Phase B (live reset)**: starts only after (1) written owner approval naming the target project and database, (2) the owner's classification of the current data as demo or real, and (3) a verified rehearsal restore. If the data is classified as real, a restore-back plan is agreed before deletion; otherwise the data is treated as disposable.

### Supplied source data (verified 2026-11-16)

`Data/` contains exactly three files and no `materials/` subdirectory:

| File | Rows | Columns (as supplied) |
|---|---|---|
| `Data/raw/user.csv` | 1,811 | `STT`, `MSSV`, `Họ và Tên`, `Email`; 1,811 unique student numbers, no empty emails |
| `Data/raw/tutor.csv` | 420 | `Mã số`, `Tên gia sư`, `Hiện là`, `Trường`, `Chuyên ngành`, `Năm tốt nghiệp`, `Nhận dạy`, `Các môn`, `Khu vực`, `Thông tin khác`, `URL hồ sơ`; 420 unique source IDs |
| `Data/raw/course.csv` | 518 | `Mã lớp`, `Trạng thái`, `Môn`, `Lớp`, `Địa chỉ`, `Lương/tháng (đ)`, `Lương/buổi (đ)`, `Số buổi`, `Thời gian`, `Thông tin HS`, `Yêu cầu`, `Hình thức`, `URL`; 518 unique class IDs |

Observed facts that the import must handle:

- Files are UTF-8 with a byte-order mark in the first header cell.
- Course states are `LỚP ĐÃ GIAO` (270 = assigned), `Lớp đang cần Gia Sư.` (199) and `LỚP CHƯA GIAO` (49); together the last two are the 248 open requests.
- 11 tutor rows have graduation year `0`, which means unknown.
- 135 tutor rows carry `Online` inside the `Nhận dạy` list; it is a delivery mode, not a level.
- Subject, level and area cells are often comma- or `+`-separated multi-value lists that use mixed synonyms (`Anh Văn` / `Tiếng Anh`, `Lý` / `Vật Lý`) and mixed casing.
- Tutor areas are districts from several cities (`Quận 1` mostly Ho Chi Minh City, plus `Quận Ninh Kiều` Can Tho, `Quận Hải Châu` Da Nang, `Quận Ba Đình` Ha Noi).
- Course addresses mention `Hà Nội` (61), `TP.HCM`/`TPHCM`/`Hồ Chí Minh` (52), `Đà Nẵng` (13), `Đồng Nai` (7), `Bình Dương` (4), `Cần Thơ` (1); the city is sometimes absent and implied by the district.
- Both salary columns are populated in the source and must never be stored or echoed.
- All 199 rows with state `Lớp đang cần Gia Sư.` have an empty `Hình thức`; delivery mode is therefore unknown for them.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Reversible destructive reset (Priority: P1)

The data owner and the operator agree on exactly which database will be wiped, take a verified backup and a row-by-row inventory, and only then remove every object from the `public` schema. Until the backup is proven readable, nothing is deleted.

**Why this priority**: The reset destroys data that cannot be regenerated (workspace versions, AI-generated revision assets, credentials). Without this story, every later step is unsafe. This story alone delivers value: a safe, auditable backup of the current state.

**Independent Test**: Run the inventory and backup against a non-production rehearsal project, confirm the dump lists every table, and confirm that a restore into a clean rehearsal database reproduces the same table and row counts. No destructive step is performed on the main project.

**Acceptance Scenarios**:

1. **Given** the current main project, **When** the operator records the project identity and the database name and obtains written owner agreement, **Then** the target is unambiguous and recorded before any deletion.
2. **Given** a captured backup, **When** the backup is listed and restored into a clean rehearsal database, **Then** every `public` table, constraint and row count from the inventory is present.
3. **Given** a failed or unreadable backup, **When** the operator checks it, **Then** the reset MUST NOT proceed.
4. **Given** the `public` schema is emptied, **When** the operator inspect the remaining schemas, **Then** `auth`, `storage`, `extensions` and `realtime` and the cluster-level application role are unchanged.

---

### User Story 2 - Rebuild a schema that keeps the existing client contract (Priority: P2)

After the wipe, the operator rebuilds the schema from the repository's migrations. Existing tables and columns come back with the same names, types and constraints the running application already reads; the merged design only adds new tables and nullable columns.

**Why this priority**: A missing or retyped column silently breaks the API and therefore the product. The rebuild is the difference between "a clean database" and "a working product".

**Independent Test**: Apply the migrations to a throwaway database and run the existing backend test suites; every previously passing booking, learning and data-foundation test still passes, and the client contract is unchanged.

**Acceptance Scenarios**:

1. **Given** an empty `public` schema, **When** all repository migrations are applied in order, **Then** every pre-existing table and column needed by the current API exists with its original type and nullability semantics.
2. **Given** the rebuilt schema, **When** the backend contract tests run, **Then** sign-in, mentor discovery, booking and workspace flows pass without any client change.
3. **Given** the rebuilt schema, **When** the operator inspects row-level access rules, **Then** every table in `public` has row-level security enabled and the application role has only the privileges it needs.
4. **Given** the rebuilt schema, **When** a new class is booked, **Then** the booking can optionally point at a class, and that link is empty for existing booking behaviour.
5. **Given** the role cleanup is deferred, **When** the rebuild finishes, **Then** the legacy single-role column on the account record is still present and still readable by current code.

---

### User Story 3 - Load catalogues and scraped data idempotently (Priority: P3)

The operator seeds the shared catalogues (subjects, teaching levels with categories, city/district areas, and synonym aliases), then imports the three scraped files. The import is dry-run by default, reports what it would do, and only writes on an explicit apply. Running it twice changes nothing the second time.

**Why this priority**: Without catalogues the listings cannot be classified; without an idempotent, reported import the loaded data cannot be trusted or audited.

**Independent Test**: Dry-run the three files against a rehearsal database, compare the report with the expected counts, apply, then run the same files again and confirm identical stored counts with zero duplicates.

**Acceptance Scenarios**:

1. **Given** the three scraped files, **When** the import runs in report-only mode, **Then** it reports input, stored, rejected and duplicate counts plus every unmapped subject, level and area label, and the report contains no personal names, emails, addresses or salary values.
2. **Given** an approved mapping, **When** the import is applied, **Then** every tutor row creates one placeholder account marked as a mentor plus one unpublished mentor profile carrying its source provenance.
3. **Given** the import was applied once, **When** the same files are imported again, **Then** the stored row counts do not change and no duplicate records appear.
4. **Given** an unmapped catalogue label, **When** the operator adds an alias and re-runs the report, **Then** the label resolves and the previously reported count of unmapped labels drops accordingly.
5. **Given** scraped listings, **When** the import completes, **Then** no salary, per-session fee, roster account or password is stored, and no scraped profile is publicly visible yet.

---

### User Story 4 - Private data stays private after the rebuild (Priority: P4)

The student roster, exact class addresses and student context, source provenance, and unapproved scraped profiles remain unreadable through the public API key. Only approved, published records are discoverable.

**Why this priority**: The scraped data contains real people. A rebuild that forgets an access rule leaks personal data publicly.

**Independent Test**: Using the public API key, attempt to read the roster, a class's private details, and an unapproved scraped profile; all attempts return no rows or not-found.

**Acceptance Scenarios**:

1. **Given** the rebuilt database, **When** the public key queries the student roster, **Then** no rows are returned.
2. **Given** a class listing, **When** an unassigned user reads it through the public key, **Then** only the coarse area and an approved summary are visible, never the exact address, schedule text or student context.
3. **Given** a scraped mentor profile awaiting review, **When** any non-administrator reads mentor discovery, **Then** the profile does not appear.
4. **Given** an approved published profile, **When** a learner browses mentors, **Then** the profile appears and is clearly labelled as externally sourced and unverified until claimed.

---

### User Story 5 - Prove recovery and leave a recoverable state (Priority: P5)

After the rebuild and load, the operator takes a second backup, proves the documented recovery path works, and records the result. The project ends in a state that can be restored without guesswork.

**Why this priority**: A rebuild without a tested restore path is a one-way door. This story turns the operation into a repeatable procedure for the next environment.

**Independent Test**: On the rehearsal project, restore the pre-wipe backup after a completed rebuild, then restore the post-rebuild backup, and confirm the expected counts in each state.

**Acceptance Scenarios**:

1. **Given** a completed rebuild and load, **When** the operator takes a post-rebuild backup, **Then** it is stored alongside the pre-wipe backup outside the repository.
2. **Given** both backups, **When** the operator follows the documented recovery steps on the rehearsal project, **Then** each restore produces its expected table and row counts.
3. **Given** the operation is finished, **When** the operator reviews the repository, **Then** no connection string, password or dump is committed, and no file under `frontend/` has changed.

### Edge Cases

- The main project is accidentally pointed at instead of the rehearsal project, or vice versa: the target must be recorded and confirmed in writing before any destructive step, and the identity check must be repeated immediately before deletion.
- The connection can only use IPv4: migration and bulk load must run over a session-mode connection, never a transaction-mode pooler, with TLS required.
- An extension owns objects inside `public`: those objects must be excluded from the wipe, otherwise the extension breaks.
- The pre-wipe backup exists but restores with errors: the operation stops; a restore rehearsal is mandatory before the main project is touched.
- A source CSV is missing, empty or differs from the reviewed checksum: the import reports the mismatch and writes nothing.
- A CSV header carries a byte-order mark, quotes, or commas inside a cell: parsing must still map columns correctly and must not treat the BOM as part of the first column name.
- A subject, level or area cell contains several labels joined by comma, `+` or `-`, with inconsistent casing or a synonym not yet in the catalogue: each part is resolved independently and unresolved parts are reported, never coerced into a new catalogue entry.
- A course row has an empty delivery form or an empty salary column: the import records the mode as unknown and stores no salary, rather than defaulting to offline or zero.
- A tutor area is a bare district name with no city: the import resolves it only when the district is unambiguous, otherwise reports it for review.
- The supplied `Data/` tree has no `materials/` directory: the material inventory phase is skipped and no placeholder or empty bucket is created.
- The same tutor appears twice in the source, or a tutor claims a profile later: provenance uniqueness prevents a duplicate listing, and claiming must not create a second profile for the same account.
- A scraped listing is later claimed by a real account: the placeholder account must not be treated as a real user in statistics, must not already own slots, bookings or credentials, and must not keep login identities.
- A catalogue label is ambiguous or maps to two entries: the import pre-aggregates such labels **for review**, writes nothing until an alias resolves them, and reports the count rather than relaxing the mapping rule. Labels may be cosmetically similar while distinct; a reviewed claim table that aggregates synonyms MUST NOT be relied on to collapse them.
- The project is on a plan without automated backups and pauses after inactivity: the runbook must state how and when it is resumed and backed up.

## Requirements *(mandatory)*

### Functional Requirements

**Safety and reversibility**

- **FR-001**: The operation MUST identify the target project and database in writing and obtain owner agreement before any destructive action.
- **FR-002**: The system MUST produce, before deletion, a complete custom-format backup of the `public` schema and a per-table row-count inventory.
- **FR-003**: The system MUST verify that the pre-deletion backup is readable and restorable into a clean rehearsal database, and MUST block deletion when verification fails.
- **FR-004**: Deletion MUST be limited to tables, views, materialized views, routines and user-defined types owned by the `public` schema; it MUST NOT remove or reset Supabase-managed schemas, roles or default privileges.
- **FR-005**: Deletion MUST run inside a single transaction and MUST be preceded by a listing of exactly which objects will be removed; the post-deletion listing MUST be empty.
- **FR-006**: Objects owned by a database extension that live in `public` MUST be excluded from deletion.
- **FR-007**: The whole procedure MUST run against the managed project without local container tooling.

**Rebuild and compatibility**

- **FR-008**: The rebuild MUST use the repository's existing migration mechanism and MUST apply migrations in a single, declared order.
- **FR-009**: Every pre-existing table and column consumed by the current API MUST be recreated with compatible names, types and constraints.
- **FR-010**: The merged design MUST be represented without creating an `external_mentors` table; imported mentors MUST share the existing mentor profile entity, linked to a placeholder account row.
- **FR-011**: New columns added to existing tables MUST be nullable or defaulted so that existing writers and readers continue to work.
- **FR-012**: A booking MUST be able to reference at most one class, and that reference MUST be optional.
- **FR-013**: The system MUST provide an atomic ownership transfer for an imported mentor profile: it succeeds only when the placeholder account has no login identities, no slots, no bookings and no credentials and the claimant has no other mentor profile; it moves the profile to the claimant and removes the placeholder in one transaction, and otherwise fails without partial change.
- **FR-014**: The legacy single-role column on the account record MUST remain in place while current code still reads it; the role cleanup migration MUST NOT be applied by this feature.
- **FR-015**: Row-level security MUST be enabled on every table in `public`, and the application role MUST receive only the minimum privileges each use case needs.
- **FR-016**: Source provenance for imported profiles MUST be unique per source and source identifier, and source name and source identifier MUST be either both present or both absent.
- **FR-017**: The repository MUST contain no committed connection strings, passwords or data dumps, and the source data directory MUST be excluded from version control.

**Catalogues and import**

- **FR-018**: The system MUST seed shared catalogues for subjects, teaching levels (including a level category), areas with a city/district parent-child hierarchy for Ho Chi Minh City, Ha Noi, Da Nang and Can Tho, and synonym aliases so equivalent source labels resolve to one entry.
- **FR-019**: A delivery-mode label such as "Online" MUST be stored as delivery mode, never as an area, subject or level.
- **FR-020**: The import MUST use the repository's existing import entry point, MUST default to report-only, and MUST require an explicit apply flag plus a confirmed status mapping; the three supplied files under `Data/raw/` are the only inputs for this feature.
- **FR-021**: The import MUST read the connection string from an environment variable and MUST never accept or print credentials in the report.
- **FR-022**: The import MUST report input, stored, rejected and duplicate counts and every unmapped subject, level and area label, with no personal names, emails, addresses or salary values in the report.
- **FR-023**: The import MUST treat implausible graduation years, including zero, as unknown.
- **FR-024**: The import MUST NOT store monthly salary or per-session salary, MUST NOT create accounts from the student roster, and MUST NOT print salary or roster identifiers.
- **FR-025**: Re-running the import with unchanged files MUST be idempotent: counts stay the same and no duplicate records are created.
- **FR-026**: Every imported mentor MUST start unpublished and unreviewed, and MUST become publicly discoverable only after an explicit source, rights and privacy approval.
- **FR-027**: A mapping conflict, a missing file, a checksum mismatch or a malformed row MUST cause the import to report and write nothing for that file, rather than silently skipping.

**Privacy and verification**

- **FR-028**: The student roster MUST be unreadable through the public API key and MUST NOT create accounts automatically.
- **FR-029**: Exact addresses, student context, requirements and source provenance MUST be readable only by administrators, the requester, or an accepted mentor.
- **FR-030**: Public discovery MUST show only open class requests and approved published mentor profiles, and MUST visibly label imported unclaimed profiles as externally sourced and unverified.
- **FR-031**: The rebuilt system MUST pass the existing backend booking, learning and data-foundation test suites, run against a disposable test database rather than the main project.
- **FR-032**: The feature MUST NOT modify anything under `frontend/`.
- **FR-033**: The operation MUST end with a post-rebuild backup stored alongside the pre-wipe backup, a documented and rehearsed restore procedure, and no temporary dump left in the repository.
- **FR-034**: Material files under `Data/` MUST NOT be uploaded, published or imported by this feature; because no materials directory is present in the supplied data, this feature covers only the three CSV files and MUST NOT invent or download material files.
- **FR-035**: The import MUST accept a UTF-8 byte-order mark in the header row without misreading the first column.
- **FR-036**: The import MUST split multi-value subject, level and area cells, trim them, and resolve each label through the alias catalogue; labels that do not resolve MUST be reported, never stored as new catalogue entries.
- **FR-037**: The import MUST map course states so that `LỚP ĐÃ GIAO` becomes assigned and both `Lớp đang cần Gia Sư.` and `LỚP CHƯA GIAO` become open, case-insensitively and ignoring surrounding punctuation.
- **FR-038**: The import MUST treat an empty delivery form as unknown rather than guessing a mode, and MUST NOT copy the raw exact address into a publicly readable field.
- **FR-039**: The student roster MUST preserve leading zeros in student numbers and store emails in lowercase.

### Key Entities

- **Database target**: the specific managed project and database that will be emptied, identified before any destructive action.
- **Backup and inventory**: a custom-format dump plus per-table row counts, kept outside the repository and verified by a rehearsal restore.
- **Account**: a platform identity, including placeholder accounts for imported mentors; placeholder accounts have no login identity and are excluded from real-user statistics.
- **Role membership**: role assignments stored as data, separate from the transitional single-role column.
- **Mentor profile**: the single profile entity for app mentors and imported listings; owns contact/bio, provenance, review and publication state, and optional owner account.
- **Claim**: a request by a real account to take ownership of an imported mentor profile, with one owner at a time.
- **Student roster entry**: private administrative data, never an account, linked to at most one verified account.
- **Class request**: a searchable public row with coarse area, lifecycle state (open or assigned), optional requester, and private details kept apart.
- **Class application**: a request by a mentor for a class, one active per class and mentor, at most one accepted per class.
- **Catalogue entries and aliases**: subjects, teaching levels with category, hierarchical areas, and alias expansions for equivalent source labels.
- **Import batch and issues**: an auditable record of each import run and the unresolved labels or rejected rows it produced.
- **Study resource**: resource metadata linking a file location to catalogues and a contributor, held unpublished until reviewed.
- **Booking**: the existing session booking, optionally linked to a class.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of `public` objects present before the operation are represented in a readable backup, and a rehearsal restore reproduces the pre-wipe row count for every table.
- **SC-002**: After the wipe, an inventory query of the `public` schema returns zero rows, while `auth`, `storage`, `extensions` and `realtime` and the cluster application role remain intact.
- **SC-003**: 100% of the tables in the rebuilt `public` schema have row-level security enabled, and 0 public-key reads return roster rows, private class details, or unapproved scraped profiles.
- **SC-004**: All existing backend booking, learning and data-foundation tests pass against the rebuilt schema with no client change, and `git diff --stat frontend/` is empty.
- **SC-005**: The three supplied files import to 1,811 roster rows, 420 placeholder-mentor/profile pairs and 518 classes, with 248 open (199 requested + 49 unassigned) and 270 assigned, and 11 unknown graduation years; a second run leaves every stored count unchanged.
- **SC-006**: 0 stored records contain monthly or per-session salary, and 0 accounts are created from the student roster.
- **SC-007**: 0 unapproved scraped profiles and 0 non-open classes are visible publicly.
- **SC-008**: Both a pre-wipe and a post-rebuild backup exist outside the repository, and the documented restore procedure has been executed successfully at least once on a rehearsal project.
- **SC-009**: 0 connection strings, passwords or data dumps are committed to the repository.
- **SC-010**: The entire operation is completed without local container tooling.

## Assumptions

- The owner classifies the current main-project data as demo or real before the live deletion gate; the procedure is safe either way because a verified backup and a rehearsal restore are mandatory, and no automatic restore-back is performed without a written plan.
- The live destructive step is gated separately from the repository work: Phase A produces and proves the changes on a rehearsal project, and Phase B runs only after written owner approval.
- A second managed project is available as a rehearsal target, and the complete procedure is rehearsed there before the main project is touched.
- The repository's migration mechanism remains the single source of schema truth; no objects are created by hand in the dashboard.
- The merged design follows the already-drafted data-foundation design: imported mentors share the mentor profile entity, provenance is tracked per source record, and class private details are split from the public listing.
- Existing naming in the repository's data-foundation migration takes precedence over older draft naming where the two disagree; any rename must preserve the current client contract.
- Scraped profiles stay unpublished until the data owner records source, rights and privacy approval; the approval itself is a human gate outside this feature.
- The supplied source data is exactly `Data/raw/user.csv` (1,811 rows), `Data/raw/tutor.csv` (420 rows) and `Data/raw/course.csv` (518 rows); no `materials/` directory exists yet, so the material inventory and upload gate are deferred without blocking this feature.
- Imported tutor names live on the placeholder account, the free-text introduction lives on the mentor profile, and no duplicate name column is added to the profile.
- Study materials are stored in private object storage outside the relational database, consistent with the project constitution's zero-egress storage principle; the upload gate is a later feature.
- The managed plan may not include automated backups, so backup timing and project-resume handling are part of the runbook rather than the product.
- The client contract is fixed: frontend code and API response shapes are not changed by this feature.
