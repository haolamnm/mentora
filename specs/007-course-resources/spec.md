# Feature specification: course-resource upload and download (SCRUM-78)
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

Created 2026-11-16. Sprint 4 lane: SCRUM-78 (S4-26), FG9, UC-07. The task has two halves: a storage/validation half that needs no schema, and a catalogue/API half that waits for SCRUM-79 (S4-27, Dat). This document records both so the blocked work is explicit.

## Stories and acceptance
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

A mentor uploads a PDF study resource tagged with a course, title, topic and optional week. A learner searches the catalogue and downloads a permitted resource. Removed or moderated files must stop being downloadable, and a client-supplied filename must never become a filesystem path.

Acceptance for the storage half, covered by `backend/tests/test_resource_storage.py`:

- A valid PDF is stored and read back byte-for-byte; the stored key is generated, opaque and does not contain the client filename.
- Only `application/pdf` is accepted: extension, declared media type and the `%PDF-` header are all checked. Empty files and files over 50 MB are rejected.
- Traversal names (`../`, `..\`, absolute paths, `C:` drive/ADS names, NUL) are rejected before any write; traversal-shaped read/delete keys return not-found rather than touching the filesystem.
- Deleting an object makes it unreadable; deleting an already-missing valid key is a no-op.

Acceptance that remains blocked on S4-27 (SCRUM-79), to be covered by HTTP tests once the table exists:

- A mentor-owned upload persists metadata plus the storage key; a learner or an outsider cannot upload or list private rows.
- A learner can list/download only active resources; a removed/hidden resource is not downloadable and its storage object is gone.
- The download route resolves the stored key server-side; the API never exposes a filesystem path or a public bucket URL.

## Constraints and remaining scope
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

The adapter is a local-filesystem implementation behind a small interface; object storage (Cloudflare R2 in the use-case target) is a later replacement, not a requirement for this sprint. Authorization, audit history and metadata validation stay in the service/repository layers, not in the adapter. The API will stream downloads; there is no static file server and no public directory listing.

The browser UI (S4-34, Tri) and moderation decisions (S4-36) are separate lanes. This ticket must not invent moderation states beyond `active`, `hidden` and `removed`.

## Proposed schema for S4-27 (SCRUM-79, Dat)
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

This is a proposal for the database owner; Dat may adjust names/types. The API code will follow the merged migration.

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
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

- Whether a mentor must have a published profile before uploading (UC-07 precondition). The service will enforce it after S4-06 is merged.
- Whether `hidden` and `removed` differ in retention; the schema retains both for audit and treats both as non-downloadable.
- Whether a learner's download is logged; no download-event table is proposed in this sprint, so no deduplication claim is made.
