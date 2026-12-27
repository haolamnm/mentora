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

## Detailed specification of the final product

Written on 2026-12-24 from the merged code and the PA5 test cases. The text above is the original specification and is kept as it was, so this part documents the behaviour; it did not guide the first implementation.

### User stories

| ID | Story | Priority |
| --- | --- | --- |
| US1 | A mentor describes what they teach and what they do not teach, and decides when others can see it. | P1 |
| US2 | A learner compares mentors by facts that Mentora stored, not by claims. | P1 |
| US3 | A learner understands why a mentor is suggested. | P2 |

### Functional requirements

- **FR-001**: Biography up to 2,000 characters, headline 120, experience 1,000; up to 20 courses and 20 subjects of 1–100 characters; up to 20 scope statements of 1–200; up to 10 languages of 1–60.
- **FR-002**: Tags are stored once, in lower case. Scope statements keep their spelling.
- **FR-003**: Only a published profile of an active mentor is visible to others. Everything else answers 404.
- **FR-004**: Ranking gives 60 points for the course, up to 30 for words shared with the need and 10 for open times. Accents, plurals and filler words do not change the result, and common Vietnamese study terms match their English names. Every match is ranked before the page is cut.
- **FR-005**: Each card shows the reasons and a credential state that comes from an administrator's decision.
- **FR-006**: The track record counts completed sessions only. A new mentor shows zero.
- **FR-007**: Search answers in less than 300 ms for 95 % of requests with 5,000 published profiles (NFR-05).

### Edge cases

- Two mentors with equal points: the order is always the same, so paging repeats and loses nobody.
- A search text with SQL or HTML: treated as text.
- A mentor unpublishes while a learner reads the list: the profile then answers 404.

### Data

Tables: `mentor_profiles`; the views and functions `mentor_credential_status`, `mentor_track_record()`, `mentors_open_slots()`.

### Success criteria

| ID | Criterion | Checked by |
| --- | --- | --- |
| SC-001 | 95 % of searches under 300 ms with 5,000 profiles | NT-01 |
| SC-002 | 0 hidden profiles in search or by address | TC-02-03, TC-06-01 |
| SC-003 | Pages together contain each mentor exactly once | TC-02-08 |

### Acceptance scenarios

These scenarios are the executed system test cases, so they show what the product does now. `scripts/test_docs.py` keeps the table up to date.

#### UC-02

<!-- generated: scenarios UC-02 -->

| Case | Given | When | Then | Run 10 |
| --- | --- | --- | --- | --- |
| TC-02-01 | Mentor A teaches a unique course and mentions 'heaps'; mentor B teaches the course only. | 1. Search the course with the need 'heaps'. 2. Read the score parts. | A is first with 60 course points and 30 need points; B follows with 60 and 0. | Pass |
| TC-02-02 | A mentor without open times. | 1. Search. 2. The mentor publishes a time. 3. Search again. | The score rises by 10. | Pass |
| TC-02-03 | A mentor whose profile is not published. | 1. Search the course. 2. Open the profile address directly. | No result, and HTTP 404 for the profile. | Pass |
| TC-02-04 | Signed in as a learner. | 1. Open mentor search for the unknown course ZZZ999. | 'No mentor fits this yet' appears, the course text is kept and Start over is offered. | Pass |
| TC-02-05 | Signed in as a learner. | 1. Search with a 500-character need. 2. Search with 501. | HTTP 200, then HTTP 422. | Pass |
| TC-02-06 | Signed in as a learner. | 1. Search the course ' OR 1=1 --. 2. Search the need \<script>alert(1)\</script>. | HTTP 200 both times, and the first search returns no mentor. | Pass |
| TC-02-07 | Signed in as a learner. | 1. Search a course whose text contains a NUL character. | HTTP 422; no server error. | Pass |
| TC-02-08 | Five mentors teach one course. | 1. Read pages of two mentors until the end. | Five different mentors; the total is 5 on each page. | Pass |
| TC-02-09 | A mentor without an approved credential. | 1. Find the mentor in the search results. | The card says 'Grades not checked yet'. | Pass |
| TC-02-10 | Signed in as a learner. | 1. Open the profile of an unknown ID. 2. Open the profile of a learner's ID. | HTTP 404 both times. | Pass |
| TC-02-11 | Two mentors share a course; one teaches at high-school level. | 1. Search the course with the level 'High_School'. | Only the high-school mentor is returned; letter case does not matter. | Pass |

<!-- /generated -->

#### UC-06

<!-- generated: scenarios UC-06 -->

| Case | Given | When | Then | Run 10 |
| --- | --- | --- | --- | --- |
| TC-06-01 | A published mentor with a confirmed booking. | 1. Untick Published. 2. Search. 3. Read the booking. | The profile leaves the search; the booking stays confirmed. | Pass |
| TC-06-02 | Signed in as a mentor. | 1. Save a headline of 120 and of 121 characters. 2. Save 21 courses. 3. Save a course that is only a space. | HTTP 200, then HTTP 422 three times. | Pass |
| TC-06-03 | Signed in as a learner. | 1. Save a teaching profile. 2. Submit a credential. | HTTP 403 both times. | Pass |
| TC-06-04 | Signed in as a mentor. | 1. Submit a degree claim twice. 2. Submit a certificate claim. | HTTP 201, HTTP 409, HTTP 201. | Pass |
| TC-06-05 | Signed in as a mentor. | 1. Submit evidence of 1,000 characters. 2. Submit 1,001 for another kind. | HTTP 201, then HTTP 422 (UC-06 step 2: 3–1,000 characters). | Pass |

<!-- /generated -->
