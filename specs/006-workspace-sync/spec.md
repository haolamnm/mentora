# Feature specification: workspace version history and polling (SCRUM-67)
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

Created 2026-11-15. Sprint 4 lane: SCRUM-67 (S4-15), FG4, UC-04. The workspace snapshot and versioned note save already exist on main (`002_learning.sql`, `features/learning`); this task reviews them against the acceptance cases and adds the two reads a second participant needs.

## Stories and acceptance
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

A learner and a mentor share one workspace per confirmed booking. Either may save notes and whiteboard; a save based on an out-of-date version never overwrites the other participant's work. A participant who is waiting for the other side can ask whether anything changed without downloading notes and board each time, and can browse the saved timeline.

Acceptance, covered by `backend/tests/test_workspace_sync.py` and the existing cases in `backend/tests/test_learning.py`:

- Both participants read persisted notes after a save (existing snapshot test); an outsider and an unknown workspace get 404; a cancelled booking returns 409 on every read path.
- A stale save returns 409 `stale_notes` instead of overwriting; of two concurrent saves exactly one wins and the version advances by one.
- `GET /api/workspaces/{id}/versions` lists snapshots newest first with author, time, note length, legacy stroke count, element count and an `is_current` marker, and does not duplicate note bodies.
- `GET /api/workspaces/{id}/sync?since_version=N` returns `changed: true` after the other participant saves, `false` when the cursor already equals the current version, and reports `completed_at` separately because completion is not a version.
- `since_version` is validated (`>= 0`, integer); a non-numeric or negative cursor is 422.

## Constraints and remaining scope
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

Polling is deliberately a contract, not a transport: no websocket, SSE or long-polling exists in this sprint, so "synchronization" means versioned snapshots plus refresh. The board is saved together with notes, which is why a board edit and a note edit can conflict; separate whiteboard-only saves are S4-25 (SCRUM-77), not this ticket.

The review of the existing implementation found no correctness defect: version allocation is serialized by row locks plus the `(workspace_id, version)` primary key, and the lock order is always booking → workspace, so completion, cancellation and saves cannot deadlock. Two observations are documented rather than changed: reads take the same row locks as writes for a coherent snapshot, which is correct but coarser than necessary at scale, and cancellation is detected through the participant query instead of a stored flag. Changing either is out of focus for a 3-hour review ticket.

## S4-25 whiteboard decision
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

The board is saved in the same versioned snapshot as notes. This sprint does **not** add a separate whiteboard-only save stream: a board edit and a note edit share `expected_version`, and a stale board write gets the same 409 `stale_notes` conflict as a stale note write. The decision is deliberate; it avoids a second version stream and keeps the revision-asset source unambiguous. If a later sprint needs independent board saves, it should add a separate versioned resource rather than silently changing this contract.

The whiteboard schema is v2 (`{version, background, elements}`) with stroke, shape, text and sticky-note elements. Legacy `{strokes:[{points}]}` boards are normalized on read without losing ink. The input limits are enforced by Pydantic and covered by 422 tests: at most 200 elements, 2,000 points per stroke, 20,000 board points in total, bounded text, valid colours and every coordinate in [0, 1]. Zoom/pan/selection are local view state and are deliberately not stored in the board or a version. There is no audio or video capture path in the client or server; a workspace stores notes and vector/shape content only. This is not a simultaneous co-editing claim: collaborators use versioned snapshots, conflict detection and refresh/polling.
