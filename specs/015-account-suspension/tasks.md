# Tasks: Account suspension (FG1, UC-16)
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

**Input**: `specs/015-account-suspension/spec.md`, `plan.md`

- [x] T001 Migration: status column, audit table, policies, `account_suspended()` in `backend/migrations/014_account_status.sql`
- [x] T002 [US1] Refuse suspended accounts in `core/security.py` and in every sign-in path of `features/auth/service.py`
- [x] T003 [US1] Hide suspended people in search, profiles, open times, connections and the feed
- [x] T004 [US1] [US2] List, suspend and restore in `features/admin/`
- [x] T005 [US1] Cancel future sessions and release holds in the same transaction
- [x] T006 [US1] [US2] `/admin/accounts` page and navigation entry
- [x] T007 [US1] Move a suspended person to the sign-in page from any screen (`frontend/src/lib/api.ts`)
- [x] T008 API, race and row-level security tests in `backend/tests/test_accounts.py`
- [x] T009 System test cases TC-16-01 to TC-16-07
- [x] T010 UC-16, architecture and API contract updated
