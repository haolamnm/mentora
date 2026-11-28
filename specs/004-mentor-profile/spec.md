# Feature specification: mentor profile editing and visibility (SCRUM-58)
Performed: Nguyen Minh Duc (AI-assisted) | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

Created 2026-11-15. Sprint 4 lane: SCRUM-58 (S4-06), FG1/FG2, UC-06. Extends the profile endpoint already on main (`PUT /api/mentors/me/profile`) instead of replacing it.

Follow-up 2026-11-28: stored `headline`, `experience`, `languages`, `member_since` and completed-session `track_record` replace the UI sample layer; mentor `/profile` edits them. `011_mentor_track_record.sql` derives all counters from confirmed bookings with completed workspaces.

## Stories and acceptance

A mentor edits biography, course/subject tags, school level, teaching scope ("what I will teach") and out-of-scope statements ("what I will not"), then reads the same values back after refresh. Anyone signed in can read a *published* mentor profile, but editorial state and credential evidence stay private. Verification status comes from stored credential records; it is never asserted by the profile itself.

Acceptance, covered by `backend/tests/test_profiles.py` and the existing profile test in `backend/tests/test_learning.py`:

- Owner read returns unpublished values and defaults for a mentor with no row yet.
- Profile edits survive a later request; course/subject tags normalize once.
- A learner cannot read or write a mentor profile (403); another mentor cannot write it, and a body carrying a target `user_id` is rejected (422).
- Public read is published-only (unpublished → 404) and contains only the declared public fields: no `published`, `email`, credential `evidence` or `decision_reason`.
- `credential_status` is `verified` when an approved credential exists, otherwise `pending`, `rejected` or `unverified`; discovery sorts the same value into `match.credential_status`.
- Teaching scope is bounded (1–200 characters, at most 20 deduplicated items) and validated with 422s.
- Detail fields are bounded and validated with 422s: headline at most 120 characters, experience at most 1,000, at most 10 languages (`test_detail_fields_are_bounded`).
- A client that omits the detail fields keeps the stored values (`test_an_older_client_omitting_details_preserves_them`).
- The track record counts only confirmed bookings with completed workspaces; an empty record is 0, not invented (`backend/tests/test_mentor_track_record.py`).
- The mentor edits these fields at `/profile` and the public page `/mentors/{id}` shows them (PR #122).

## Constraints and remaining scope

Public reads go through the restricted `mentora_app` role, so PostgreSQL row-level security hides unpublished profiles even if a service check were missed. Credential rows are readable only by their owner and administrators; a derived `mentor_credential_status` view exposes the status alone. The administrator decision endpoint and its screen were out of scope here; the endpoint now exists in `specs/005-credential-review` (SCRUM-68), and these tests still create decisions as a migration-level fixture.

`003`/`004` split: `003_auth_identity.sql` (SCRUM-57) owns identity tables, `004_profiles_credentials.sql` owns scope columns, the course catalogue, credentials and the `admin` role value that SCRUM-59 also planned. That file is written so the two migrations can be applied in either order; SCRUM-59 should rebase onto it rather than duplicate the columns.
