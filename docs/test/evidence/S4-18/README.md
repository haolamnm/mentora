# S4-18 / SCRUM-70 — Booking database concurrency evidence

Owner: Dat Nguyen · Reviewer: Van Phu Duc (pending review) · Edited by: Dat Nguyen

Checked: 2026-11-18. This record uses existing booking tests and implementation only; no `.py` source was changed.

## Existing invariants

- `backend/migrations/001_baseline.sql` has a partial unique index allowing at most one confirmed booking per slot, an exclusion constraint preventing overlapping mentor slots, positive slot duration check and participant foreign keys.
- Booking service locks slot rows, uses database time for holds and releases the slot hold when a booking is cancelled.
- `backend/mentora/features/booking/models.py` rejects timestamps without timezone information; calendar output is normalized to UTC.

## Existing test coverage

`backend/tests/test_auth_booking_regression.py` covers independent-connection hold and confirmation races, expired-hold rejection/reclaim, cancellation retaining booking state while releasing the slot, and overlapping versus adjacent slot publication.

Command run from `backend/`:

```powershell
uv run pytest -q tests/test_auth_booking_regression.py
```

Result: **12 passed**, 1 Starlette/httpx deprecation warning, 10.33s. The two race tests assert one winner and verify two independent database connections.

## Acceptance gaps

- Hold/confirmation concurrency, expiry/reclaim and cancellation/reopen are covered by existing cases.
- Test inputs use timezone-aware timestamps, but no dedicated test compares equivalent instants with different UTC offsets or exercises DST transitions.
- No reschedule endpoint or reschedule test exists in the current booking API; rescheduling is not claimed as implemented.
- Reviewer and Jira evidence update remain pending. No commit or push was made.
