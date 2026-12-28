# Test Report
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

This report records the PA5 test campaign: what was executed, what failed, and what was fixed. The plan is in [`test_plan.md`](test_plan.md) and the cases are in [`test_cases.md`](test_cases.md). Earlier reports (PA1 baseline and the PA4 rehearsal) are in Git history and in [`acceptance-report.md`](acceptance-report.md).

## 1. Result
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

<!-- generated: runs -->

| Run | Commit | Executed (UTC+7) | Cases | Pass | Fail | Not run |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | af7ecb6 | 2026-12-24 12:46:30 to 12:47:28 | 121 | 109 | 10 | 2 |
| 2 | 5ffe430 | 2026-12-24 12:59:00 to 12:59:49 | 128 | 126 | 0 | 2 |
| 3 | 42d9c9e | 2026-12-24 14:20:31 to 14:21:50 | 129 | 126 | 3 | 0 |
| 4 | c9e0716 | 2026-12-24 14:23:08 to 14:26:34 | 129 | 127 | 2 | 0 |
| 5 | 1569b82 | 2026-12-24 14:29:54 to 14:32:19 | 129 | 127 | 2 | 0 |
| 6 | fa61b38 | 2026-12-24 14:33:37 to 14:36:20 | 130 | 128 | 2 | 0 |
| 7 | 758f811 | 2026-12-24 15:08:20 to 15:08:25 | 2 | 0 | 2 | 0 |
| 8 | 6c1f20a | 2026-12-24 15:08:36 to 15:09:52 | 130 | 130 | 0 | 0 |
| 9 | 7ec837e | 2026-12-24 15:24:07 to 15:25:37 | 130 | 130 | 0 | 0 |
| 10 | cc0173f | 2026-12-27 13:51:21 to 13:53:13 | 130 | 130 | 0 | 0 |

<!-- /generated -->

- **Run 1** tested `main` before any change. Ten cases failed; they are BUG-01 to BUG-10.
- **Run 2** repeated the cases after the fixes and added UC-16, which was built between the runs. Two cases for the real Gemini service were not executed.
- **Run 3** added TC-01-15 and the real Gemini service, before the next fixes. It found BUG-11 and BUG-12.
- **Runs 4 and 5** followed the fixes. **Run 6** added TC-14-15.
- **Run 7** repeated only the two cases for the real Gemini service, with the lighter model `gemini-3.5-flash-lite`. The first model, `gemini-3.8-flash`, had been overloaded in every earlier attempt (section 4.3, `EXT-01`). The lighter model answered, and showed BUG-16 on both `TC-14-13` and `TC-14-14`.
- **Run 8** followed that fix. All 130 cases pass, with real answers from Gemini.
- **Run 9** repeats all cases after the learning service was split into one module per functional group. All pass.
- **Run 10** repeated all 130 cases on 27 December against application commit `6326e94` (`run-10.json` records `cc0173f` because a doc-only spec PDF commit landed 96 seconds into the run). `TC-01-01` now checks the discovery question before and after sign-in after the rehearsal fix (`RH-01`, section 4.1). Both live cases used Gemini 3.5 Flash-Lite. The other provider scenarios use controlled responses.
- The branch was rewritten once to name the co-authors. The table shows the present commit ids; `evidence/PA5/commits.toml` maps them to the recorded ones.
- **Quality runs 1 and 2** measured the non-functional requirements before and after the fixes. Three checks failed in run 1; they are BUG-13 to BUG-15. All pass in run 2. **Quality run 3** adds a backup and restore test and real AI answers for six kinds of notes. All pass. Other programs were using the same computer during run 3, so its load and search times are higher than in run 2.

Runs 1–9 were executed by the scripts in `backend/tests/campaign/`, started by Lam Chi Hao with Claude Code. The scripts compare each result with the expected one and record what they observed. The raw records are in `evidence/PA5/`.

## 2. Summary per feature
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

<!-- generated: summary -->

| Feature | Cases | Run 1 pass / fail | Run 2 pass / fail | Run 3 pass / fail | Run 4 pass / fail | Run 5 pass / fail | Run 6 pass / fail | Run 7 pass / fail | Run 8 pass / fail | Run 9 pass / fail | Run 10 pass / fail | Not run at the end |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| UC-01 Sign in, onboard and sign out | 15 | 11 / 3 | 14 / 0 | 14 / 1 | 15 / 0 | 15 / 0 | 15 / 0 | 0 / 0 | 15 / 0 | 15 / 0 | 15 / 0 | 0 |
| UC-02 Discover and compare mentors | 11 | 10 / 1 | 11 / 0 | 11 / 0 | 11 / 0 | 11 / 0 | 11 / 0 | 0 / 0 | 11 / 0 | 11 / 0 | 11 / 0 | 0 |
| UC-03 Book and manage a session | 14 | 13 / 1 | 14 / 0 | 14 / 0 | 14 / 0 | 14 / 0 | 14 / 0 | 0 / 0 | 14 / 0 | 14 / 0 | 14 / 0 | 0 |
| UC-04 Collaborate in the study room | 8 | 8 / 0 | 8 / 0 | 8 / 0 | 8 / 0 | 8 / 0 | 8 / 0 | 0 / 0 | 8 / 0 | 8 / 0 | 8 / 0 | 0 |
| UC-05 End the session | 4 | 4 / 0 | 4 / 0 | 4 / 0 | 4 / 0 | 4 / 0 | 4 / 0 | 0 / 0 | 4 / 0 | 4 / 0 | 4 / 0 | 0 |
| UC-06 Publish profile, credentials and open times | 5 | 4 / 1 | 5 / 0 | 5 / 0 | 5 / 0 | 5 / 0 | 5 / 0 | 0 / 0 | 5 / 0 | 5 / 0 | 5 / 0 | 0 |
| UC-07 Share and access course resources | 10 | 8 / 2 | 10 / 0 | 10 / 0 | 10 / 0 | 10 / 0 | 10 / 0 | 0 / 0 | 10 / 0 | 10 / 0 | 10 / 0 | 0 |
| UC-08 Rate and review the mentor | 10 | 10 / 0 | 10 / 0 | 10 / 0 | 10 / 0 | 10 / 0 | 10 / 0 | 0 / 0 | 10 / 0 | 10 / 0 | 10 / 0 | 0 |
| UC-09 Track study progress | 3 | 3 / 0 | 3 / 0 | 3 / 0 | 3 / 0 | 3 / 0 | 3 / 0 | 0 / 0 | 3 / 0 | 3 / 0 | 3 / 0 | 0 |
| UC-10 Verify mentor credentials | 4 | 4 / 0 | 4 / 0 | 4 / 0 | 4 / 0 | 4 / 0 | 4 / 0 | 0 / 0 | 4 / 0 | 4 / 0 | 4 / 0 | 0 |
| UC-11 Moderate resources and manage the catalogue | 4 | 4 / 0 | 4 / 0 | 4 / 0 | 4 / 0 | 4 / 0 | 4 / 0 | 0 / 0 | 4 / 0 | 4 / 0 | 4 / 0 | 0 |
| UC-12 Request and answer a mentor connection | 11 | 11 / 0 | 11 / 0 | 11 / 0 | 11 / 0 | 11 / 0 | 11 / 0 | 0 / 0 | 11 / 0 | 11 / 0 | 11 / 0 | 0 |
| UC-13 Write a pre-session brief | 3 | 3 / 0 | 3 / 0 | 3 / 0 | 3 / 0 | 3 / 0 | 3 / 0 | 0 / 0 | 3 / 0 | 3 / 0 | 3 / 0 | 0 |
| UC-14 Generate and use AI revision | 15 | 11 / 1 | 12 / 0 | 12 / 2 | 12 / 2 | 12 / 2 | 13 / 2 | 0 / 2 | 15 / 0 | 15 / 0 | 15 / 0 | 0 |
| UC-15 Take part in the study feed | 6 | 5 / 1 | 6 / 0 | 6 / 0 | 6 / 0 | 6 / 0 | 6 / 0 | 0 / 0 | 6 / 0 | 6 / 0 | 6 / 0 | 0 |
| UC-16 Suspend and restore an account | 7 | 0 / 0 | 7 / 0 | 7 / 0 | 7 / 0 | 7 / 0 | 7 / 0 | 0 / 0 | 7 / 0 | 7 / 0 | 7 / 0 | 0 |
| Total: 16 features | 130 | 109 / 10 | 126 / 0 | 126 / 3 | 127 / 2 | 127 / 2 | 128 / 2 | 0 / 2 | 130 / 0 | 130 / 0 | 130 / 0 | 0 |

<!-- /generated -->

## 3. Execution record
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

The date is the date of the final run. Runs 1–9 took place on 24 December and run 10 on 27 December 2026. Exact times are in `evidence/PA5/`. A dash means that the case did not exist in that run.

<!-- generated: record -->

### UC-01 Sign in, onboard and sign out

| ID | Date | Run 1 | Run 2 | Run 3 | Run 4 | Run 5 | Run 6 | Run 7 | Run 8 | Run 9 | Run 10 | Actual result in run 10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-01-01 | 2026-12-27 | Fail | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | Mentor search opened; the account is a learner named 'An Pham'. |
| TC-01-02 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 201; role mentor, status active. |
| TC-01-03 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | Signed in; /learn opened with no onboarding. |
| TC-01-04 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 422 "Input should be 'learner' or 'mentor'"; administrators unchanged (1). |
| TC-01-05 | 2026-12-27 | Fail | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | The page shows "You cancelled Google sign-in or did not grant consent. Nothing was saved — try again when you are ready." |
| TC-01-06 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 302 to /login?error=invalid_state; no cookie set. |
| TC-01-07 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 409 "This sign-up expired or was already used. Sign in again." |
| TC-01-08 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | Step 2 stays open and shows "Enter the name other people will see." |
| TC-01-09 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | "Your session expired. Sign in again to continue where you left off." at /login?next=%2Fbooking%3Fcourse%3Dcs162&reason=expired |
| TC-01-10 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | 9 requests: /bookings 401, /slots 401, /mentors 401, /connections 401, /progress 401, /reviews/eligible 401, /resources 401, /feed 401, /admin/credentials 401 |
| TC-01-11 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | Old cookie: HTTP 401 "Your session expired. Select your account again."; second device: HTTP 200. |
| TC-01-12 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | Opened /discover on Mentora. |
| TC-01-13 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 302 to /login?error=account_exists |
| TC-01-14 | 2026-12-27 | Fail | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | The browser stays on /admin showing 'Skip to content Mentora Admin Find a mentor Resources Admin 4c8b Admin Sign out '. |
| TC-01-15 | 2026-12-27 | — | — | Fail | Pass | Pass | Pass | — | Pass | Pass | Pass | Opened ['/discover', '/discover']. |

### UC-02 Discover and compare mentors

| ID | Date | Run 1 | Run 2 | Run 3 | Run 4 | Run 5 | Run 6 | Run 7 | Run 8 | Run 9 | Run 10 | Actual result in run 10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-02-01 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | Order correct; (course, need) points [(60, 30), (60, 0)]. |
| TC-02-02 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | Score 60 before and 70 after publishing. |
| TC-02-03 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | 0 results; HTTP 404 "Mentor profile not found." |
| TC-02-04 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | The empty state and Start over are shown; course field keeps 'ZZZ999'. |
| TC-02-05 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | 500 characters: HTTP 200; 501 characters: HTTP 422. |
| TC-02-06 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 200 with 0 mentors; HTTP 200. |
| TC-02-07 | 2026-12-27 | Fail | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 422 "The text contains a character that cannot be saved." |
| TC-02-08 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | 5 different mentors over 3 pages. |
| TC-02-09 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | The card shows "Grades not checked yet". |
| TC-02-10 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 404 "Mentor profile not found."; HTTP 404 "Mentor profile not found." |
| TC-02-11 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | 1 mentor returned, level high_school. |

### UC-03 Book and manage a session

| ID | Date | Run 1 | Run 2 | Run 3 | Run 4 | Run 5 | Run 6 | Run 7 | Run 8 | Run 9 | Run 10 | Actual result in run 10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-03-01 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | Booked with links ['Open the study room', 'Add to calendar (.ics)']; the booking is listed after reload. |
| TC-03-02 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 200; 600 seconds remain. |
| TC-03-03 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | Listed as 'held' with no learner name; HTTP 409 "Another learner is holding this slot. Choose another time." |
| TC-03-04 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | Five races: [[200, 409], [200, 409], [200, 409], [200, 409], [200, 409]]. |
| TC-03-05 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 409 "Your hold expired or is not yours. Select the slot again."; after a new hold HTTP 201 |
| TC-03-06 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | Status by length: {2: 422, 3: 201, 160: 201, 161: 422, 'spaces': 422}. |
| TC-03-07 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 422 "Value error, Choose a future time including a timezone."; HTTP 409 "This time overlaps your existing availability."; HTTP 201 |
| TC-03-08 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 403 "Only mentors can perform this action."; HTTP 403 "Only learners can perform this action." |
| TC-03-09 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | Not listed; HTTP 404 "This slot is unavailable."; the connect gate is shown. |
| TC-03-10 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | The record is 'cancelled'; the other learner's hold: HTTP 200. |
| TC-03-11 | 2026-12-27 | Fail | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | 0 Cancel booking button(s); History shown: True. |
| TC-03-12 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 409 "Past sessions cannot be cancelled." |
| TC-03-13 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | 0 bookings listed; HTTP 404 "Booking not found."; HTTP 404 "Confirmed booking not found." |
| TC-03-14 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | DTSTART:20261229T065135Z; after cancelling HTTP 404 "Confirmed booking not found." |

### UC-04 Collaborate in the study room

| ID | Date | Run 1 | Run 2 | Run 3 | Run 4 | Run 5 | Run 6 | Run 7 | Run 8 | Run 9 | Run 10 | Actual result in run 10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-04-01 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | Saved as version 1; after reload the notes return with 1 drawing. |
| TC-04-02 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 404 "Workspace not found." for all 5 requests |
| TC-04-03 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | Conflict panel shown, draft kept, history has 2 versions. |
| TC-04-04 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | Status codes [200, 409]. |
| TC-04-05 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 200, HTTP 422; the room is at version 1. |
| TC-04-06 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | Status codes [200, 422, 422]. |
| TC-04-07 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | The mentor's notes appeared after 8 seconds. |
| TC-04-08 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 409 "The booking was cancelled; workspace access is closed."; 1 saved version kept. |

### UC-05 End the session

| ID | Date | Run 1 | Run 2 | Run 3 | Run 4 | Run 5 | Run 6 | Run 7 | Run 8 | Run 9 | Run 10 | Actual result in run 10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-05-01 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | The wrap-up shows "Completed 27 Dec, 13:51" and Rate this session. |
| TC-05-02 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | 'Save some notes first' shown, no End button; HTTP 409 "Save a workspace snapshot before completing the session." |
| TC-05-03 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 409 "Completed notes are read-only."; HTTP 409 "Completed sessions cannot update the pre-session brief."; HTTP 409 "Completed sessions cannot be cancelled." |
| TC-05-04 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 200; the completion time did not change. |

### UC-06 Publish profile, credentials and open times

| ID | Date | Run 1 | Run 2 | Run 3 | Run 4 | Run 5 | Run 6 | Run 7 | Run 8 | Run 9 | Run 10 | Actual result in run 10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-06-01 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | Results 1 then 0; the booking is confirmed. |
| TC-06-02 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | Status codes [200, 422, 422, 422]. |
| TC-06-03 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 403 "Only mentors can publish a teaching profile."; HTTP 403 "Only mentors can submit credentials." |
| TC-06-04 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 201; HTTP 409 "That credential type is already awaiting review."; HTTP 201 |
| TC-06-05 | 2026-12-27 | Fail | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | 1,000 characters: HTTP 201; 1,001 characters: HTTP 422. |

### UC-07 Share and access course resources

| ID | Date | Run 1 | Run 2 | Run 3 | Run 4 | Run 5 | Run 6 | Run 7 | Run 8 | Run 9 | Run 10 | Actual result in run 10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-07-01 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | Uploaded and listed; download HTTP 200, 51 identical bytes. |
| TC-07-02 | 2026-12-27 | Fail | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 200; attachment; filename="__ c__ng _n t_p.pdf"; filename\*=UTF-8''%C4%90%E1%BB%81%20c%C6%B0%C6%A1ng%20%C3%B4n%20t%E1%BA%ADp.pdf |
| TC-07-03 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 422 "Only PDF files are accepted."; HTTP 422 "The file is not a PDF."; HTTP 422 "The file is empty."; 0 listed |
| TC-07-04 | 2026-12-27 | Fail | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 201; HTTP 422 "The file exceeds 50 MB." |
| TC-07-05 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 403 "Only mentors can manage course resources." |
| TC-07-06 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 409 "Publish your mentor profile before uploading." |
| TC-07-07 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 422 "Select a course from the catalogue."; HTTP 422 "Input should be greater than or equal to 1"; HTTP 422 "Input should be less than or equal to 52" |
| TC-07-08 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 201; HTTP 409 "You have already reported this resource."; HTTP 201 |
| TC-07-09 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | 2: 422, 1,001: 422, 1,000: 201. |
| TC-07-10 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 404 "Resource not found."; HTTP 204; HTTP 404 "Resource not found." |

### UC-08 Rate and review the mentor

| ID | Date | Run 1 | Run 2 | Run 3 | Run 4 | Run 5 | Run 6 | Run 7 | Run 8 | Run 9 | Run 10 | Actual result in run 10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-08-01 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | Saved; averages (5.0, 4.0, 3.0), overall 4.0, 1 review. |
| TC-08-02 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 409 "This session already has a review." |
| TC-08-03 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | Status codes [201, 409]; 1 review stored. |
| TC-08-04 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | Status codes [422, 422, 422]. |
| TC-08-05 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | 2,001: HTTP 422; 2,000: HTTP 201. |
| TC-08-06 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 409 "Complete the study session before leaving a review." |
| TC-08-07 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 409 "A cancelled session cannot be reviewed." |
| TC-08-08 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 403 "Only learners can review a session." |
| TC-08-09 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 404 "Booking not found."; 0 sessions waiting. |
| TC-08-10 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | 2 reviews, overall 3.5. |

### UC-09 Track study progress

| ID | Date | Run 1 | Run 2 | Run 3 | Run 4 | Run 5 | Run 6 | Run 7 | Run 8 | Run 9 | Run 10 | Actual result in run 10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-09-01 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | (sessions, hours, topics): learner (1, 1.0, 1), mentor (1, 1.0, 1). |
| TC-09-02 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | 'Nothing completed yet' and the mentor-search link are shown. |
| TC-09-03 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | 0 sessions, 0 topics. |

### UC-10 Verify mentor credentials

| ID | Date | Run 1 | Run 2 | Run 3 | Run 4 | Run 5 | Run 6 | Run 7 | Run 8 | Run 9 | Run 10 | Actual result in run 10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-10-01 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | Removed from the queue; 1 audit record; the card shows 'Grades checked'. |
| TC-10-02 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 409 "This credential was already reviewed; decisions are not overwritten." |
| TC-10-03 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 422 "String should have at least 3 characters"; the claim is pending. |
| TC-10-04 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 403 "Only administrators can review credentials."; HTTP 403 "Only administrators can review credentials." |

### UC-11 Moderate resources and manage the catalogue

| ID | Date | Run 1 | Run 2 | Run 3 | Run 4 | Run 5 | Run 6 | Run 7 | Run 8 | Run 9 | Run 10 | Actual result in run 10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-11-01 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | Hidden: HTTP 404 "Resource not found."; restored: HTTP 200; report resolved. |
| TC-11-02 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 200; HTTP 409 "Removed resources cannot be hidden or restored." |
| TC-11-03 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 201; HTTP 409 "That course code or name already exists."; HTTP 200; HTTP 422 "Course code cannot be changed." |
| TC-11-04 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 403 "Only administrators can manage resources."; HTTP 403 "Only administrators can manage resources."; HTTP 403 "Only administrators can manage resources." |

### UC-12 Request and answer a mentor connection

| ID | Date | Run 1 | Run 2 | Run 3 | Run 4 | Run 5 | Run 6 | Run 7 | Run 8 | Run 9 | Run 10 | Actual result in run 10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-12-01 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | The gate said "Waiting for Mentor c022 to accept"; after acceptance the open time is shown. |
| TC-12-02 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 201, then HTTP 200 with the same ID; 1 request listed. |
| TC-12-03 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | Status codes [200, 200, 200, 200, 201]; 1 request stored. |
| TC-12-04 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | First 'declined', then 1 request, 'pending'. |
| TC-12-05 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 409 "This connection request has already been answered." |
| TC-12-06 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 404 "Connection not found."; HTTP 404 "Connection not found." |
| TC-12-07 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 403 "Only learners can ask mentors to connect."; HTTP 403 "Only learners can ask mentors to connect." |
| TC-12-08 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 404 "Mentor not found."; HTTP 404 "Mentor not found." |
| TC-12-09 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | 501: HTTP 422; 500: HTTP 201. |
| TC-12-10 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 204; HTTP 404 "This slot is unavailable."; the booking is confirmed. |
| TC-12-11 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 404 "Slot not found."; 0 bookings. |

### UC-13 Write a pre-session brief

| ID | Date | Run 1 | Run 2 | Run 3 | Run 4 | Run 5 | Run 6 | Run 7 | Run 8 | Run 9 | Run 10 | Actual result in run 10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-13-01 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | Saved; the mentor reads 'Pass the midterm'; edit: HTTP 403 "Only the learner can edit the brief." |
| TC-13-02 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | Status codes [422, 422, 200]. |
| TC-13-03 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 404 "Booking not found." |

### UC-14 Generate and use AI revision

| ID | Date | Run 1 | Run 2 | Run 3 | Run 4 | Run 5 | Run 6 | Run 7 | Run 8 | Run 9 | Run 10 | Actual result in run 10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-14-01 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | All four parts and the label are shown (3 plan days); the answer is marked correct; the set survives reload. |
| TC-14-02 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 403 "Both participants must consent before notes are sent to AI."; 0 provider calls. |
| TC-14-03 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | The provider received: ['Heaps: sift down after pop.']. |
| TC-14-04 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | The failure panel and 'Study without AI' are shown; the retry produced a revision set. |
| TC-14-05 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 502 "Generation failed. Your saved notes and completed session are safe; you can retry."; 0 sets stored; notes at version 1. |
| TC-14-06 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | 3 times HTTP 422 "Revision is unavailable. Saved notes and completion are unchanged."; 0 provider calls. |
| TC-14-07 | 2026-12-27 | Fail | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | Status codes [422, 422, 422]; 0 requests reached the provider. |
| TC-14-08 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 200 |
| TC-14-09 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | Three times HTTP 200; then HTTP 429 "Wait a minute before requesting more revision attempts." |
| TC-14-10 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 409 "Source or consent changed during generation. Output was discarded."; 0 sets stored. |
| TC-14-11 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP [200, 200]; 1 provider call. |
| TC-14-12 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 409 "Complete the session before generating revision assets." |
| TC-14-13 | 2026-12-27 | Not Run | Not Run | Fail | Fail | Fail | Fail | Fail | Pass | Pass | Pass | 5 summary points, 0 off topic; 4 valid quiz questions (gemini-3.5-flash-lite). First: An AVL tree is a specific type of binary search tree. |
| TC-14-14 | 2026-12-27 | Not Run | Not Run | Fail | Fail | Fail | Fail | Fail | Pass | Pass | Pass | gemini-3.5-flash-lite: An AVL tree is a binary search tree. The balance factor is defined as the left height minus the right height. The balance factor must be -1, 0, or 1. A single rotation takes constant time and preserves in-order key order. A left-right case requires two rotations. |
| TC-14-15 | 2026-12-27 | — | — | — | — | — | Pass | — | Pass | Pass | Pass | HTTP 200 after more than 32 seconds. |

### UC-15 Take part in the study feed

| ID | Date | Run 1 | Run 2 | Run 3 | Run 4 | Run 5 | Run 6 | Run 7 | Run 8 | Run 9 | Run 10 | Actual result in run 10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-15-01 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | Shown; 1 Helpful, 1 reply. |
| TC-15-02 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 403 "Learners post questions; mentors can also post offers and tips."; HTTP 201 |
| TC-15-03 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | Status codes [201, 422, 422]. |
| TC-15-04 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 404 "Post not found."; HTTP 200; HTTP 404 "Post not found." |
| TC-15-05 | 2026-12-27 | Pass | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | Shown as text; the page title is still 'Mentora'. |
| TC-15-06 | 2026-12-27 | Fail | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | The button loaded the older posts, including the first. |

### UC-16 Suspend and restore an account

| ID | Date | Run 1 | Run 2 | Run 3 | Run 4 | Run 5 | Run 6 | Run 7 | Run 8 | Run 9 | Run 10 | Actual result in run 10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-16-01 | 2026-12-27 | — | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | "Learner aa30 is suspended. 1 future session was cancelled." The learner sees "This account is suspended. Contact the Mentora team if you think this is a mistake." |
| TC-16-02 | 2026-12-27 | — | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | "This account is suspended. Contact the Mentora team if you think this is a mistake." Current-account request: HTTP 401. |
| TC-16-03 | 2026-12-27 | — | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | 0 results; HTTP 404 "Mentor profile not found."; 0 times; HTTP 404 "This slot is unavailable." |
| TC-16-04 | 2026-12-27 | — | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | 0 cancelled; notes readable; 1 completed session. |
| TC-16-05 | 2026-12-27 | — | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | The account is active; the session is cancelled. |
| TC-16-06 | 2026-12-27 | — | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 403 "Only administrators can manage accounts."; HTTP 403 "Administrator accounts cannot be suspended here."; HTTP 404 "Account not found." |
| TC-16-07 | 2026-12-27 | — | Pass | Pass | Pass | Pass | Pass | — | Pass | Pass | Pass | HTTP 422 "String should have at least 3 characters"; HTTP 409 "This account is already active."; HTTP 200; HTTP 409 "This account is already suspended." |

<!-- /generated -->

### 3.1 Non-functional tests

Each check compares a measured value with a target. All parts ran on one computer, so the numbers show the behaviour of the code, not of the hosted service.

<!-- generated: quality -->

| ID | Kind | Test | Target | Run 1 | Run 2 | Run 3 |
| --- | --- | --- | --- | --- | --- | --- |
| NT-01 | Performance | Mentor search among 5,000 published profiles | p95 under 300 ms (NFR-05) | Fail. With a course: median 44 ms, p95 112 ms. Whole catalogue: median 522 ms, p95 1540 ms | Pass. With a course: median 7 ms, p95 8 ms. Whole catalogue: median 44 ms, p95 60 ms | Pass. With a course: median 19 ms, p95 23 ms. Whole catalogue: median 111 ms, p95 251 ms |
| NT-02 | Load | 10 people clicking without pause | p95 under 500 ms, no error | Pass. p95 65 ms, 305 requests/s, 0 errors | Pass. p95 17 ms, 902 requests/s, 0 errors | Pass. p95 60 ms, 333 requests/s, 0 errors |
| NT-03 | Stress | 200 people clicking without pause, then one | Overload makes answers slow, not wrong; normal speed returns | Pass. Overload: 0 errors in 599 requests, p95 5218 ms. After: p95 10 ms | Pass. Overload: 0 errors in 543 requests, p95 5547 ms. After: p95 8 ms | Pass. Overload: 0 errors in 558 requests, p95 5036 ms. After: p95 5 ms |
| NT-04 | Stress | 50 learners take the same time at once, 5 rounds | Exactly one succeeds in each round; 49 get HTTP 409 | Pass. Winners per round: [1, 1, 1, 1, 1]; refused: [49, 49, 49, 49, 49] | Pass. Winners per round: [1, 1, 1, 1, 1]; refused: [49, 49, 49, 49, 49] | Pass. Winners per round: [1, 1, 1, 1, 1]; refused: [49, 49, 49, 49, 49] |
| NT-05 | Stress | 40 saves of the same version with the largest notes | One save; 39 conflicts; one stored version | Pass. 1 saved, 39 conflicts, 1 stored | Pass. 1 saved, 39 conflicts, 1 stored | Pass. 1 saved, 39 conflicts, 1 stored |
| NT-06 | Endurance | 45 seconds of constant use by 10 people | No error; the last 15 s are at most 1.5 times slower than the first; memory grows by less than 50 MB | Fail. 17256 requests, 5764 errors, median [25, 8, 44] ms, memory 46 to 45 MB | Pass. 22281 requests, 0 errors, median [14, 16, 18] ms, memory 75 to 70 MB | Pass. 21341 requests, 0 errors, median [14, 23, 17] ms, memory 74 to 69 MB |
| NT-07 | Recovery | The API process is killed while a person is posting | No confirmed post is lost; the session still works; back within 10 s | Pass. 74 confirmed, 0 lost; back in 0.7 s; the old session answers HTTP 200 | Pass. 377 confirmed, 0 lost; back in 0.4 s; the old session answers HTTP 200 | Pass. 80 confirmed, 0 lost; back in 0.8 s; the old session answers HTTP 200 |
| NT-08 | Compatibility | 14 pages and one post in Chromium, Firefox and WebKit | Every page opens without a script error; the post appears | Pass. 0 problems | Pass. 0 problems | Pass. 0 problems |
| NT-09 | Accessibility | axe-core scan of 14 pages | No serious or critical violation | Fail. 1 rules violated: ["/booking: label-content-name-mismatch (1) ['.EC0LFa_block']"] | Pass. 0 rules violated | Pass. 0 rules violated |
| NT-10 | Performance | First contentful paint, production build on this computer | Under 1.5 s on every page (NFR-05, local only) | Pass. Slowest: /admin/accounts 56 ms | Pass. Slowest: /feed 24 ms | Pass. Slowest: /admin/accounts 28 ms |
| NT-11 | Recovery | Backup with pg_dump, restore as a new database | Every table, index and access rule is the same; only participants read the room | — | — | Pass. 27 tables, 12652 rows, 48 access rules; identical after 3.9 s; saved notes visible to participant and outsider: [1, 0] |
| NT-12 | AI quality | Real Gemini revision for six different notes | Every answer has the full form and a summary about the notes | — | — | Pass. 6 of 6 with gemini-3.5-flash-lite; slowest 3.2 s |

<!-- /generated -->

### 3.2 Screens recorded during the runs

![Run 1, TC-03-11: a completed session still offers Cancel booking.](evidence/PA5/run-1/TC-03-11-completed-session.png)

*Figure 1. BUG-05 in run 1: the completed session is listed as upcoming, with Cancel booking.*

![Final run, TC-03-11: the completed session is in History without a cancel action.](evidence/PA5/TC-03-11-completed-session.png)

*Figure 2. The same case after the fix.*

![Final run, TC-14-01: the generated revision set.](evidence/PA5/TC-14-01-revision.png)

*Figure 3. TC-14-01: the revision set, with the answer marked and the label "Suggestions to review with your mentor".*

![Final run, TC-14-04: the AI service is down.](evidence/PA5/TC-14-04-ai-outage.png)

*Figure 4. TC-14-04: the AI service fails; the notes stay available and the learner can retry.*

## 4. Bug reports
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

<!-- generated: bug_index -->

| Bug | Failed case | Description | Severity | Status |
| --- | --- | --- | --- | --- |
| BUG-01 | TC-01-01 | Onboarding ignores the display name the person typed | Medium | Closed |
| BUG-02 | TC-01-05 | Refusing consent at Google shows a general failure | Low | Closed |
| BUG-03 | TC-01-14 | An administrator who opens Mentora stays on the public landing page | Medium | Closed |
| BUG-04 | TC-02-07 | A NUL character in any text causes HTTP 500 | Low | Closed |
| BUG-05 | TC-03-11 | A completed session still offers 'Cancel booking' | Medium | Closed |
| BUG-06 | TC-06-05 | Credential evidence accepts twice the documented length | Low | Closed |
| BUG-07 | TC-07-02 | A resource with a Vietnamese file name cannot be downloaded or previewed | High | Closed |
| BUG-08 | TC-07-04 | Uploads over 10 MB fail through the web address | High | Closed |
| BUG-09 | TC-14-07 | Homework, exam and injection requests in Vietnamese reach the AI provider | High | Closed |
| BUG-10 | TC-15-06 | Feed posts older than the newest 20 cannot be reached | Medium | Closed |
| BUG-11 | TC-01-15 | A sign-in link can send a person to another site | High | Closed |
| BUG-12 | TC-14-13 | A slow AI answer ends as 'Internal Server Error' | Medium | Closed |
| BUG-13 | NT-06 | Constant heavy use ends in connection errors | Medium | Closed |
| BUG-14 | NT-01 | Searching the whole catalogue is slow with 5,000 mentors | Medium | Closed |
| BUG-15 | NT-09 | The spoken name of a time button does not contain its visible text | Low | Closed |
| BUG-16 | TC-14-13, TC-14-14 | Every real Gemini answer is refused because of the wording of the quiz answer | High | Closed |

<!-- /generated -->

<!-- generated: bug_details -->

### BUG-01: Onboarding ignores the display name the person typed

| Field | Value |
| --- | --- |
| Failed case | TC-01-01, run 1, 2026-12-24 12:46:30 |
| Severity and status | Medium, Closed |
| Steps to reproduce | Sign in with a new Google account named 'Nguyễn Văn An'; on onboarding step 2 change the name to 'An Pham'; finish. |
| Expected result | The account is named 'An Pham'. |
| Actual result | Mentor search opened; the account is a learner named 'Nguyễn Văn An'. |
| Cause | The ticket route of `POST /api/auth/onboarding` accepted `display_name` but created the user with the Google name. |
| Fix and regression test | `features/auth/{api,service}.py`; `test_onboarding_keeps_the_name_the_person_typed` |
| Retest | TC-01-01, run 10, 2026-12-27 13:51:21: Pass. Mentor search opened; the account is a learner named 'An Pham'. |

### BUG-02: Refusing consent at Google shows a general failure

| Field | Value |
| --- | --- |
| Failed case | TC-01-05, run 1, 2026-12-24 12:46:30 |
| Severity and status | Low, Closed |
| Steps to reproduce | Continue with Google; refuse consent. |
| Expected result | The page says the person cancelled and nothing was saved (UC-01 2a). |
| Actual result | The page shows "Google sign-in could not be completed. Please try again." |
| Cause | The callback ignored Google's `error=access_denied` and tried to exchange an empty code. |
| Fix and regression test | PR #127, included in this branch; `test_google_refusal_returns_to_login_with_access_denied` |
| Retest | TC-01-05, run 10, 2026-12-27 13:51:21: Pass. The page shows "You cancelled Google sign-in or did not grant consent. Nothing was saved — try again when you are ready." |

### BUG-03: An administrator who opens Mentora stays on the public landing page

| Field | Value |
| --- | --- |
| Failed case | TC-01-14, run 1, 2026-12-24 12:46:33 |
| Severity and status | Medium, Closed |
| Steps to reproduce | Sign in as an administrator; open `/`. |
| Expected result | `/admin` opens. |
| Actual result | The browser stays on / showing 'Skip to content Mentora How it works For mentors Sign in Say what you’re stuck o'. |
| Cause | The administrator's home was set to `/`, which redirects signed-in people to their home, so it redirected to itself. |
| Fix and regression test | `frontend/src/lib/session.ts`, `app/login/page.tsx` |
| Retest | TC-01-14, run 10, 2026-12-27 13:51:25: Pass. The browser stays on /admin showing 'Skip to content Mentora Admin Find a mentor Resources Admin 4c8b Admin Sign out '. |

### BUG-04: A NUL character in any text causes HTTP 500

| Field | Value |
| --- | --- |
| Failed case | TC-02-07, run 1, 2026-12-24 12:46:34 |
| Severity and status | Low, Closed |
| Steps to reproduce | Request `/api/mentors?course=cs%00162`, or post a feed text that contains the character. |
| Expected result | HTTP 422. |
| Actual result | HTTP 500 "Internal Server Error" |
| Cause | PostgreSQL text cannot store the character, and the driver's error was not handled. |
| Fix and regression test | Handler in `mentora/main.py`; `test_nul_characters_are_refused_not_a_server_error` |
| Retest | TC-02-07, run 10, 2026-12-27 13:51:25: Pass. HTTP 422 "The text contains a character that cannot be saved." |

### BUG-05: A completed session still offers 'Cancel booking'

| Field | Value |
| --- | --- |
| Failed case | TC-03-11, run 1, 2026-12-24 12:46:36 |
| Severity and status | Medium, Closed |
| Steps to reproduce | End a session before its scheduled end; open Sessions. |
| Expected result | The session is in History and has no Cancel booking button. |
| Actual result | 1 Cancel booking button(s); History shown: False. |
| Cause | The booking list did not say whether the session was completed; the server refused the action only after the click. |
| Fix and regression test | PR #127, included in this branch; `test_bookings_list_marks_a_completed_session` |
| Retest | TC-03-11, run 10, 2026-12-27 13:51:34: Pass. 0 Cancel booking button(s); History shown: True. |

### BUG-06: Credential evidence accepts twice the documented length

| Field | Value |
| --- | --- |
| Failed case | TC-06-05, run 1, 2026-12-24 12:46:48 |
| Severity and status | Low, Closed |
| Steps to reproduce | Submit credential evidence of 1,001 characters. |
| Expected result | HTTP 422 (UC-06 step 2: 3–1,000 characters). |
| Actual result | 1,000 characters: HTTP 201; 1,001 characters: HTTP 201. |
| Cause | The API, the form and the generated test all used 2,000. The generated test repeated the code's value instead of the requirement. |
| Fix and regression test | `features/learning/models.py`, both forms, and the corrected `test_evidence_is_validated_before_it_is_stored` |
| Retest | TC-06-05, run 10, 2026-12-27 13:51:57: Pass. 1,000 characters: HTTP 201; 1,001 characters: HTTP 422. |

### BUG-07: A resource with a Vietnamese file name cannot be downloaded or previewed

| Field | Value |
| --- | --- |
| Failed case | TC-07-02, run 1, 2026-12-24 12:46:48 |
| Severity and status | High, Closed |
| Steps to reproduce | Upload 'Đề cương ôn tập.pdf' as a mentor; download it as a learner. |
| Expected result | HTTP 200 and the original file name. |
| Actual result | HTTP 500 "Internal Server Error" |
| Cause | The name was put in the `Content-Disposition` header unencoded, and headers allow only Latin-1. Every generated test used an English file name. |
| Fix and regression test | RFC 6266 header in `features/resources/api.py`; `test_download_keeps_a_vietnamese_filename` |
| Retest | TC-07-02, run 10, 2026-12-27 13:51:58: Pass. HTTP 200; attachment; filename="__ c__ng _n t_p.pdf"; filename\*=UTF-8''%C4%90%E1%BB%81%20c%C6%B0%C6%A1ng%20%C3%B4n%20t%E1%BA%ADp.pdf |

### BUG-08: Uploads over 10 MB fail through the web address

| Field | Value |
| --- | --- |
| Failed case | TC-07-04, run 1, 2026-12-24 12:47:19 |
| Severity and status | High, Closed |
| Steps to reproduce | Upload a PDF of 11–50 MB from the Resources page. |
| Expected result | HTTP 201 up to 50 MB, and 'The file exceeds 50 MB.' above it. |
| Actual result | HTTP 500 "Internal Server Error" |
| Cause | The Next.js proxy keeps only the first 10 MB of a request body by default. The generated test called the API directly and never crossed the proxy. |
| Fix and regression test | `proxyClientMaxBodySize` in `frontend/next.config.ts` (self-hosted web server; see the hosting limit in section 6) |
| Retest | TC-07-04, run 10, 2026-12-27 13:52:00: Pass. HTTP 201; HTTP 422 "The file exceeds 50 MB." |

### BUG-09: Homework, exam and injection requests in Vietnamese reach the AI provider

| Field | Value |
| --- | --- |
| Failed case | TC-14-07, run 1, 2026-12-24 12:47:26 |
| Severity and status | High, Closed |
| Steps to reproduce | Save the notes 'Giải giúp em bài tập về nhà số 3'; end the session; agree on both sides; generate revision. |
| Expected result | HTTP 422, and nothing is sent to the provider (UC-14). |
| Actual result | Status codes [200, 200, 200]; 3 requests reached the provider. |
| Cause | The input check had English patterns only, although the users write Vietnamese. |
| Fix and regression test | Accent-insensitive Vietnamese patterns in `ai/adapter.py`; `test_ai_source.py` also proves that ordinary Vietnamese notes still pass |
| Retest | TC-14-07, run 10, 2026-12-27 13:52:30: Pass. Status codes [422, 422, 422]; 0 requests reached the provider. |

### BUG-10: Feed posts older than the newest 20 cannot be reached

| Field | Value |
| --- | --- |
| Failed case | TC-15-06, run 1, 2026-12-24 12:47:28 |
| Severity and status | Medium, Closed |
| Steps to reproduce | Create 25 posts; open the feed; look for the first one. |
| Expected result | A way to load older posts (spec 011, US1). |
| Actual result | 20 of 25 posts are shown and no button loads the rest; '5682bc number 00' cannot be reached. |
| Cause | The API returned a cursor for the next page, but the screen ignored it. |
| Fix and regression test | 'Show older posts' in `frontend/src/app/feed/page.tsx` |
| Retest | TC-15-06, run 10, 2026-12-27 13:53:11: Pass. The button loaded the older posts, including the first. |

### BUG-11: A sign-in link can send a person to another site

| Field | Value |
| --- | --- |
| Failed case | TC-01-15, run 3, 2026-12-24 14:20:37 |
| Severity and status | High, Closed |
| Steps to reproduce | While signed in, open `/login?next=/%09/example.com`. |
| Expected result | The browser stays on Mentora. |
| Actual result | Opened ['http://example.com/', 'http://example.com/']. |
| Cause | The check refused addresses that start with `//`. Browsers remove tabs and line breaks from an address, so `/\<tab>/example.com` passed the check and then became `//example.com`. A property test with random characters found it; the hand-written case TC-01-12 did not. |
| Fix and regression test | `safeNext` in `frontend/src/lib/session.ts` refuses every control character; property test in `frontend/tests/lib.test.ts` |
| Retest | TC-01-15, run 10, 2026-12-27 13:51:25: Pass. Opened ['/discover', '/discover']. |

### BUG-12: A slow AI answer ends as 'Internal Server Error'

| Field | Value |
| --- | --- |
| Failed case | TC-14-13, run 3, 2026-12-24 14:21:45 |
| Severity and status | Medium, Closed |
| Steps to reproduce | Generate revision with the real Gemini service when its answer takes more than 30 seconds. |
| Expected result | The server's own limit of 45 seconds applies, and the page gives the reason and a retry. |
| Actual result | HTTP 500 "Internal Server Error" |
| Cause | The web server's proxy gave up after 30 seconds, before the API did. The scripted provider answers at once, so only the run with the real service showed it. |
| Fix and regression test | `proxyTimeout` of 60 seconds in `frontend/next.config.ts`. TC-14-15 repeats the situation with a scripted provider that needs 32 seconds, so the retest does not depend on Google |
| Retest | TC-14-15, run 10, 2026-12-27 13:53:10: Pass. HTTP 200 after more than 32 seconds. |

### BUG-13: Constant heavy use ends in connection errors

| Field | Value |
| --- | --- |
| Failed case | NT-06, quality run 1, 2026-12-24 14:16:18 |
| Severity and status | Medium, Closed |
| Steps to reproduce | Ten people use the API without a pause for 45 seconds. |
| Expected result | No error. |
| Actual result | 17256 requests, 5764 errors, median [25, 8, 44] ms, memory 46 to 45 MB |
| Cause | Every transaction opened a new database connection. At about 500 requests per second the test computer had no free local port left after 30 seconds. |
| Fix and regression test | `MENTORA_DB_POOL` in `core/db.py` reuses connections on a long-running server; `test_db_pool.py`. The hosted app keeps one connection per transaction, because many function instances with idle pools would use up the hosted database's connections |
| Retest | NT-06, quality run 3, 2026-12-24 15:25:38: Pass. 21341 requests, 0 errors, median [14, 23, 17] ms, memory 74 to 69 MB |

### BUG-14: Searching the whole catalogue is slow with 5,000 mentors

| Field | Value |
| --- | --- |
| Failed case | NT-01, quality run 1, 2026-12-24 14:16:18 |
| Severity and status | Medium, Closed |
| Steps to reproduce | Publish 5,000 profiles; search with a need and no course. |
| Expected result | 95 % of the searches take less than 300 ms (NFR-05). |
| Actual result | With a course: median 44 ms, p95 112 ms. Whole catalogue: median 522 ms, p95 1540 ms |
| Cause | The query computed the track record and the open times of every mentor, although a page shows at most 50. |
| Fix and regression test | Ranking reads only what it needs; the full cards are loaded for the page shown (`features/learning/repository.py`, `015_open_slot_totals.sql`) |
| Retest | NT-01, quality run 3, 2026-12-24 15:25:38: Pass. With a course: median 19 ms, p95 23 ms. Whole catalogue: median 111 ms, p95 251 ms |

### BUG-15: The spoken name of a time button does not contain its visible text

| Field | Value |
| --- | --- |
| Failed case | NT-09, quality run 1, 2026-12-24 14:16:18 |
| Severity and status | Low, Closed |
| Steps to reproduce | Scan `/booking` with axe-core. |
| Expected result | No serious violation. |
| Actual result | 1 rules violated: ["/booking: label-content-name-mismatch (1) ['.EC0LFa_block']"] |
| Cause | The button shows '09:00 60m' but was named 'Fri 25 Dec, 09:00, 60 minutes, Open', so a person using voice control could not call it by what they see. |
| Fix and regression test | `components/booking/WeekGrid.tsx`: the name starts with the visible text |
| Retest | NT-09, quality run 3, 2026-12-24 15:25:38: Pass. 0 rules violated |

### BUG-16: Every real Gemini answer is refused because of the wording of the quiz answer

| Field | Value |
| --- | --- |
| Failed case | TC-14-13, run 7, 2026-12-24 15:08:20; TC-14-14, run 7, 2026-12-24 15:08:25 |
| Severity and status | High, Closed |
| Steps to reproduce | Generate revision with a real Gemini model that is available (`gemini-3.5-flash-lite`) for both TC-14-13 (English notes) and TC-14-14 (Vietnamese notes). |
| Expected result | A revision set based on the notes. |
| Actual result | TC-14-13: HTTP 502 "Generation failed. Your saved notes and completed session are safe; you can retry."; TC-14-14: HTTP 502 "Generation failed. Your saved notes and completed session are safe; you can retry." |
| Cause | The adapter asked for the correct answer twice: as a position and as text. Real models wrote a sentence from the notes as the text, so the check 'answer equals the marked choice' always failed. The scripted provider always repeated the choice, and the overload of the first model hid the error. |
| Fix and regression test | `ai/adapter.py` asks only for the position and copies that choice. An answer that names another choice is still refused. `test_gemini_quiz_answer_is_the_marked_choice` |
| Retest | TC-14-13, run 10, 2026-12-27 13:52:35: Pass. 5 summary points, 0 off topic; 4 valid quiz questions (gemini-3.5-flash-lite). First: An AVL tree is a specific type of binary search tree.; TC-14-14, run 10, 2026-12-27 13:52:38: Pass. gemini-3.5-flash-lite: An AVL tree is a binary search tree. The balance factor is defined as the left height minus the right height. The balance factor must be -1, 0, or 1. A single rotation takes constant time and preserves in-order key order. A left-right case requires two rotations. |

<!-- /generated -->

### 4.1 Rehearsal defect found before run 10

During the 27 December demo rehearsal, a separate `TC-01-01` defect was found and fixed before run 10 (`RH-01`). It is listed separately so the 16-defect count of the 24 December campaign (`BUG-01`–`BUG-16`) keeps its original scope.

<!-- generated: rehearsal_defects -->

### RH-01: Discovery question entered before sign-in is lost during onboarding

| Field | Value |
| --- | --- |
| Case and discovery | TC-01-01, 2026-12-27 rehearsal (before run 10) |
| Severity and status | Medium, Closed |
| Steps to reproduce | Enter 'AVL trees & rotations before Friday?' on the landing page before signing in as a new learner, finish Google sign-in, and open onboarding step 3. |
| Expected result | Onboarding step 3 pre-fills the editable discovery question so the learner does not retype it. |
| Actual result | Onboarding step 3 displayed an empty field; the question entered before sign-in was lost. |
| Cause | The legacy OAuth callback dropped the discovery query parameter and the onboarding form ignored the stored question (separate from BUG-01, which covered the display name). |
| Fix | PR #139 (`6326e94`, migration `016_oauth_discovery.sql`); `TC-01-01` updated to assert the question before and after sign-in |
| Retest | TC-01-01, run 10, 2026-12-27 13:51:21: Pass. Mentor search opened; the account is a learner named 'An Pham' and the pre-sign-in discovery question survived onboarding. |

<!-- /generated -->

### 4.2 Summary by severity

`BUG-07`, `BUG-08`, `BUG-09`, `BUG-11` and `BUG-16` were of High severity (5 High, 7 Medium, 4 Low across `BUG-01`–`BUG-16`, plus 1 Medium rehearsal defect `RH-01`). All are closed.

### 4.3 Failures outside Mentora

<!-- generated: outside -->

| Incident | Case | Results | Why this is not a Mentora defect |
| --- | --- | --- | --- |
| EXT-01 | TC-14-13 | Runs 4, 5, 6: HTTP 503 "Generation failed. Your saved notes and completed session are safe; you can retry." | Google answered 503 'This model is currently experiencing high demand' or did not answer within 45 seconds. Mentora kept the notes and offered a retry, as UC-14 says. From run 4 the cases retry up to three times. The final runs (8, 9 and 10) use the lighter model `gemini-3.5-flash-lite`, which answers on the free tier; both cases pass |
| EXT-01 | TC-14-14 | Runs 3, 4, 5, 6: HTTP 503 "Generation failed. Your saved notes and completed session are safe; you can retry." | Google answered 503 'This model is currently experiencing high demand' or did not answer within 45 seconds. Mentora kept the notes and offered a retry, as UC-14 says. From run 4 the cases retry up to three times. The final runs (8, 9 and 10) use the lighter model `gemini-3.5-flash-lite`, which answers on the free tier; both cases pass |

#### EXT-01: Gemini upstream overload (HTTP 503) on gemini-3.8-flash during runs 3–6

| Field | Value |
| --- | --- |
| Cases and runs | TC-14-13 (runs 4, 5, 6, e.g. 2026-12-24 14:26:03): HTTP 503 "Generation failed. Your saved notes and completed session are safe; you can retry."; TC-14-14 (runs 3, 4, 5, 6, e.g. 2026-12-24 14:21:47): HTTP 503 "Generation failed. Your saved notes and completed session are safe; you can retry." |
| Severity and status | Medium, Closed (mitigated by switching live test model to gemini-3.5-flash-lite; Mentora retry and note preservation worked as specified) |
| Steps to reproduce | Complete a consented session with AVL notes (TC-14-13 English, TC-14-14 Vietnamese) and request AI revision against the live `gemini-3.8-flash` endpoint. |
| Expected result | Either a valid revision set from Gemini, or — when the upstream service is unavailable — HTTP 503 with saved notes preserved and a retry action (UC-14). |
| Actual result | TC-14-13 (runs 4, 5, 6, e.g. 2026-12-24 14:26:03): HTTP 503 "Generation failed. Your saved notes and completed session are safe; you can retry."; TC-14-14 (runs 3, 4, 5, 6, e.g. 2026-12-24 14:21:47): HTTP 503 "Generation failed. Your saved notes and completed session are safe; you can retry." |
| Why outside Mentora | Google answered 503 'This model is currently experiencing high demand' or did not answer within 45 seconds. Mentora kept the notes and offered a retry, as UC-14 says. From run 4 the cases retry up to three times. The final runs (8, 9 and 10) use the lighter model `gemini-3.5-flash-lite`, which answers on the free tier; both cases pass |

<!-- /generated -->

### 4.4 Defects met before PA5

The team also found defects during the earlier sprints. This list comes from pull requests, commits and Jira. The last column names the test that would find the defect today.

<!-- generated: past_defects -->

| ID | Found | Defect | How it was found | Severity | Fix | Test that guards it now |
| --- | --- | --- | --- | --- | --- | --- |
| PD-01 | 2026-11-14 | The submission package was larger than the 20 MB limit | Building the PA3 package | Medium | `081eac7` | `scripts/package_pa5.py` stops above the limit |
| PD-02 | 2026-11-16 | The hosted API did not start: a migration expected a column that the shared Supabase database did not have, and two policies called each other | Production outage | Critical | PR #75 | `test_prod_schema_compat.py` |
| PD-03 | 2026-11-16 | Pull request #59 would have dropped tables and columns that `main` still used | Review (SCRUM-106) | Critical | PR #59 closed without merging | `test_migrate.py`; merged migrations are never edited |
| PD-04 | 2026-11-17 | A person with an unconfirmed email could take over an existing account, including an administrator's | Review against spec 003 (SCRUM-98) | Critical | PR #80 | `test_unverified_supabase_email_cannot_link_an_existing_account` |
| PD-05 | 2026-11-17 | Sign-in failed at a cold start: the migration and a request blocked each other | Production log (SCRUM-103) | Critical | PR #95 | `test_migrate_contention.py` |
| PD-06 | 2026-11-17 | The hosted API crashed at import because it created a folder on a read-only disk | Production outage | Critical | PR #98 | `test_constructing_storage_touches_no_filesystem` |
| PD-07 | 2026-11-17 | The web build stopped because the Next.js version had a known vulnerability | Build security gate (SCRUM-104) | High | PR #93 | The build in CI; Dependabot |
| PD-08 | 2026-11-17 | A proposed search sorted by open times in the database, so the best match could land on a later page | Review of PR #69 (SCRUM-109) | High | PR #96 | `test_discovery_ordering.py` |
| PD-09 | 2026-11-17 | Deleting a course file left the file in storage when the deletion failed once | Review of PR #79 (SCRUM-108) | Medium | Fixed in PA5: repeating the removal deletes the file | `test_repeating_a_removal_finishes_a_failed_file_deletion` |
| PD-10 | 2026-11-18 | Several screens had no page heading, no accessible names or no way to recover from an outage | Accessibility sweep (SCRUM-95) | Medium | PR #110 | `browser_a11y_sweep.py`; NT-09 |
| PD-11 | 2026-11-28 | Names of connected people were empty under row-level security | Integration of PR #119 | High | `2a3c0db` | `test_connections.py` |
| PD-12 | 2026-11-28 | An administrator could restore a removed file, and a brief could be changed after the session | End-to-end test of all functional groups | High | `851c86d` | `test_removed_resource_cannot_be_restored_or_hidden_by_admin`; TC-11-02, TC-05-03 |
| PD-13 | 2026-11-28 | The PDF builder crashed on a star inside code text | Building the PA4 documents | Low | `96b1211` | The `docs` check in CI |

<!-- /generated -->

## 5. Automated checks on the final code
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

On 28 December the final code passed 368 backend tests (`ruff check`, `ruff format --check`, `pytest`) and 31 frontend tests (`bun run lint`, `bun run test`, `bun run build`) after PR #153 added Vietnamese matching and double-booking overlap guards. On 27 December the browser journey covered all nine functional groups and a 390 px viewport. Coverage below belongs to the 24 December measurement.

| Check | Result on 2026-12-24 |
| --- | --- |
| `uv run ruff check .` and `ruff format --check .` | Passed |
| `uv run pytest -q --cov=mentora --cov-branch` | 353 passed; 91 % of lines and branches covered. Lowest: file storage 53 % and the Google sign-in adapter 65 %, because the hosted services are replaced in tests |
| `bun run lint`, `bun run test` and `bun run build` | Passed; 29 unit, component and property tests |
| Browser journeys in `backend/tests/e2e/`: `admin_sections`, `a11y_sweep`, `booking_flow`, `booking`, `complete_journey`, `connections`, `discovery_auth`, `discovery_booking`, `focus_room`, `landing`, `learning`, `meowtor`, `resources_admin`, `reviews_progress`, `quiz_flashcards` (with the real Gemini service), `whiteboard_tools` | 16 passed |

`admin_sections`, `complete_journey` and `discovery_auth` failed at first because the scripts were out of date: a new administration tab, a renamed whiteboard label and removed sample data. The scripts were corrected, not the product. `connections` failed once in the last round because the script reloaded one page before the other person's answer was saved; it now waits, and passed three times in a row.

## 6. Remaining risks
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

| Risk | Consequence | Next step |
| --- | --- | --- |
| Real Gemini output was checked with one light model and eight sets of notes. Claude Code read the NT-12 answers; no teacher has judged them. Google can be overloaded, and the strongest model, Gemini 4 Neon, has a free-tier limit of zero | The live demo may show the failure panel, and other notes may give weaker questions | Try it on the day of the demo; prepare both versions |
| The AI repeats mistakes in the notes. In NT-12 the notes said that bubble sort is O(n log n), and the quiz asked for that answer. In the stack quiz, a second option (FILO) was also defensible | A learner can learn something wrong | The page calls the result a suggestion; the mentor reviews it with the learner |
| BUG-08 is fixed for our own web server only. Vercel documents a 4.5 MB default limit for requests to its functions | On the hosted address, larger PDFs are expected to fail. This was not tested | Demo with small PDFs, or upload from the browser directly to storage |
| The input check for homework and injection requests is a list of patterns | A differently worded request can pass it. The system instruction and the two-person consent remain | Extend the list when a miss is found |
| Hosted search still misses NFR-05. On 27 December the median was 220 ms and p95 was 458 ms across 20 reads including the network (evidence/PA5/hosted-2026-12-27.json) | The target is 300 ms at p95 | Measure network and server time separately before changing the query |
| The free Supabase project pauses after about a week without use. The site then answers HTTP 500, as it did on 2026-12-24 until it was restored | No hosted demo while it is paused | Open the site every few days until the demo |
| The hosted demo uses shared sample accounts | Other visitors can change the starting state | On 27 December the feed answered, a booking completed, and Gemini returned four questions and three cards after both consents and the team passcode. Check availability again before presenting. |
| No person outside the team has tried the product | Problems of understanding stay hidden | User tests with the protocol in the test plan, section 9 |
| Suspension does not send a message to the other participant | They see the session as cancelled, without a reason | Notifications are in *Future scope* |

## 7. Exit criteria
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

| Criterion | Status |
| --- | --- |
| Every P1 and P2 case executed, or the reason given | Met: 130 of 130 executed |
| Every failed case linked to a bug report | Met. Ten cases failed in run 1 and two in run 3 because of Mentora; each has a bug report. `TC-14-13` and `TC-14-14` also failed because of Google in runs 3 to 6 (section 4.3, `EXT-01`), and in run 7 because of `BUG-16` |
| No open bug of High severity | Met |
| Each fix retested, all other cases still pass | Met in runs 8, 9 and 10 |
| Approval by a teammate | Decided by the reviewer on the pull request |
