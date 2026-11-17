# Implementation plan: mentor profile editing and visibility (SCRUM-58)
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

## Layers
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

- `backend/migrations/004_profiles_credentials.sql` — `mentor_profiles.teaching_scope/out_of_scope`, `courses` catalogue, `credentials` with a consistency check, `users.role` extended with `admin`, GIN indexes, and the `mentor_credential_status` view plus credential RLS policies.
- `backend/mentora/features/learning/models.py` — `MentorProfile` grows two bounded scope lists; `SavedProfile` carries `credential_status`; new `PublicMentorProfile` declares exactly the public fields; `MentorResult` gains the same fields so discovery rows validate.
- `backend/mentora/features/learning/repository.py` — `owner_profile`, `public_profile`, `credential_status`, and credential status joined into discovery.
- `backend/mentora/features/learning/service.py` — owner authorization, default profile for a first save, 404 for unpublished/unknown mentors.
- `backend/mentora/features/learning/api.py` — `GET /api/mentors/me/profile`, `GET /api/mentors/{mentor_id}`.
- `backend/mentora/features/learning/matching.py` — the Strategy now reports the stored credential status instead of the `not_verified_by_this_service` placeholder.

## Decisions
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

- Owner read returns defaults instead of 404 so the editor opens on an empty form; public read returns 404 for unpublished profiles so existence does not leak.
- The public response model, not a hand-written serializer, is the private-field boundary: any column not declared is dropped and covered by a test.
- `credential_status` precedence is approved → pending → rejected → unverified. A rejected credential next to an approved one keeps `verified`; it is a separate record, not a demotion.
- Scope strings keep their case (they are prose), while course/subject tags stay casefolded codes.

## Verification
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

`cd backend && uv run ruff check . && uv run ruff format --check . && uv run pytest -q` → 74 passed against the disposable PostgreSQL database. The existing discovery/profile test still passes, with the placeholder assertion updated to the real status vocabulary.
