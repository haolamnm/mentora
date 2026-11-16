# S4-20 evidence: workspace and administrator boundaries
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

Date: 2026-11-16 Asia/Ho_Chi_Minh. Revision before commit: `81aa8e0` (branch `chore/s4-20-workspace-admin-boundaries`). Environment: local PostgreSQL 17 Docker on `127.0.0.1:55440`, pytest through the real FastAPI app and `mentora_pa3_test`.

## Added coverage
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

`backend/tests/test_access_boundaries.py` covers:

- Outsider read/write/consent/complete/revision attempts return 404 and leave the workspace at version 1 with one stored version.
- Direct RLS reads return no workspace or version rows for an outsider and the expected rows for a participant.
- A stale save returns 409 and preserves the latest notes; the next valid save creates version 2.
- Cancellation returns 409 for read/reopen/save, preserves the saved notes row, and keeps the private history.
- Demo accounts expose only learner and mentor roles.
- A dynamic admin-route guard skips while no `/api/admin` route exists.

## Commands and actual results
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

```bash
cd backend && uv run ruff check tests/test_access_boundaries.py
cd backend && uv run ruff format --check tests/test_access_boundaries.py
cd backend && uv run pytest -q tests/test_access_boundaries.py
cd backend && uv run pytest -q
cd backend && uv run ruff check . && uv run ruff format --check .
```

- Targeted run: `6 passed, 1 skipped, 1 warning in 3.36s`.
- Full backend suite: `54 passed, 1 skipped, 1 warning in 24.32s`.
- Ruff check: `All checks passed!`; format check: `36 files already formatted`.

## Blocked administrator case
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

`test_non_admin_cannot_call_admin_routes` skips with:

```text
Blocked by S4-05/S4-16: no /api/admin credential route or admin role exists
```

Current `users.role` allows only `learner` and `mentor`; there is no administrator fixture or credential-decision endpoint. The test will execute automatically once an `/api/admin` route appears. This is an explicit blocked dependency, not a pass.

## Remaining gates
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

Human PR approval by a different teammate is required. SCRUM-72 remains in review or blocked until the admin dependency lands.
