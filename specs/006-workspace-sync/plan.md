# Implementation plan: workspace version history and polling (SCRUM-67)
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

## Layers
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

- `backend/mentora/features/learning/models.py` — `WorkspaceVersion`, `WorkspaceHistory`, `WorkspaceSync`; the snapshot and save contracts are unchanged.
- `backend/mentora/features/learning/repository.py` — `versions()` returns the timeline with `length(notes)` and a guarded `jsonb_array_length` for the stroke count, ordered newest first.
- `backend/mentora/features/learning/service.py` — `history()` and `sync()` both reuse `authorized()`, so participation, cancellation and 404 behaviour are identical to the snapshot read.
- `backend/mentora/features/learning/api.py` — `GET /api/workspaces/{id}/versions`, `GET /api/workspaces/{id}/sync?since_version=N`.
- `backend/tests/test_workspace_sync.py` — 6 cases.
- `docs/pa4-implementation/api-contracts.md` — history, polling and the review note.

No migration: `workspace_versions` already stores what the timeline needs. `002_learning.sql` stays untouched, so SCRUM-60's integrity audit still owns it.

## Decisions
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

- The history omits note bodies. Returning every snapshot's notes would make a timeline call as heavy as N snapshot reads; the editor fetches the one snapshot it opens.
- `changed` is a strict version comparison, never a timestamp heuristic. Completion is reported as `completed_at` in the same reply instead of bumping `current_version`, because a synthetic version would corrupt the revision-asset foreign key (`workspace_versions(workspace_id, version)`).
- `sync` is a separate endpoint rather than a query flag on the snapshot: the polling reply must stay small, and a flag would either widen the snapshot contract or return a differently shaped body from one URL.
- Both new reads call the same `authorized()` helper as the snapshot read, so there is one authorization rule, not three.

## Verification
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

`cd backend && uv run ruff check . && uv run ruff format --check . && uv run pytest -q` → 89 passed against the disposable PostgreSQL database. The reviewed save path keeps its existing tests, including the concurrent-save case where exactly one writer wins.
