# Implementation plan: course-resource storage (SCRUM-78)
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

## Scope split
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

| Half | Status | Depends on |
|---|---|---|
| Storage adapter, upload validation, unit tests, spec/plan/tasks | Implemented in this branch | None |
| `resources` table, repository, service authorization, upload/list/download/remove routes, HTTP tests | Implemented | SCRUM-79 schema alignment completed |
| Reports, moderation queue/audit and administrator course catalogue (S4-36) | Implemented | Same `009_resources.sql` schema |

## Design
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

`LocalResourceStorage` is an Adapter: it owns bytes, opaque keys and file-level validation only. It never authorizes a user, reads the database or returns a filesystem path. The future `ResourceService` will:

1. require the mentor role and a published profile;
2. validate title/course/topic/week through Pydantic;
3. call `save()` only after the upload is accepted;
4. insert the returned key plus metadata through `ResourceRepository` in one transaction;
5. on a repository failure, delete the just-written object (no orphan public record).

Download will look up the row and authorization first, then `read(key)` and stream bytes with `Content-Disposition` using the stored filename. Removed/hidden rows return not-found. The API never serves the storage directory statically.

## Security and failure handling
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

- **Traversal:** client filenames are metadata only; keys match `[0-9a-f]{32}\.pdf` and are resolved under one root. Invalid keys are not-found, not errors that reveal a path.
- **Content:** extension, declared media type and `%PDF-` header are checked; a renamed executable is rejected. This is file-type validation, not malware scanning.
- **Size:** 50 MB at the adapter boundary; the database check adds a second line of defence.
- **Atomicity:** the future service compensates a failed metadata insert by deleting the object. A stored-but-unreferenced object is recoverable; a public row without bytes is not.
- **Replacement:** the adapter interface is intentionally small (`save`, `read`, `delete`) so R2 can replace the local implementation without touching routes.

## Tests and evidence
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

`backend/tests/test_resource_storage.py` covers valid round-trip, opaque keys, distinct keys, PDF header with leading bytes, unsafe names, extension case, declared type, missing header, empty file, size limit, unknown/traversal read keys, delete idempotence and traversal delete keys. No database is touched, so these tests run in the existing pytest job (Supabase test DB) without a migration.

HTTP tests in `backend/tests/test_resources.py` cover upload/list/download,
outsider upload, invalid files, removed-file access and one-row-per-upload
persistence.

## Rollout
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

`009_resources.sql` adds the idempotent metadata table, indexes, constraints and
RLS. `MENTORA_RESOURCE_DIR` defaults to `backend/var/resources` and the adapter
is wired through `ResourceService`; object storage is the documented next step,
not a current claim.

## Remaining risks
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

- The repository/API follows the merged `009_resources.sql` schema; the adapter remains independent so it can later be replaced by object storage.
- A local directory does not survive a Vercel function filesystem; the course deployment must use a persistent volume or R2 before claiming upload works in production.
- PDF header validation is not malware scanning; the UI must not claim files are virus-checked.
