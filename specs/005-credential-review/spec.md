# Feature specification: administrator credential review (SCRUM-68)
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

Created 2026-11-15. Sprint 4 lane: SCRUM-68 (S4-16), FG1/FG2, UC-10. Builds on the `credentials` table and the derived status view from `004_profiles_credentials.sql` (SCRUM-58), and closes the "decision endpoint remains separate work" gap left there.

## Stories and acceptance
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

A mentor uploads evidence for a claim (degree, certificate, license or experience). An administrator reads the pending queue with that evidence and records one approve or reject decision with a written reason. The mentor sees the outcome and the reason; everyone else only sees the derived badge (`verified`, `pending`, `rejected`, `unverified`). Nobody reviews their own evidence.

Acceptance, covered by `backend/tests/test_admin.py` and the RLS case in `backend/tests/test_profiles.py`:

- A mentor submits evidence and reads only their own rows; `credential_status` becomes `pending` for discovery and the public profile.
- A second pending claim of the same kind is a conflict (409 `credential_pending`), not a second review; a decided kind may be resubmitted.
- Learners and administrators cannot submit credentials (403); a learner or mentor cannot read the queue or decide (403 `admin_required`); anonymous calls are 401.
- Evidence and reason bounds (3–2000 / 3–1000 characters) and the `kind`/`outcome` closed sets are rejected with 422 before storage.
- Approval moves the credential to `approved` and the badge to `verified`; rejection moves it to `rejected` and shows the reason to the mentor only.
- Every decision writes one append-only `credential_decisions` row with `decided_by`, `decided_at` and `reason`; repeating it is 409 `already_decided`, never an overwrite. An unknown id is 404 `credential_not_found`.
- Public reads keep excluding `evidence`, `decision_reason` and reviewer identity; the administrator queue is the only place that returns mentor contact details.

## Constraints and remaining scope
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

Authorization is decided by the session role in the Service Layer; the request body cannot carry a reviewer, role or target mentor. PostgreSQL row-level security repeats that rule: only an `admin` policy may update `credentials`, and `credential_decisions` accepts an insert only when `decided_by` is the current user and that user is an administrator. A forged mentor write therefore updates zero rows.

The review screens were delivered in SCRUM-111: `frontend/src/app/credentials` for mentor submission, `frontend/src/app/admin` for the queue and decision form, and the typed client `frontend/src/lib/credentials-api.ts`. The screens render only what the server returns; the server still decides every role and outcome. Admin accounts are assigned separately and are never a valid onboarding role, so nobody can grant themselves review rights. Evidence is a text claim in this sprint: there is no file upload, malware scan or document retention policy, and approval means "an administrator read this claim", not a background check.
