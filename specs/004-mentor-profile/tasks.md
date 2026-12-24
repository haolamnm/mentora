# Tasks: mentor profile editing and visibility (FG2, SCRUM-58)
Performed: Nguyen Minh Duc (AI-assisted) | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

**Input**: `specs/004-mentor-profile/spec.md`, `plan.md`

> Rewritten on 2026-11-28 into the Spec Kit task format; the earlier table version is in Git history.

## Format: `[ID] [P?] [Story] Description`

- **[Story]**: US1 mentor edits the profile, US2 public profile, US3 card details and track record

## Phase 1: Foundational

- [x] T001 Scope columns, `courses`, `credentials` with consistency check, `admin` role value, GIN indexes, `mentor_credential_status` view and credential RLS in `backend/migrations/004_profiles_credentials.sql`
- [x] T002 [P] Contracts `MentorProfile`, `SavedProfile.credential_status`, `PublicMentorProfile`, `MentorResult` in `backend/mentora/features/learning/models.py`

## Phase 2: User Story 1 - Mentor edits the profile (P1)

- [x] T003 [P] [US1] Owner-read, defaults, authorization and validation tests in `backend/tests/test_profiles.py`
- [x] T004 [US1] `owner_profile` in the repository; owner authorization and first-save defaults in the service
- [x] T005 [US1] `GET /api/mentors/me/profile`; `PUT /api/mentors/me/profile` unchanged in shape

## Phase 3: User Story 2 - Public profile (P1)

- [x] T006 [P] [US2] Public-field exclusion and published-only tests (`test_public_read_is_public_safe_and_published_only`)
- [x] T007 [US2] `public_profile` and `GET /api/mentors/{mentor_id}` (404 for unpublished or unknown)
- [x] T008 [US2] `StoredProfileStrategy` reports the stored credential status in `backend/mentora/features/learning/matching.py`

## Phase 4: User Story 3 - Card details and track record (P2)

- [x] T009 [P] [US3] Detail-bound and preservation tests in `backend/tests/test_profiles.py`; track-record tests in `backend/tests/test_mentor_track_record.py`
- [x] T010 [US3] Stored headline, experience and languages in `backend/migrations/010_mentor_profile_details.sql`; `member_since` read from `users.onboarded_at`
- [x] T011 [US3] Completed-session track record in `backend/migrations/011_mentor_track_record.sql`
- [x] T012 [US3] Mentor editor `frontend/src/app/profile/page.tsx` and public page `frontend/src/app/mentors/[id]/page.tsx` (PR #122)

## Phase 5: Polish

- [x] T013 API contract in `docs/pa4-implementation/api-contracts.md`
- [x] T014 Administrator credential decisions in `specs/005-credential-review` (SCRUM-68)

## PA5 (2026-12-24)

- [x] P5-1 Refuse text that the database cannot store (BUG-04)
- [x] P5-2 Rank light rows and load full cards for one page, `015_open_slot_totals.sql` (BUG-14)
- [x] P5-3 Alternative flows of UC-02 and UC-06 executed as system tests
