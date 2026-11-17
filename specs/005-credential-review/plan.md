# Implementation plan: administrator credential review (SCRUM-68)
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

## Layers
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

- `backend/migrations/005_credential_decisions.sql` — append-only `credential_decisions` (one row per credential), indexes for the mentor history and the unique decision, RLS (read: owner or admin; insert: self as admin), and the `mentor_contact` view that gives the queue a mentor name/email without widening the public profile.
- `backend/mentora/features/admin/models.py` — `QueueItem`/`Queue` and a closed `DecisionInput` (`approved`/`rejected` plus a bounded reason).
- `backend/mentora/features/admin/repository.py` — parameterized SQL for the queue, the pending-only `UPDATE … RETURNING`, the audit insert and the derived status.
- `backend/mentora/features/admin/service.py` — administrator check, one transaction with `act_as`, 404 for an unknown credential, 409 for a repeated decision.
- `backend/mentora/features/admin/api.py` — `GET /api/admin/credentials` and `POST /api/admin/credentials/{id}/decision`; thin, role comes from the session.
- `backend/mentora/features/learning/{models,repository,service,api}.py` — mentor-side `POST`/`GET /api/mentors/me/credentials`.
- `backend/mentora/features/auth/demo.py` — a seeded `admin-demo` administrator so the review flow is demonstrable locally.
- `backend/mentora/main.py` — `AdminService` composition and router wiring.

## Decisions
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

- Submission and decision are separate use cases with separate endpoints. A mentor never sets `status`, `reviewed_by` or `decision_reason`; the insert policy fixes `status='pending'`.
- The state transition is enforced in the `UPDATE … WHERE status='pending'` predicate, so two concurrent reviewers cannot both win; the loser gets 409 instead of an overwrite. The unique index on `credential_decisions.credential_id` is the second line of defence.
- The audit row is written by the administrator policy, with `decided_by = current user`. A decision without an attributable reviewer is not storeable.
- A duplicate pending submission of the same kind returns 409 rather than creating a second open review; `INSERT … ON CONFLICT DO NOTHING RETURNING` keeps that check atomic.
- Rejected evidence may be resubmitted later (the partial unique index covers pending rows only); a decided kind is not permanently blocked.
- `mentor_contact` exists because the administrator legitimately needs contact details that the public profile must not expose. It is a restricted-role view, not a widened response model.

## Verification
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

`cd backend && uv run ruff check . && uv run ruff format --check . && uv run pytest -q` → 83 passed against the disposable PostgreSQL database. `backend/tests/test_admin.py` covers 9 cases: submission and owner read, duplicate conflict, role denial on both sides, input bounds, approval plus audit row, repeat/invalid decisions, closed-set validation and rejection visibility. The RLS self-approval case remains in `backend/tests/test_profiles.py`.
