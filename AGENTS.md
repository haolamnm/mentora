# AGENTS.md: how to work in Mentora

This is the single guide for **every contributor, human or AI** (Claude Code, Codex, Copilot, Cursor). `CLAUDE.md` imports it. Keep it short and true. If you change how the repo works, update this file in the same PR.

Mentora is a peer-mentoring web app (CSC13002 Intro to SE, Group 09). It has a **Client–Server** architecture: a Next.js client (`frontend/`) talks only to a FastAPI server (`backend/`), which owns identity, rules, transactions and PostgreSQL.

## Repository map

```
backend/                 FastAPI + psycopg + PostgreSQL (Python, uv)
  mentora/main.py        composition root: app, middleware, services → routers
  mentora/core/          config · db (connections, RLS act_as, migrate) · security · errors
  mentora/features/<fg>/ one package per functional group: api → service → repository (+ models)
    auth/  booking/  learning/      ← add resources/, reviews/, progress/, admin/ the same way
  mentora/ai/            AI provider Adapter (Gemini), server-only
  migrations/NNN_*.sql   idempotent SQL applied in order at startup and in tests
  tests/                 pytest (default) · e2e/ Playwright · live/ paid-provider smoke (opt-in)
frontend/                Next.js + TypeScript (bun). src/app/<route>, src/lib/<feature>-api.ts, src/lib/api.ts
specs/                   Spec Kit: constitution.md + NNN-feature/{spec,plan,tasks}.md
.specify/                Spec Kit templates/scripts (don't hand-edit)
.agents/skills/          Agent skills (shared). setup.py links .claude/skills → here
docs/                    Course deliverables (requirements, design, management, tests)
scripts/                 setup.py, dev.py (cross-platform) · doc/packaging tools
.github/                 CI, PR template, Dependabot
```

Database: **Supabase only** (PostgreSQL over the session pooler). There is no local
Postgres, Docker compose file or test database on a developer machine. Hosting
details: [`docs/deployment.md`](docs/deployment.md).

Deeper backend guide: [`backend/README.md`](backend/README.md). Architecture (graded, must match code): [`docs/analysis-and-design/software_architecture_document.md`](docs/analysis-and-design/software_architecture_document.md).

## Setup (Windows, macOS, Linux/Fedora)

| Tool | Windows | macOS | Fedora |
|---|---|---|---|
| git | `winget install Git.Git` | `xcode-select --install` | `sudo dnf install git` |
| uv (Python) | `winget install astral-sh.uv` | `brew install uv` | `curl -LsSf https://astral.sh/uv/install.sh \| sh` |
| bun | `winget install Oven-sh.Bun` | `brew install oven-sh/bun/bun` | `curl -fsSL https://bun.sh/install \| bash` |

You don't need to install Python yourself, because uv installs the pinned version (`backend/.python-version`). The database is a Supabase project, reached through its **session pooler**; direct connections are IPv6-only.

1. Copy `backend/.env.example` to `backend/.env` and paste the Supabase session-pooler `DATABASE_URL`.
2. From the repo root, in any shell (PowerShell, zsh or bash):

```bash
uv run --project backend python scripts/setup.py            # deps + skills link
uv run --project backend python scripts/dev.py --reload     # API :8039 + web :3039, hot reload
```

Open http://127.0.0.1:3039/learn and pick a demo account (`learner-tri`, `learner-minh`, `mentor-hao`). The API docs are at http://127.0.0.1:8039/docs. Run `dev.py` without `--reload` for a production build, which is what you want for demos and screenshots. Ctrl-C stops the servers.

## Verify (the same checks CI runs)

```bash
cd backend  && uv run ruff check . && uv run ruff format --check . && uv run pytest -q
cd frontend && bun run lint && bun run build
```

Tests need `MENTORA_TEST_DATABASE_URL`, pointing at a **separate disposable** Supabase database whose name ends in `_test` (for example `mentora_pa3_test`); they create and reset only that database. Never point it at the Supabase app database. CI reads the same value from the `MENTORA_TEST_DATABASE_URL` repository secret and serializes backend jobs so runs do not truncate each other. Never run `backend/tests/live/` without explicit human approval, because it calls the paid Gemini API.

## How we build (patterns)

- **Client–Server.** The browser is untrusted. Identity comes from the session cookie (`core/security.current_user`), never from request bodies. Authorization happens in services. Outsiders get **404**, not 403, so existence doesn't leak.
- **Routes (`api.py`)** are thin: parse the request, then `Depends(current_user)`, then call one service method.
- **Service Layer (`service.py`)** has one public method per use-case step (`confirm_booking`, `publish_slot`). It owns authorization, lock order, transaction scope (`with self.db() as conn`) and `act_as(conn, user_id)` for RLS. Errors use `core.errors.fail(status, code, message)`.
- **Repository (`repository.py`)** holds parameterized SQL on the caller's connection. It never commits, raises HTTP errors or makes auth decisions.
- **Strategy / Adapter** are used only for real alternatives (`matching.py`) or external systems (`ai/adapter.py`).
- **Migrations** go in a new `backend/migrations/NNN_name.sql`, idempotent (`IF NOT EXISTS`). Never edit a merged migration. Put constraints and RLS in the database.
- **Frontend** calls go through `api()` in `src/lib/api.ts`, with per-feature types in `src/lib/<feature>-api.ts`. Show the server's error `message`.

The step-by-step recipe is the `mentora-feature` skill.

## Workflow (ticket → merged)

1. Pick your Jira ticket (`SCRUM-xx`, see `docs/management/sprint4/`). Branch: `feat|fix|docs|chore|test/scrum-xx-short-desc`.
2. Spec first: `specs/NNN-feature/spec.md` → `plan.md` → `tasks.md` (Spec Kit skills `speckit-specify`, `speckit-plan`, `speckit-tasks`). Tick `tasks.md` as you go.
3. Implement test-first (`tdd`), in small verifiable steps. Commit with Conventional Commits (`commit` skill).
4. Prove it works in the real app (`mentora-verify`). For risky changes, run `blast-radius`.
5. Open a PR with `ship-pr`. Fill in the template with real command output. CI must be green.
6. **Self-merge is allowed by the team decision (2026-11-16).** Run `two-axis-review` with an AI agent, post the findings on the PR, and merge your own PR when `backend` and `frontend` are green. Human review is still welcome for risky changes, and the reviewer rotation in `docs/management/sprint4/README.md` remains advisory. Disclose AI assistance in the PR.

## Skills (`.agents/skills/`)

| Skill | Use it to |
|---|---|
| `mentora-feature` | add or extend a functional group end to end |
| `mentora-verify` | launch the stack and prove behavior with curl or Playwright |
| `tdd` · `diagnosing-bugs` | write tests first; debug with a red-capable reproduction |
| `blast-radius` · `two-axis-review` | check what a change breaks; review against standards and the spec |
| `commit` · `ship-pr` · `handoff` | commit, open the PR, hand work to another person or agent |
| `speckit-*` | Spec Kit: specify, clarify, plan, tasks, analyze, implement, checklist |
| `redesign-existing-projects` | upgrade an existing app screen to the design system without breaking it (most UI work) |
| `minimalist-ui` | visual style for app screens: flat, typographic, calm (matches `docs/analysis-and-design/ui_design.md`) |
| `design-taste-frontend` | art direction for public pages (landing, marketing), not app screens |

## Principles for agents

These are adapted from pstack (MIT, see `.agents/skills/THIRD_PARTY_NOTICES.md`).

- **Prove it works.** Check the real artifact: run the test, hit the endpoint, read the row. "It compiles" proves nothing. Never report a check you didn't run, and report failing checks as failing.
- **Fix root causes.** Find the first place the system went wrong. A guard is only a fix if the state it handles is legitimate.
- **Validate at boundaries.** Pydantic models and routes validate input. Inside the system, trust the types.
- **Test behavior, not implementation.** Test through HTTP or service seams against the real test DB. Fake only external systems.
- **Small verifiable steps.** Keep each change green before starting the next, and keep diffs focused on the ticket.

## Don'ts

- Don't commit secrets. `backend/.env` is ignored, so copy from `backend/.env.example`.
- Don't point tests or scripts at the Supabase app database; use a disposable `*_test` database.
- Don't add a local Postgres/Docker compose file back; the database is Supabase only.
- Don't rewrite historical course records (`docs/pa1`–`pa3-submission`, weekly reports, git logs), because they are dated evidence.
- Don't push to `main`, force-push shared branches, or merge without approval.
