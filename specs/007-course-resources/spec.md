# Feature specification: course-resource upload and download (SCRUM-78)
Performed: Nguyen Minh Duc (AI-assisted) | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

Created 2026-11-16. Sprint 4 lane: SCRUM-78 (S4-26), FG9, UC-07, UC-11. The task has two halves: a storage/validation half and a catalogue/API half. This document records both implementation halves and their boundary.

## Stories and acceptance

A mentor uploads a PDF study resource tagged with a course, title, topic and optional week. A learner searches the catalogue and downloads a permitted resource. Removed or moderated files must stop being downloadable, and a client-supplied filename must never become a filesystem path.

Acceptance for the storage half, covered by `backend/tests/test_resource_storage.py`:

- A valid PDF is stored and read back byte-for-byte; the stored key is generated, opaque and does not contain the client filename.
- Only `application/pdf` is accepted: extension, declared media type and the `%PDF-` header are all checked. Empty files and files over 50 MB are rejected.
- Traversal names (`../`, `..\`, absolute paths, `C:` drive/ADS names, NUL) are rejected before any write; traversal-shaped read/delete keys return not-found rather than touching the filesystem.
- Deleting an object makes it unreadable; deleting an already-missing valid key is a no-op.

The catalogue/API acceptance covered by the implementation and HTTP tests:

- A mentor-owned upload persists metadata plus the storage key; a learner or an outsider cannot upload or list private rows.
- A learner can list/download only active resources; a removed/hidden resource is not downloadable. Mentor-initiated permanent removal deletes the stored object; administrator moderation retains bytes so a decision can be restored.
- The download route resolves the stored key server-side; the API never exposes a filesystem path or a public bucket URL.

## Constraints and remaining scope

The adapter is a local-filesystem implementation behind a small interface; object storage (Cloudflare R2 in the use-case target) is a later replacement, not a requirement for this sprint. Authorization, audit history and metadata validation stay in the service/repository layers, not in the adapter. The API will stream downloads; there is no static file server and no public directory listing.

The browser UI (S4-34, Tri) is a separate lane. Moderation decisions (S4-36)
are implemented against the same `009_resources.sql` schema: report, queue,
dismiss/hide/restore/remove with an audit row, and administrator-only
course-catalogue writes. Dismiss resolves a report without changing resource
visibility; resource states stay `active`, `hidden` and `removed`.

## Implemented schema for S4-27 (SCRUM-79) and S4-36

The API follows the merged `009_resources.sql` migration, which also carries the
moderation tables `resource_reports` and `moderation_actions`, the
case-insensitive `courses_name_unique` index, and the administrator RLS policies
for `courses`, reports and audit rows.

| Column | Type / rule |
|---|---|
| `id` | `uuid` primary key, `gen_random_uuid()` |
| `mentor_id` | `text` not null, references `users(id)` on delete cascade |
| `course_code` | `text` not null, references `courses(code)` |
| `title` | `text` not null, 1–200 characters |
| `topic` | `text` not null default `''`, max 200 characters |
| `week` | `integer` null, 1–52 |
| `filename` | `text` not null (client metadata only) |
| `content_type` | `text` not null, check `= 'application/pdf'` |
| `size_bytes` | `integer` not null, `> 0` and `<= 52428800` |
| `storage_key` | `text` not null unique (generated; never returned publicly) |
| `status` | `text` not null default `'active'`, check in (`active`,`hidden`,`removed`) |
| `created_at` | `timestamptz` not null default `now()` |
| `removed_at` | `timestamptz` null |

Indexes: `(course_code, status, created_at desc)` for the catalogue, `(mentor_id, created_at desc)` for a mentor's uploads. RLS: a mentor selects/inserts/updates only their own rows; a learner selects `status='active'`; an administrator may update `status`; only the service role inserts/deletes. The storage object is deleted when `status` becomes `removed`; the row is retained for audit.

## Open decisions

- Whether a mentor must have a published profile before uploading (UC-07 precondition). The service will enforce it after S4-06 is merged.
- Whether `hidden` and `removed` differ in retention; the schema retains both for audit and treats both as non-downloadable.
- Whether a learner's download is logged; no download-event table is proposed in this sprint, so no deduplication claim is made.

## Executed acceptance scenarios (PA5)

These scenarios are the executed system test cases, so they show what the product does now. `scripts/test_docs.py` keeps the table up to date.

### UC-07

<!-- generated: scenarios UC-07 -->

| Case | Given | When | Then | Run 10 |
| --- | --- | --- | --- | --- |
| TC-07-01 | A mentor with a published profile. | 1. Upload a PDF for cs162, week 3. 2. A learner lists cs162. 3. The learner downloads it. | HTTP 201; the resource is listed; the downloaded bytes are identical. | Pass |
| TC-07-02 | A resource named 'Đề cương ôn tập.pdf'. | 1. Download it. | HTTP 200 and the original file name. | Pass |
| TC-07-03 | A mentor with a published profile. | 1. Upload notes.docx. 2. Upload a text file renamed .pdf. 3. Upload an empty PDF. | HTTP 422 each time with the reason; nothing is listed. | Pass |
| TC-07-04 | A mentor with a published profile. | 1. Upload a PDF of exactly 50 MB. 2. Upload one byte more. | HTTP 201, then HTTP 422 'The file exceeds 50 MB.' | Pass |
| TC-07-05 | Signed in as a learner. | 1. Send an upload. | HTTP 403 "Only mentors can manage course resources." | Pass |
| TC-07-06 | A mentor whose profile is not published. | 1. Upload a PDF. | HTTP 409 "Publish your mentor profile before uploading." | Pass |
| TC-07-07 | A mentor with a published profile. | 1. Upload for the unknown course zz999. 2. Use week 0. 3. Use week 53. | HTTP 422 each time. | Pass |
| TC-07-08 | A visible resource. | 1. Report it. 2. Report it again. 3. Another learner reports it. | HTTP 201, HTTP 409, HTTP 201. | Pass |
| TC-07-09 | A visible resource. | 1. Report with 2, 1,000 and 1,001 characters. | HTTP 422, HTTP 201, HTTP 422. | Pass |
| TC-07-10 | A resource of mentor A. | 1. Mentor B removes it. 2. Mentor A removes it. 3. Download it. | HTTP 404, HTTP 204, HTTP 404. | Pass |

<!-- /generated -->

### UC-11

<!-- generated: scenarios UC-11 -->

| Case | Given | When | Then | Run 10 |
| --- | --- | --- | --- | --- |
| TC-11-01 | A reported resource. | 1. Hide it with the report. 2. A learner downloads it. 3. Restore it. 4. Download again. | HTTP 404 while hidden, HTTP 200 after restoring; the report is resolved. | Pass |
| TC-11-02 | A visible resource. | 1. Remove it. 2. Restore it. | HTTP 200, then HTTP 409 "Removed resources cannot be hidden or restored." | Pass |
| TC-11-03 | Signed in as an administrator. | 1. Add a course. 2. Add the same code. 3. Rename it. 4. Change its code. | HTTP 201, HTTP 409, HTTP 200, HTTP 422. | Pass |
| TC-11-04 | A mentor and their own resource. | 1. Read the report queue. 2. Hide the resource. 3. Add a course. | HTTP 403 each time. | Pass |

<!-- /generated -->
