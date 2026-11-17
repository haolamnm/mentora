# Tasks: course-resource storage (SCRUM-78)
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

| Task | Status | Evidence |
|---|---|---|
| Spec, plan and tasks | Done | `specs/007-course-resources/` |
| Storage adapter (`save`, `read`, `delete`, opaque keys) | Done | `backend/mentora/features/resources/storage.py` |
| Upload validation (PDF type/header, 50 MB, unsafe names) | Done | Same module; `ResourceRejected` |
| Unit tests | Done | `backend/tests/test_resource_storage.py` |
| Schema proposal to Dat for S4-27 | Done (proposal) | `spec.md` → Proposed schema |
| Merge S4-27, align column names | Blocked | SCRUM-79 (Dat) |
| `ResourceRepository` + metadata persistence | Blocked | Needs `resources` table |
| `ResourceService` authorization (mentor published, learner access, removal) | Blocked | Needs repository and S4-06/S4-16 |
| `POST /api/resources`, `GET /api/resources`, `GET /api/resources/{id}/download` | Blocked | Needs service + schema |
| HTTP tests (outsider, private, oversize, removed) | Blocked | Needs routes |
| Configure `MENTORA_RESOURCE_DIR` and wire the adapter | Blocked | Needs the service |
| API contract docs (`docs/pa4-implementation/api-contracts.md`) | Blocked | Needs routes |
| Peer review + PR | Pending | Human reviewer from the rotation |

## Notes
- The storage half is deliberately schema-free; it can be reviewed and merged before S4-27.
- The 50 MB limit and PDF-only rule come from UC-07; do not relax them in the UI.
- Local storage is not a production claim: Vercel function storage is ephemeral, so object storage or a persistent volume is required before a hosted upload demo.
