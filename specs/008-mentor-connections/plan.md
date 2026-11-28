# Implementation plan: mentor connections before booking (SCRUM-107)
Performed: Antigravity assisting Tri Le. Reviewed: human peer review pending (Nguyen Minh Duc). Edited: Tri Le.

## Scope and ticket
Performed: Antigravity assisting Tri Le. Reviewed: human peer review pending (Nguyen Minh Duc). Edited: Tri Le.

Implements **SCRUM-107** (UC-03, FG3) end-to-end across PostgreSQL, FastAPI, Next.js, pytest, and Playwright E2E, replacing the UI-only browser `Sample` fallback from T1–T8 with real persistence and server-side booking enforcement (T9 in [tasks.md](tasks.md)).

## Architecture and layering
Performed: Antigravity assisting Tri Le. Reviewed: human peer review pending (Nguyen Minh Duc). Edited: Tri Le.

| Layer | Files | Responsibility |
| --- | --- | --- |
| Database / Migration | `backend/migrations/010_connections.sql` | Idempotent `connections` table, `CHECK` constraints, `connections_live_pair` unique index, `mentora_app` RLS policies, `SECURITY DEFINER` `connection_party_name(uid)`. |
| API Router | `backend/mentora/features/connections/api.py`, `backend/mentora/main.py` | Thin FastAPI routes (`GET/POST /api/connections`, `POST /{id}/accept`, `POST /{id}/decline`, `DELETE /{id}`), UUID path/body validation, `Depends(current_user)`. |
| Service Layer | `backend/mentora/features/connections/service.py`, `backend/mentora/features/booking/service.py` | Role/ownership checks, `404` non-existence leak, `pg_advisory_xact_lock` pair serialization, `act_as(conn, user_id)` before RLS writes, transactional booking gate (`hold_slot`, `confirm_booking`). |
| Repository | `backend/mentora/features/connections/repository.py`, `backend/mentora/features/booking/repository.py` | Parameterized SQL on caller's connection; `slots_for` filters learner view by `accepted` connections or `held_by_you`; never commits or makes auth decisions. |
| Frontend Client | `frontend/src/lib/connection-api.ts`, `frontend/src/lib/use-connections.ts`, `frontend/src/components/discovery/RequestsPile.tsx`, `frontend/src/app/booking/page.tsx` | Same-origin `api()` calls only (zero `localStorage` fallback), hides `Withdraw/Remove` on `declined` rows, reloads connections + slots on booking error. |

## Security, RLS and concurrency
Performed: Antigravity assisting Tri Le. Reviewed: human peer review pending (Nguyen Minh Duc). Edited: Tri Le.

- **Participant RLS:** `connections` enables RLS for `mentora_app`. Rows are readable only when `learner_id` or `mentor_id` matches `mentora.user_id`.
- **`users_read` RLS compatibility:** Because Supabase production `users_read` hides learner rows and unpublished mentor rows from peers, `ConnectionRepository` resolves `learner` and `mentor` names via `SECURITY DEFINER` `connection_party_name(uid)` inside authorized queries instead of inner-joining `users`. Outsiders still see zero rows.
- **Row lock & `act_as` ordering:** `respond_connection` and `delete_connection` lock the connection row first (`SELECT ... FOR UPDATE`), verify caller participation, role, and state in the service layer (returning `404` / `409` cleanly), and then invoke `act_as(conn, user_id)` before `UPDATE` or `DELETE` under RLS.
- **Concurrency & race protection:** `request_connection` acquires a transaction-scoped `pg_advisory_xact_lock` on `(learner_id, mentor_id)` and retries on `UniqueViolation`, guaranteeing one live row per pair even under concurrent requests.
- **Booking gate:** `hold_slot` and `confirm_booking` verify an `accepted` connection before checking slot availability so unconnected learners always receive `404` without leaking hold or booking state. Removing a connection leaves confirmed bookings untouched while blocking unconfirmed holds and future holds.

## Verification and tests
Performed: Antigravity assisting Tri Le. Reviewed: human peer review pending (Nguyen Minh Duc). Edited: Tri Le.

- **Backend pytest (`backend/tests/test_connections.py`, `backend/tests/test_prod_schema_compat.py`):** Tests full API contract, role/outsider `404` & `403`, decline/reopen replacement, booking gate (`GET /api/slots`, hold, confirm), post-delete persistence of confirmed bookings, production `users_read` RLS compatibility, and concurrent requests (`196 passed`).
- **Playwright E2E (`backend/tests/e2e/browser_connections.py`, `browser_complete_journey.py`, `browser_booking_flow.py`, `browser_discovery_booking.py`):** Real Chromium + FastAPI + Next.js + PostgreSQL journeys covering all FG1–FG9 interactions and `390px` mobile checks (`10/10` suites PASS).
- **Formal model check:** Lean `4.36.0` specification (`ALL_FG_LEAN_OK`, 0 errors, 0 `sorry`s) verifying booking-gate soundness, RLS non-interference, and `connection_party_name` preservation.

## Rollout and coordination note
Performed: Antigravity assisting Tri Le. Reviewed: human peer review pending (Nguyen Minh Duc). Edited: Tri Le.

Open PR #121 (`feat/fg2-no-mock`) also implements mentor connections using migration `012_connections.sql` alongside `010_mentor_profile_details.sql` and `011_mentor_track_record.sql`. Before merging both PR #119 and PR #121 to `main`, migration numbering (`010`–`013`) and the `connections` implementation must be reconciled so `schema_migrations` stays conflict-free with Supabase.
