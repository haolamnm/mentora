# Tasks: workspace version history and polling (SCRUM-67)
Performed: Nguyen Minh Duc (AI-assisted) | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

| Task | Implementation / evidence |
| --- | --- |
| Review | Existing snapshot/save path checked against S4-15 acceptance: serialized version allocation, `(workspace_id, version)` PK, booking → workspace lock order, outsider 404, cancelled 409. No defect; two hardening notes documented |
| Contracts | `WorkspaceVersion`, `WorkspaceHistory`, `WorkspaceSync` |
| Repository | `versions()` — newest first, `notes_length`, guarded stroke count, no note bodies |
| Service | `history()` and `sync()` reuse `authorized()` for one authorization rule |
| Routes | `GET /api/workspaces/{id}/versions`, `GET /api/workspaces/{id}/sync?since_version=` |
| Tests | `backend/tests/test_workspace_sync.py` — 6 cases (timeline, cross-participant polling, completion reporting, outsider/unknown 404, cancelled 409, cursor validation) |
| Docs | `specs/006-workspace-sync/{spec,plan,tasks}.md`, workspace section of `docs/pa4-implementation/api-contracts.md` |
| Whiteboard v2 | `learning/models.py` element union, legacy stroke normalizer, 200-element/20k-point bounds; `/study-room` toolbar and `/post-session` renderer |
| Whiteboard evidence | `backend/tests/test_whiteboard.py`; `browser_learning.py`; tool/selection/eraser/zoom Playwright rehearsal |

Next owner: S4-23 (asynchronous collaboration) consumes `/sync` for its polling loop; S4-25 (SCRUM-77) decides whether the board gets its own save path, which would add a second versioned stream rather than changing this one.

## PA5 (2026-12-24)

- [x] P5-1 40 simultaneous saves with the largest notes (NT-05)
- [x] P5-2 Alternative flows of UC-04 executed as system tests
