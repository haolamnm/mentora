---
name: mentora-feature
description: Add or extend a Mentora backend feature (functional group / use case) end to end — migration, repository, service, API route, tests, frontend API module — following the project's Client–Server, Service Layer and Repository patterns. Use when implementing a SCRUM ticket, adding an endpoint or table, or starting a new functional group (auth, resources, reviews, progress, admin…).
---

# Build a Mentora feature

Read `AGENTS.md` and `backend/README.md` first. The worked examples are
`backend/mentora/features/booking/` (small) and `features/learning/` (larger).

## 0. Pin the target
- Ticket `SCRUM-xx`, use case `UC-xx`, functional group `FGx` (see `docs/management/sprint4/plan.json`).
- Spec: `specs/NNN-<feature>/spec.md`. If missing, run the Spec Kit flow
  (`speckit-specify` → `speckit-plan` → `speckit-tasks`) before code. Keep `tasks.md` checkboxes current.
- Check what already exists: `grep -rn "<table or route>" backend/ frontend/src`. Extend, don't duplicate.

## 1. Data — `backend/migrations/NNN_<name>.sql`
- New file, next number. Never edit a merged migration.
- Must be **idempotent** (it re-runs at every startup and in tests): `CREATE TABLE IF NOT EXISTS`,
  `ADD COLUMN IF NOT EXISTS`, `DO $$ … IF NOT EXISTS … $$`, `CREATE OR REPLACE`.
- Constraints in the DB (FK, UNIQUE, CHECK, exclusion). Private rows get RLS policies keyed on
  `current_setting('mentora.user_id')` and `GRANT … TO mentora_app` (copy from `002_learning.sql`).

## 2. Layers — `backend/mentora/features/<feature>/`
| File | Pattern | Rule |
|---|---|---|
| `models.py` | DTOs | Pydantic request/response models; validation of client input lives here |
| `repository.py` | Repository | SQL only, on the caller's `conn`. No commit, no HTTP errors, no auth decisions. Parameterized SQL (`%s`), never f-strings with input |
| `service.py` | Service Layer | One public method per use-case step (`confirm_booking`, `publish_slot`). Owns authorization, lock order, transaction scope (`with self.db() as conn:`), `act_as(conn, user_id)` for RLS. Raise errors via `mentora.core.errors.fail(status, code, message)` |
| `api.py` | Client–Server boundary | Thin: parse → `Depends(current_user)` → call one service method → return. No SQL, no business rules |
| optional `strategy.py` / `ai/` adapter | Strategy / Adapter | Only when there are real alternative implementations or an external system |

Wire it in `backend/mentora/main.py`: construct the service with `db`, `app.include_router(...)`.
Cross-feature calls go service→repository of the other feature, inside the same transaction
(see booking `confirm_booking` → `LearningRepository.ensure_workspace`).

## 3. Tests — `backend/tests/test_<feature>.py`
- Use fixtures `client` (fresh migrated DB) and helpers `login`, `book` from `helpers.py`.
- Test through HTTP (`client.post(...)`) — the public seam. Cover: happy path, wrong role (403),
  outsider (404 — don't leak existence), invalid input (422), state conflicts (409), persistence
  across a new `TestClient`. For RLS, query via `participant_db({"id": ...})`.
- Fake only external systems (`tests/fakes.py`). Use the `tdd` skill for the loop.

## 4. Frontend — `frontend/src/lib/<feature>-api.ts` + `src/app/<route>/page.tsx`
- Types mirror the Pydantic response models; calls go through `api()` from `@/lib/api`.
- Show the backend `message` on error; never trust client-side role/ownership.

## 5. Done means
- `cd backend && uv run ruff check . && uv run ruff format --check . && uv run pytest -q` green.
- `cd frontend && bun run lint && bun run build` green.
- UI flows exercised with the `mentora-verify` skill when there is a screen.
- Architecture doc table updated if you added a component (`docs/analysis-and-design/software_architecture_document.md` §4–5) — PA4 grades doc/code consistency.
- Then `ship-pr`.
