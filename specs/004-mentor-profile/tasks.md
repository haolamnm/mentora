# Tasks: mentor profile editing and visibility (SCRUM-58)
Performed: Đức Nguyễn Minh (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

| Task | Implementation / evidence |
| --- | --- |
| Schema | `004_profiles_credentials.sql`: scope columns, `courses`, `credentials` + consistency check, `admin` role value, GIN indexes, `mentor_credential_status` view, credential RLS |
| Contracts | `MentorProfile` scope lists, `SavedProfile.credential_status`, `PublicMentorProfile`, `MentorResult` fields |
| Repository | `owner_profile`, `public_profile`, `credential_status`; discovery joins the status view |
| Service | owner/learner authorization, defaults for the first save, 404 for unpublished or unknown mentors |
| Routes | `GET /api/mentors/me/profile`, `GET /api/mentors/{mentor_id}`; existing `PUT` unchanged in shape |
| Matching | `StoredProfileStrategy` reports the stored status instead of the placeholder |
| Tests | `backend/tests/test_profiles.py` (detail fields, preservation, validation, public-field exclusion) + updated discovery assertion |
| Card details | `010_mentor_profile_details.sql`, `011_mentor_track_record.sql`; stored headline/experience/languages, `member_since`, completed-session track record, `/profile` editor |
| Tests | `backend/tests/test_mentor_track_record.py` counts only stored completed sessions |
| Docs | `specs/004-mentor-profile/{spec,plan,tasks}.md`, `docs/pa4-implementation/api-contracts.md` |

Next owner: SCRUM-59 (Dat) should rebase on `004_profiles_credentials.sql` instead of adding the same columns; SCRUM-68 (Minh) added the administrator decision endpoint on top of `credentials` in `specs/005-credential-review`.
