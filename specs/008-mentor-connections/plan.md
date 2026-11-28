# Implementation Plan: Mentor connections before booking (FG2/FG3, SCRUM-107)
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

**Branch**: `feat/scrum-107-connections-gate` | **Date**: 2026-11-28 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/008-mentor-connections/spec.md`; API contract [contracts/connections-api.md](contracts/connections-api.md)

> Written on 2026-11-28 after implementation. Before that, the folder held only the spec, tasks and contract v1 (merged 2026-11-18, PR #106), which served as the design input for PR #119.

## Summary

Learners ask published mentors to connect, and mentors accept or decline. A new `connections` table with row-level security stores the requests. The booking service checks for an accepted connection inside the same transaction that locks the slot, so the browser gate and the server gate always agree.

## Technical Context

**Language/Version**: Python 3.14, TypeScript (Next.js 16.4.6, React 19.3.0)

**Primary Dependencies**: FastAPI, Pydantic, psycopg 3

**Storage**: PostgreSQL table `connections` (`backend/migrations/010_connections.sql`). `012_connections_reconcile.sql` removes the duplicate policies an earlier branch had applied to the hosted database.

**Testing**: `backend/tests/test_connections.py` (API, concurrency, RLS, booking gate); `backend/tests/test_prod_schema_compat.py` (hosted-schema reconcile); `backend/tests/e2e/browser_connections.py`

**Target Platform**: Web; API on Vercel, database on Supabase

**Project Type**: Web application

**Performance Goals**: Not measured; one indexed lookup per gate check (`connections_live_pair`)

**Constraints**: Outsiders get 404, never 403; identity comes from the session cookie

**Scale/Scope**: At most one live request per learner–mentor pair

## Constitution Check

| Rule (`specs/constitution.md`) | Result |
| --- | --- |
| Rule 1.1: the human mentor directs learning | Pass. The mentor decides whom to accept. |
| Rule 5.1: private records under RLS | Pass. The policies limit each row to its learner and mentor. |
| Section 3 stack (Cloudflare) | Same recorded deviation as `001-session-booking/plan.md`: deployed on Vercel and Supabase |

## Project Structure

### Documentation (this feature)

```text
specs/008-mentor-connections/
├── spec.md
├── plan.md
├── tasks.md
└── contracts/connections-api.md
```

### Source Code (repository root)

```text
backend/
├── migrations/010_connections.sql, 012_connections_reconcile.sql
├── mentora/features/connections/   # api.py, models.py, service.py, repository.py
├── mentora/features/booking/       # service.py calls ConnectionRepository.is_accepted
└── tests/test_connections.py, e2e/browser_connections.py
frontend/src/
├── app/connections/page.tsx        # mentor inbox, learner overview
├── components/connections/ConnectAction.tsx
├── components/discovery/RequestsPile.tsx
└── lib/connection-api.ts, lib/use-connections.ts
```

**Structure Decision**: A new feature package `features/connections/` following `api → service → repository`. Booking imports only the repository's `is_accepted` read.

## Design decisions

- **Pair lock and partial unique index.** `lock_pair` serialises concurrent requests for a pair, and the unique index on live rows is the database backstop. A unique violation is retried once as "return the existing row".
- **Decline then re-ask** deletes the declined row and inserts a new pending one, so the live-pair index stays simple.
- **Gate placement**: hold and confirm check the connection after locking the slot, which closes the race with a removal.
