# S4-20 evidence: workspace and administrator boundaries
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

Date: 2026-11-17 Asia/Ho_Chi_Minh. Revision before commit: `ea19dc3` (branch `chore/s4-20-workspace-admin-boundaries`, `origin/main` merged in). Environment: local PostgreSQL 17 Docker on `127.0.0.1:55440`, pytest through the real FastAPI app and `mentora_pa3_test`.

## Added coverage
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

`backend/tests/test_access_boundaries.py` covers:

- Outsider read/write/consent/complete/revision attempts return 404 and leave the workspace at version 1 with one stored version.
- Direct RLS reads return no workspace or version rows for an outsider and the expected rows for a participant.
- A stale save returns 409 and preserves the latest notes; the next valid save creates version 2.
- Cancellation returns 409 for read/reopen/save, preserves the saved notes row, and keeps the private history.
- Demo roles are seeded server-side: `learner-tri`, `learner-minh`, `mentor-hao` and the explicit `admin-demo`; a learner cannot self-select `admin`.
- A learner and a mentor are both denied `/api/admin/credentials` and the credential decision route with `403 admin_required`.

## Commands and actual results
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

```bash
cd backend && uv run ruff check tests/test_access_boundaries.py
cd backend && uv run ruff format --check tests/test_access_boundaries.py
cd backend && uv run pytest -q tests/test_access_boundaries.py
cd backend && uv run pytest -q
cd backend && uv run ruff check . && uv run ruff format --check .
```

- Targeted run: `7 passed, 1 warning in 3.58s`.
- Full backend suite: `136 passed, 1 warning in 58.08s`.
- Ruff check: `All checks passed!`; format check: `58 files already formatted`.

## Administrator boundary
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

`admin-demo` is the only administrator account and is seeded by the server. `test_administrator_role_is_seeded_not_self_selected` proves the learner session stays `learner` and that an extra `role` field is rejected with `422`. `test_non_admin_cannot_call_admin_routes` proves both the queue (`GET`) and decision (`POST`) routes return `403 admin_required` for a learner and a mentor. No skip remains.

## Remaining gates
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

Human PR approval by a different teammate is required. SCRUM-72 remains in review until that approval.
