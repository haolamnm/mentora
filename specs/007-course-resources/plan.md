# Implementation plan: course-resource storage (SCRUM-78)
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

## Scope split
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

| Half | Status | Depends on |
|---|---|---|
| Storage adapter, upload validation, unit tests, spec/plan/tasks | Implemented in this branch | None |
| `resources` table, repository, service authorization, upload/list/download routes, HTTP tests | Blocked | SCRUM-79 (S4-27, Dat) |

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

The blocked HTTP tests will be added to `backend/tests/test_resources.py` after S4-27: upload/list/download, outsider upload, private download denied, oversize/type rejected, traversal filename, removed file unavailable, and one-row-per-upload persistence.

## Rollout
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

No migration or configuration key is added in this branch. When S4-27 lands, add `MENTORA_RESOURCE_DIR` (default `backend/var/resources`, ignored by git) and wire the adapter in `main.py` with the repository/service. The local directory must be writable in the deployment environment; object storage is the documented next step, not a current claim.

## Remaining risks
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

- The proposed schema may change when Dat owns S4-27; the adapter is independent, but the repository/API work must follow the merged migration.
- A local directory does not survive a Vercel function filesystem; the course deployment must use a persistent volume or R2 before claiming upload works in production.
- PDF header validation is not malware scanning; the UI must not claim files are virus-checked.
