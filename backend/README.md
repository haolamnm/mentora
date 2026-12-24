# Mentora backend

FastAPI + psycopg 3 + PostgreSQL 17. Python version pinned in `.python-version` (uv installs it).
Run and verify commands live in the root [AGENTS.md](../AGENTS.md).

## Layers and patterns

```
HTTP request
  └─ features/<fg>/api.py        Client–Server boundary: parse (Pydantic), current_user, call service
       └─ features/<fg>/service.py   Service Layer: one method per use-case step
            │                        authorization · lock order · transaction · act_as (RLS)
            ├─ features/<fg>/repository.py   Repository: parameterized SQL on the caller's conn
            ├─ features/learning/matching.py Strategy: swappable ranking
            └─ ai/adapter.py                 Adapter: external Gemini REST behind a Protocol
                 └─ PostgreSQL (constraints + row-level security)
```

| Rule | Why |
|---|---|
| Routes contain no SQL or business rules | One place per rule; routes stay trivial to read |
| Services own the transaction (`with self.db() as conn:`) and pass `conn` to repositories | A use case commits or rolls back as a whole (e.g. booking + workspace) |
| Repositories never commit, authorize, or raise HTTP errors | Reusable inside any transaction; testable via services |
| `act_as(conn, user_id)` before touching private rows | RLS (`mentora_app` role) is the second line of defence after service checks |
| Lock order is slot → booking → workspace | Prevents deadlocks between confirm/cancel/learning operations |
| Outsiders get 404; wrong role gets 403 | Don't reveal that a private resource exists |
| Errors: `core.errors.fail(status, code, message)` | Stable `detail.code` for the frontend, readable `message` for users |

### Worked example: confirming a booking (UC-03)

`POST /api/bookings` → `booking/api.py: confirm` → `BookingService.confirm_booking`:
1. `require_role(user, "learner")`
2. `BookingRepository.lock_slot` (row lock, database time) → validate the caller's live hold
3. `act_as` → `insert_booking` (RLS `WITH CHECK`) → `RESET ROLE` → `release_hold`
4. `LearningRepository.ensure_workspace`, which runs in **the same transaction**, so a confirmed booking always has exactly one workspace
5. leaving the `with` block commits everything together

## Package map

| Path | Contents |
|---|---|
| `mentora/main.py` | App, origin middleware, `/api/health`, service singletons (`main.booking`, `main.learning`), router wiring, `initialize()` = migrate + demo seed |
| `mentora/core/config.py` | `settings` (env: `DATABASE_URL`, `MENTORA_DEMO_AUTH`, `MENTORA_ORIGIN`) |
| `mentora/core/db.py` | `db()`, `act_as()`, `participant_db()`, `migrate()` |
| `mentora/core/security.py` | `current_user` dependency, `require_role`, session token hashing |
| `mentora/features/auth/` | Demo sign-in (explicit opt-in). Real auth (SCRUM-57) replaces these routes; keep `current_user` as the single identity dependency |
| `mentora/features/booking/` | FG3 / UC-03 availability, holds, confirmation, cancellation, ICS; enforces accepted connections |
| `mentora/features/connections/` | FG2: learner requests, mentor accept/decline, remove; the booking gate's source of truth |
| `mentora/features/learning/` | FG2/4/5: discovery + stored profile details, workspace notes/whiteboard versions, consent, AI revision assets |
| `mentora/ai/adapter.py` | `RevisionProvider` Protocol, `GeminiProvider`, `configured_provider()` (needs `MENTORA_AI_PROVIDER=gemini`) |
| `migrations/` | `001_baseline.sql` (PA3), then additive `NNN_*.sql`; FG2 additions are `010`–`012`, the study feed is `013`, account suspension is `014`, open-time totals for search are `015` |

## Adding a functional group

Follow the `mentora-feature` skill (`.agents/skills/mentora-feature/SKILL.md`). In short: create `migrations/NNN_<fg>.sql`, add `features/<fg>/{models,repository,service,api}.py`, wire the service and router in `main.py`, add `tests/test_<fg>.py`, add `frontend/src/lib/<fg>-api.ts`, and update the architecture doc's component table.

## Tests

| Folder | What | Runs |
|---|---|---|
| `tests/test_*.py` | HTTP and service tests on a real disposable PostgreSQL DB (`mentora_pa3_test`) | `uv run pytest -q` (default, CI) |
| `tests/conftest.py` · `helpers.py` · `fakes.py` | `client` fixture (fresh migrated DB) · `login`/`book` helpers · deterministic AI provider | imported by tests |
| `tests/e2e/` | Playwright browser journeys + an isolated rehearsal server | manually (see `mentora-verify` skill) |
| `tests/campaign/` | System test cases and non-functional tests of PA5; results in `docs/test/evidence/PA5/` | `run.py`, `quality.py` |
| `tests/live/` | One real Gemini call | manually, **with human approval only** |

Swap collaborators in tests through the composition root, e.g. `main.learning.provider_factory = lambda: TestProvider()`.

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| `DATABASE_URL` | `postgresql://postgres@127.0.0.1:55440/mentora_s4` | App database (compose) |
| `MENTORA_DEMO_AUTH` | `0` | `1` enables demo accounts and seed data (`dev.py` sets it) |
| `MENTORA_DB_POOL` | `0` | Reuse this many connections in a long-running server (`dev.py` sets 10). Leave 0 on Vercel |
| `MENTORA_ORIGIN` | `http://127.0.0.1:3039` | Allowed browser origin for writes |
| `MENTORA_TEST_DATABASE_URL` | `…:55440/mentora_pa3_test` | Test DB (name is enforced) |
| `MENTORA_AI_PROVIDER`, `MENTORA_GEMINI_API_KEY`, `MENTORA_AI_MODEL`, … | unset → AI unavailable | See `.env.example`; put real values in ignored `backend/.env` |
