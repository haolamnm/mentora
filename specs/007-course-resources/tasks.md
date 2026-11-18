# Tasks: course-resource storage (SCRUM-78)
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

| Task | Status | Evidence |
|---|---|---|
| Spec, plan and tasks | Done | `specs/007-course-resources/` |
| Storage adapter (`save`, `read`, `delete`, opaque keys) | Done | `backend/mentora/features/resources/storage.py` |
| Upload validation (PDF type/header, 50 MB, unsafe names) | Done | Same module; `ResourceRejected` |
| Unit tests | Done | `backend/tests/test_resource_storage.py` |
| S4-27 resource schema | Done | `spec.md` → Implemented schema |
| Merge S4-27, align column names | Done | `backend/migrations/009_resources.sql` |
| `ResourceRepository` + metadata persistence | Done | `backend/mentora/features/resources/repository.py` |
| `ResourceService` authorization (mentor published, learner access, removal) | Done | `backend/mentora/features/resources/service.py` |
| `POST /api/resources`, `GET /api/resources`, `GET /api/resources/{id}/download`, `DELETE /api/resources/{id}` | Done | `backend/mentora/features/resources/api.py` |
| HTTP tests (outsider, private, oversize, removed) | Done | `backend/tests/test_resources.py` |
| S4-36 learner reports + administrator moderation queue | Done | `POST /api/resources/{id}/reports`, `GET /api/resources/admin/reports`, `POST /api/resources/{id}/moderation` |
| S4-36 administrator course catalogue | Done | `GET/POST /api/resources/catalogue`, `PUT /api/resources/catalogue/{code}` |
| Moderation/catalogue HTTP tests | Done | `backend/tests/test_resources.py` (report dedupe, hide/restore, wrong-report target, immutable code) |
| Dismiss a report with reason and audit without changing resource visibility | Done | `backend/tests/test_resources.py`; `009_resources.sql` |
| Preserve incompatible legacy FG9 tables when creating current resource schema | Done | `009_resources.sql` renames them to `legacy_*` tables |
| Configure `MENTORA_RESOURCE_DIR` and wire the adapter | Done | `backend/mentora/main.py` and `core/config.py` |
| API contract docs (`docs/pa4-implementation/api-contracts.md`) | Done | Course resources section |
| Peer review + PR | Pending | Human reviewer from the rotation |

## Notes
- The storage adapter remains independently replaceable, while the current API persists metadata through `009_resources.sql`.
- The 50 MB limit and PDF-only rule come from UC-07; do not relax them in the UI.
- Local storage is not a production claim: Vercel function storage is ephemeral, so object storage or a persistent volume is required before a hosted upload demo.
