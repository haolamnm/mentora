# Tasks: administrator credential review (SCRUM-68)
Performed: Nguyen Minh Duc (AI-assisted) | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

| Task | Implementation / evidence |
| --- | --- |
| Schema | `005_credential_decisions.sql`: audit table, one-decision-per-credential index, mentor history index, read/admin-insert RLS, `mentor_contact` view |
| Contracts | `QueueItem`, `Queue`, `DecisionInput`, `Decision` (admin); `CredentialInput`, `CredentialRecord`, `CredentialList` (mentor) |
| Repository | `queue`, `credential`, `decide` (pending-only), `audit`, `credential_status`; mentor `submit_credential` (atomic duplicate check) and `credentials` |
| Service | `require_admin`, queue read, decision with 404/409 handling; mentor submission with duplicate conflict |
| Routes | `GET /api/admin/credentials`, `POST /api/admin/credentials/{id}/decision`, `POST`/`GET /api/mentors/me/credentials` |
| Composition | `AdminService` wired in `main.py`; `admin-demo` seeded for local demonstration |
| Frontend (SCRUM-111) | `frontend/src/lib/credentials-api.ts`; `/credentials` (mentor claims, status and reviewer reason); `/admin` (status filter, approve/reject with a reason); safe panels for non-mentors and non-admins; `MentorCard` recognises the derived `verified` badge. Playwright: submit → reload persists → administrator approves → mentor sees the reason → public badge and `/api/mentors/{id}` report `verified`. |
| Tests | `backend/tests/test_admin.py` (9 cases); `test_profiles.py` uses the seeded administrator; RLS self-approval case unchanged |
| Docs | `specs/005-credential-review/{spec,plan,tasks}.md`, `docs/pa4-implementation/api-contracts.md` |

The review screens now consume these endpoints (SCRUM-111); SCRUM-69's negative matrix should adopt the role-denial cases from `test_admin.py` rather than duplicating them.

## PA5 (2026-12-24)

- [x] P5-1 Limit evidence to 1,000 characters (BUG-06)
- [x] P5-2 Alternative flows of UC-10 executed as system tests
