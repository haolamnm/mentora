# Feature specification: workspace version history and polling (SCRUM-67)
Performed: Nguyen Minh Duc (AI-assisted) | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

Created 2026-11-15. Sprint 4 lane: SCRUM-67 (S4-15), FG4, UC-04. The workspace snapshot and versioned note save already exist on main (`002_learning.sql`, `features/learning`); this task reviews them against the acceptance cases and adds the two reads a second participant needs.

## Stories and acceptance

A learner and a mentor share one workspace per confirmed booking. Either may save notes and whiteboard; a save based on an out-of-date version never overwrites the other participant's work. A participant who is waiting for the other side can ask whether anything changed without downloading notes and board each time, and can browse the saved timeline.

Acceptance, covered by `backend/tests/test_workspace_sync.py` and the existing cases in `backend/tests/test_learning.py`:

- Both participants read persisted notes after a save (existing snapshot test); an outsider and an unknown workspace get 404; a cancelled booking returns 409 on every read path.
- A stale save returns 409 `stale_notes` instead of overwriting; of two concurrent saves exactly one wins and the version advances by one.
- `GET /api/workspaces/{id}/versions` lists snapshots newest first with author, time, note length, legacy stroke count, element count and an `is_current` marker, and does not duplicate note bodies.
- `GET /api/workspaces/{id}/sync?since_version=N` returns `changed: true` after the other participant saves, `false` when the cursor already equals the current version, and reports `completed_at` separately because completion is not a version.
- `since_version` is validated (`>= 0`, integer); a non-numeric or negative cursor is 422.

## Constraints and remaining scope

Polling is deliberately a contract, not a transport: no websocket, SSE or long-polling exists in this sprint, so "synchronization" means versioned snapshots plus refresh. The board is saved together with notes, which is why a board edit and a note edit can conflict; separate whiteboard-only saves are S4-25 (SCRUM-77), not this ticket.

The review of the existing implementation found no correctness defect: version allocation is serialized by row locks plus the `(workspace_id, version)` primary key, and the lock order is always booking → workspace, so completion, cancellation and saves cannot deadlock. Two observations are documented rather than changed: reads take the same row locks as writes for a coherent snapshot, which is correct but coarser than necessary at scale, and cancellation is detected through the participant query instead of a stored flag. Changing either is out of focus for a 3-hour review ticket.

## S4-25 whiteboard decision

The board is saved in the same versioned snapshot as notes. This sprint does **not** add a separate whiteboard-only save stream: a board edit and a note edit share `expected_version`, and a stale board write gets the same 409 `stale_notes` conflict as a stale note write. The decision is deliberate; it avoids a second version stream and keeps the revision-asset source unambiguous. If a later sprint needs independent board saves, it should add a separate versioned resource rather than silently changing this contract.

The whiteboard schema is v2 (`{version, background, elements}`) with stroke, shape, text and sticky-note elements. Legacy `{strokes:[{points}]}` boards are normalized on read without losing ink. The input limits are enforced by Pydantic and covered by 422 tests: at most 200 elements, 2,000 points per stroke, 20,000 board points in total, bounded text, valid colours and every coordinate in [0, 1]. Zoom/pan/selection are local view state and are deliberately not stored in the board or a version. There is no audio or video capture path in the client or server; a workspace stores notes and vector/shape content only. This is not a simultaneous co-editing claim: collaborators use versioned snapshots, conflict detection and refresh/polling.

## Detailed specification of the final product

Written on 2026-12-24 from the merged code and the PA5 test cases. The text above is the original specification and is kept as it was, so this part documents the behaviour; it did not guide the first implementation.

### User stories

| ID | Story | Priority |
| --- | --- | --- |
| US1 | A learner and a mentor write and draw in one room, and both see the result. | P1 |
| US2 | A person whose save comes too late keeps their text and decides what to do. | P1 |
| US3 | A person looks back at earlier versions. | P2 |

### Functional requirements

- **FR-001**: A room belongs to one confirmed booking. Only its two people can open it; everyone else gets 404.
- **FR-002**: Notes have up to 12,000 characters. The board has up to 200 elements, 2,000 points per line and 20,000 in total, all inside its edges.
- **FR-003**: Notes and board are saved together as version *n*. A save names the version it started from; if that is not the newest, it answers 409 and stores nothing.
- **FR-004**: The page asks for changes regularly and loads the notes only when the version changed.
- **FR-005**: The history shows version, author, time and size, newest first, without the text.
- **FR-006**: A cancelled booking closes the room; the saved versions stay in the database.

### Edge cases

- Forty saves of the same version at once: one is stored, 39 get 409, and no version is lost.
- A board saved in the first format is read and shown without losing a line.
- One person ends the session while the other types: the text stays on the screen, and the save answers 409.

### Data

Tables: `workspaces`, `workspace_versions` (key: room and version).

### Success criteria

| ID | Criterion | Checked by |
| --- | --- | --- |
| SC-001 | 1 winner among 40 simultaneous saves of the largest notes | NT-05 |
| SC-002 | 0 rooms readable by a third person | TC-04-02 |
| SC-003 | The partner sees a save without reloading | TC-04-07 |

### Acceptance scenarios

These scenarios are the executed system test cases, so they show what the product does now. `scripts/test_docs.py` keeps the table up to date.

#### UC-04

<!-- generated: scenarios UC-04 -->

| Case | Given | When | Then | Run 10 |
| --- | --- | --- | --- | --- |
| TC-04-01 | The learner is in the study room. | 1. Type notes. 2. Draw a line. 3. Save. 4. Reload. | 'Saved as version 1.' and both the notes and the drawing return. | Pass |
| TC-04-02 | A room of two other people. | 1. Read it, its history and its updates. 2. Save notes. 3. End the session. | HTTP 404 "Workspace not found." every time. | Pass |
| TC-04-03 | Both participants loaded an empty room. | 1. The mentor saves. 2. The learner saves an edit of the old version in the page. | The conflict panel appears, the learner's draft is kept, and saving it as the next version keeps both. | Pass |
| TC-04-04 | Both participants edited version 0. | 1. Both save in the same instant. | One save succeeds; the other gets HTTP 409. | Pass |
| TC-04-05 | An open study room. | 1. Save 12,000 characters. 2. Save 12,001. | HTTP 200, then HTTP 422 with version 1 unchanged. | Pass |
| TC-04-06 | An open study room. | 1. Save 200 elements. 2. Save 201. 3. Save one outside the board. | HTTP 200, HTTP 422, HTTP 422. | Pass |
| TC-04-07 | The learner has the room open with no unsaved changes. | 1. The mentor saves notes. 2. Wait. | The new notes appear in the learner's page within 15 seconds. | Pass |
| TC-04-08 | A booking with saved notes. | 1. Cancel the booking. 2. Open the room. | HTTP 409 "The booking was cancelled"; the notes stay in the database. | Pass |

<!-- /generated -->
