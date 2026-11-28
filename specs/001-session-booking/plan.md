# Implementation Plan: Session booking and availability (FG3, UC-03)
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

**Branch**: `001-session-booking` | **Date**: 2026-11-14, revised 2026-11-28 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/001-session-booking/spec.md`

> Retro-specified on 2026-11-28 to describe the merged implementation in template form; the original 2026-11-14 plan is in Git history.

## Summary

Mentors publish open times, and connected learners hold one for 10 minutes and confirm it with a topic. The server owns every rule. PostgreSQL row locks and a unique partial index stop double booking, an exclusion constraint stops overlapping mentor times, and row-level security keeps bookings private to their two participants. Confirming a booking also creates its study workspace in the same transaction.

## Technical Context

**Language/Version**: Python 3.14 (backend, `backend/.python-version`), TypeScript with Next.js 16.4.6 and React 19.3.0 (frontend)

**Primary Dependencies**: FastAPI, Pydantic, psycopg 3; Next.js App Router

**Storage**: PostgreSQL 17 (local Docker, `compose.yaml`) and hosted Supabase PostgreSQL in production; tables `slots` and `bookings` from `backend/migrations/001_baseline.sql`

**Testing**: pytest against the disposable `mentora_pa3_test` database (`backend/tests/test_booking.py`, `test_auth_booking_regression.py`, `test_connections.py`); Playwright browser rehearsals (`backend/tests/e2e/browser_booking_flow.py`, `browser_discovery_booking.py`)

**Target Platform**: Web browser; API on Vercel serverless functions (`docs/deployment.md`)

**Project Type**: Web application (frontend + backend)

**Performance Goals**: Not measured for this feature; correctness under concurrency is the goal (SC-001)

**Constraints**: Holds expire by database time, never browser time; identity only from the session cookie

**Scale/Scope**: One booking per slot; slots of 30–120 minutes

## Constitution Check

| Rule (`specs/constitution.md`) | Result |
| --- | --- |
| Rule 1.1: the human mentor is the instructional authority | Pass. Booking connects a learner to a human mentor, and no AI is involved. |
| Rule 5.1: booking records protected by PostgreSQL RLS | Pass. Policy `booking_participants` limits rows to the learner and the mentor, and outsiders get 404. |
| Rule 5.3 and section 3: Cloudflare hosting, zero cost | Deviation. The deployed stack is Vercel and Supabase on free tiers (`docs/deployment.md`). Changing the constitution needs a unanimous team vote, so the deviation is recorded here and not fixed by editing the constitution. |

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
| --- | --- | --- |
| Hosting differs from constitution section 3 | Vercel runs the Next.js client and the FastAPI functions from one project; Supabase provides PostgreSQL with RLS and Google sign-in | Cloudflare hosting was not set up; Vercel deploys the existing FastAPI service and Next.js client from this repository without code changes |

## Project Structure

### Documentation (this feature)

```text
specs/001-session-booking/
├── spec.md
├── plan.md
└── tasks.md
```

### Source Code (repository root)

```text
backend/
├── migrations/001_baseline.sql            # slots, bookings, exclusion constraint, RLS
├── mentora/features/booking/
│   ├── api.py                             # /api/slots, /api/bookings routes
│   ├── models.py                          # BookingInput, SlotInput validation
│   ├── service.py                         # BookingService: one method per UC-03 step
│   └── repository.py                      # parameterised SQL, row locks
├── mentora/features/connections/repository.py   # is_accepted gate (008)
└── tests/test_booking.py, test_auth_booking_regression.py, e2e/browser_booking_flow.py
frontend/
├── src/app/booking/page.tsx               # open times, hold, brief, confirm, history, cancel
└── src/lib/booking-api.ts                 # typed calls through src/lib/api.ts
```

**Structure Decision**: The web-application layout, using the repository's feature packages (`api → service → repository`) as described in `AGENTS.md`.

## Design decisions

- **Lock order** is always slot, then booking, in confirmation and cancellation, so the two cannot deadlock.
- **Hold** is a column pair on `slots` (`held_by`, `held_until`) rather than its own table. A slot has at most one hold, and the row lock already guards it.
- **Connection gate** (PR #119) is checked inside the same transaction as the slot lock, so a connection removed after a hold blocks the confirmation.
- **Calendar export** is a generated ICS file, so no external calendar account is needed.
