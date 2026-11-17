# S4-30 evidence: resource ownership and file validation (blocked)
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

Date: 2026-11-17 Asia/Ho_Chi_Minh. Revision before commit: `ea19dc3` (branch `chore/s4-30-resource-validation`, `origin/main` merged in).

## Status: BLOCKED
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

The current source still exposes no resource API or resource schema: `backend/mentora/features/resources/` contains only the course-resource storage adapter (`storage.py`), `backend/migrations/` has no resource table, and `/openapi.json` exposes no upload/download/delete route. S4-30 depends on S4-26 (Minh: upload/download API) and S4-27 (Dat: resources/reviews/moderation migration). The adapter is covered separately by `backend/tests/test_resource_storage.py`; it does not satisfy ownership or download cases.

This is an implementation dependency, not an environment failure. No prototype, local-state screen or invented endpoint is accepted as evidence.

## Blocked scaffolding
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

`backend/tests/test_resources.py` contains the required cases and is skipped with one explicit reason:

```text
Blocked by S4-26/S4-27: no resource API, schema or storage boundary exists
```

Cases prepared:

1. Mentor upload and learner download round trip with identical bytes.
2. Learner upload forbidden with no row/file created.
3. Outsider private-resource download denied with no metadata leak.
4. Oversize/disallowed upload rejected with no usable orphan.
5. Path-traversal filename rejected or sanitized inside the storage root.
6. Missing resource returns 404.
7. Owner delete removes row and bytes; non-owner delete denied.

## Contract needed from the dependency owners
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

- Exact upload/list/download/delete paths and multipart field names.
- Allowed content types and size limit.
- Storage root/object-store boundary and how stored bytes are verified.
- Sharing rule for learner reads and the response for an outsider.
- Delete semantics for a resource linked to a report or catalogue entry.
- Row/table names for stored-state assertions and cleanup fixtures.

## Commands and actual results
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

```bash
cd backend && uv run ruff check tests/test_resources.py
cd backend && uv run ruff format --check tests/test_resources.py
cd backend && uv run pytest -q tests/test_resources.py
cd backend && uv run pytest -q
cd backend && uv run ruff check . && uv run ruff format --check .
```

- Targeted run: `7 skipped, 1 warning in 0.02s`.
- Full backend suite: `129 passed, 7 skipped, 1 warning in 54.10s`.
- Ruff check: `All checks passed!`; format check: `58 files already formatted`.

## Next action
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

Escalate in SCRUM-82 to Minh (S4-26) and Dat (S4-27) with this failing/blocked scenario, the required contract above and the retest request. Enable the module and record real bytes/rows after the dependency lands. SCRUM-82 remains Blocked; human PR approval is still required.
