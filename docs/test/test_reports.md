# Test Report
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

This report records the PA5 test campaign: what was executed, what failed, and what was fixed. The plan is in [`test_plan.md`](test_plan.md) and the cases are in [`test_cases.md`](test_cases.md). Earlier reports (PA1 baseline and the PA4 rehearsal) are in Git history and in [`acceptance-report.md`](acceptance-report.md).

## 1. Result
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

<!-- generated: runs -->

| Run | Commit | Executed (UTC+7) | Cases | Pass | Fail | Not run |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | af7ecb6 | 2026-12-24 12:46:30 to 12:47:28 | 121 | 109 | 10 | 2 |
| 2 | 295a9f1 | 2026-12-24 12:59:00 to 12:59:49 | 128 | 126 | 0 | 2 |

<!-- /generated -->

- **Run 1** tested `main` before any change. Ten cases failed, and each is linked to a bug report in section 4.
- **Run 2** tested the same cases after the fixes, plus the seven cases of UC-16, which was built between the runs. Every executed case passed, so all ten bugs are closed.
- **Two cases were not executed.** TC-14-13 and TC-14-14 call the real Gemini service, which costs money and needs a team member's approval. The other twelve AI cases use a scripted provider: they prove what Mentora does, not how good Gemini's text is.

The cases were executed by the script in `backend/tests/campaign/`, started by Lam Chi Hao with Claude Code. The script compares each result with the expected one and records what it observed. The raw records are `evidence/PA5/run-1.json` and `run-2.json`.

## 2. Summary per feature
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

<!-- generated: summary -->

| Feature | Cases | Run 1 pass | Run 1 fail | Run 2 pass | Run 2 fail | Not run |
| --- | --- | --- | --- | --- | --- | --- |
| UC-01 Sign in, onboard and sign out | 14 | 11 | 3 | 14 | 0 | 0 |
| UC-02 Discover and compare mentors | 11 | 10 | 1 | 11 | 0 | 0 |
| UC-03 Book and manage a session | 14 | 13 | 1 | 14 | 0 | 0 |
| UC-04 Collaborate in the study room | 8 | 8 | 0 | 8 | 0 | 0 |
| UC-05 End the session | 4 | 4 | 0 | 4 | 0 | 0 |
| UC-06 Publish profile, credentials and open times | 5 | 4 | 1 | 5 | 0 | 0 |
| UC-07 Share and access course resources | 10 | 8 | 2 | 10 | 0 | 0 |
| UC-08 Rate and review the mentor | 10 | 10 | 0 | 10 | 0 | 0 |
| UC-09 Track study progress | 3 | 3 | 0 | 3 | 0 | 0 |
| UC-10 Verify mentor credentials | 4 | 4 | 0 | 4 | 0 | 0 |
| UC-11 Moderate resources and manage the catalogue | 4 | 4 | 0 | 4 | 0 | 0 |
| UC-12 Request and answer a mentor connection | 11 | 11 | 0 | 11 | 0 | 0 |
| UC-13 Write a pre-session brief | 3 | 3 | 0 | 3 | 0 | 0 |
| UC-14 Generate and use AI revision | 14 | 11 | 1 | 12 | 0 | 2 |
| UC-15 Take part in the study feed | 6 | 5 | 1 | 6 | 0 | 0 |
| UC-16 Suspend and restore an account | 7 | 0 | 0 | 7 | 0 | 0 |
| Total: 16 features | 128 | 109 | 10 | 126 | 0 | 2 |

<!-- /generated -->

## 3. Execution record
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

The date is the date of run 2. Run 1 was executed on the same day; its times are in `evidence/PA5/run-1.json`. A dash means that the case did not exist in that run.

<!-- generated: record -->

### UC-01 Sign in, onboard and sign out

| ID | Date | Run 1 | Run 2 | Actual result in run 2 |
| --- | --- | --- | --- | --- |
| TC-01-01 | 2026-12-24 | Fail | Pass | Mentor search opened; the account is a learner named 'An Pham'. |
| TC-01-02 | 2026-12-24 | Pass | Pass | HTTP 201; role mentor, status active. |
| TC-01-03 | 2026-12-24 | Pass | Pass | Signed in; /learn opened with no onboarding. |
| TC-01-04 | 2026-12-24 | Pass | Pass | HTTP 422 "Input should be 'learner' or 'mentor'"; administrators unchanged (1). |
| TC-01-05 | 2026-12-24 | Fail | Pass | The page shows "You cancelled Google sign-in or did not grant consent. Nothing was saved — try again when you are ready." |
| TC-01-06 | 2026-12-24 | Pass | Pass | HTTP 302 to /login?error=invalid_state; no cookie set. |
| TC-01-07 | 2026-12-24 | Pass | Pass | HTTP 409 "This sign-up expired or was already used. Sign in again." |
| TC-01-08 | 2026-12-24 | Pass | Pass | Step 2 stays open and shows "Enter the name other people will see." |
| TC-01-09 | 2026-12-24 | Pass | Pass | "Your session expired. Sign in again to continue where you left off." at /login?next=%2Fbooking%3Fcourse%3Dcs162&reason=expired |
| TC-01-10 | 2026-12-24 | Pass | Pass | 9 requests: /bookings 401, /slots 401, /mentors 401, /connections 401, /progress 401, /reviews/eligible 401, /resources 401, /feed 401, /admin/credentials 401 |
| TC-01-11 | 2026-12-24 | Pass | Pass | Old cookie: HTTP 401 "Your session expired. Select your account again."; second device: HTTP 200. |
| TC-01-12 | 2026-12-24 | Pass | Pass | Opened /discover on Mentora. |
| TC-01-13 | 2026-12-24 | Pass | Pass | HTTP 302 to /login?error=account_exists |
| TC-01-14 | 2026-12-24 | Fail | Pass | The browser stays on /admin showing 'Skip to content Mentora Admin Find a mentor Resources Admin 0af7 Admin Sign out '. |

### UC-02 Discover and compare mentors

| ID | Date | Run 1 | Run 2 | Actual result in run 2 |
| --- | --- | --- | --- | --- |
| TC-02-01 | 2026-12-24 | Pass | Pass | Order correct; (course, need) points [(60, 30), (60, 0)]. |
| TC-02-02 | 2026-12-24 | Pass | Pass | Score 60 before and 70 after publishing. |
| TC-02-03 | 2026-12-24 | Pass | Pass | 0 results; HTTP 404 "Mentor profile not found." |
| TC-02-04 | 2026-12-24 | Pass | Pass | The empty state and Start over are shown; course field keeps 'ZZZ999'. |
| TC-02-05 | 2026-12-24 | Pass | Pass | 500 characters: HTTP 200; 501 characters: HTTP 422. |
| TC-02-06 | 2026-12-24 | Pass | Pass | HTTP 200 with 0 mentors; HTTP 200. |
| TC-02-07 | 2026-12-24 | Fail | Pass | HTTP 422 "The text contains a character that cannot be saved." |
| TC-02-08 | 2026-12-24 | Pass | Pass | 5 different mentors over 3 pages. |
| TC-02-09 | 2026-12-24 | Pass | Pass | The card shows "Grades not checked yet". |
| TC-02-10 | 2026-12-24 | Pass | Pass | HTTP 404 "Mentor profile not found."; HTTP 404 "Mentor profile not found." |
| TC-02-11 | 2026-12-24 | Pass | Pass | 1 mentor returned, level high_school. |

### UC-03 Book and manage a session

| ID | Date | Run 1 | Run 2 | Actual result in run 2 |
| --- | --- | --- | --- | --- |
| TC-03-01 | 2026-12-24 | Pass | Pass | Booked with links ['Open the study room', 'Add to calendar (.ics)']; the booking is listed after reload. |
| TC-03-02 | 2026-12-24 | Pass | Pass | HTTP 200; 600 seconds remain. |
| TC-03-03 | 2026-12-24 | Pass | Pass | Listed as 'held' with no learner name; HTTP 409 "Another learner is holding this slot. Choose another time." |
| TC-03-04 | 2026-12-24 | Pass | Pass | Five races: [[200, 409], [200, 409], [200, 409], [200, 409], [200, 409]]. |
| TC-03-05 | 2026-12-24 | Pass | Pass | HTTP 409 "Your hold expired or is not yours. Select the slot again."; after a new hold HTTP 201 |
| TC-03-06 | 2026-12-24 | Pass | Pass | Status by length: {2: 422, 3: 201, 160: 201, 161: 422, 'spaces': 422}. |
| TC-03-07 | 2026-12-24 | Pass | Pass | HTTP 422 "Value error, Choose a future time including a timezone."; HTTP 409 "This time overlaps your existing availability."; HTTP 201 |
| TC-03-08 | 2026-12-24 | Pass | Pass | HTTP 403 "Only mentors can perform this action."; HTTP 403 "Only learners can perform this action." |
| TC-03-09 | 2026-12-24 | Pass | Pass | Not listed; HTTP 404 "This slot is unavailable."; the connect gate is shown. |
| TC-03-10 | 2026-12-24 | Pass | Pass | The record is 'cancelled'; the other learner's hold: HTTP 200. |
| TC-03-11 | 2026-12-24 | Fail | Pass | 0 Cancel booking button(s); History shown: True. |
| TC-03-12 | 2026-12-24 | Pass | Pass | HTTP 409 "Past sessions cannot be cancelled." |
| TC-03-13 | 2026-12-24 | Pass | Pass | 0 bookings listed; HTTP 404 "Booking not found."; HTTP 404 "Confirmed booking not found." |
| TC-03-14 | 2026-12-24 | Pass | Pass | DTSTART:20261226T055908Z; after cancelling HTTP 404 "Confirmed booking not found." |

### UC-04 Collaborate in the study room

| ID | Date | Run 1 | Run 2 | Actual result in run 2 |
| --- | --- | --- | --- | --- |
| TC-04-01 | 2026-12-24 | Pass | Pass | Saved as version 1; after reload the notes return with 1 drawing. |
| TC-04-02 | 2026-12-24 | Pass | Pass | HTTP 404 "Workspace not found." for all 5 requests |
| TC-04-03 | 2026-12-24 | Pass | Pass | Conflict panel shown, draft kept, history has 2 versions. |
| TC-04-04 | 2026-12-24 | Pass | Pass | Status codes [200, 409]. |
| TC-04-05 | 2026-12-24 | Pass | Pass | HTTP 200, HTTP 422; the room is at version 1. |
| TC-04-06 | 2026-12-24 | Pass | Pass | Status codes [200, 422, 422]. |
| TC-04-07 | 2026-12-24 | Pass | Pass | The mentor's notes appeared after 8 seconds. |
| TC-04-08 | 2026-12-24 | Pass | Pass | HTTP 409 "The booking was cancelled; workspace access is closed."; 1 saved version kept. |

### UC-05 End the session

| ID | Date | Run 1 | Run 2 | Actual result in run 2 |
| --- | --- | --- | --- | --- |
| TC-05-01 | 2026-12-24 | Pass | Pass | The wrap-up shows "Completed 24 Dec, 12:59" and Rate this session. |
| TC-05-02 | 2026-12-24 | Pass | Pass | 'Save some notes first' shown, no End button; HTTP 409 "Save a workspace snapshot before completing the session." |
| TC-05-03 | 2026-12-24 | Pass | Pass | HTTP 409 "Completed notes are read-only."; HTTP 409 "Completed sessions cannot update the pre-session brief."; HTTP 409 "Completed sessions cannot be cancelled." |
| TC-05-04 | 2026-12-24 | Pass | Pass | HTTP 200; the completion time did not change. |

### UC-06 Publish profile, credentials and open times

| ID | Date | Run 1 | Run 2 | Actual result in run 2 |
| --- | --- | --- | --- | --- |
| TC-06-01 | 2026-12-24 | Pass | Pass | Results 1 then 0; the booking is confirmed. |
| TC-06-02 | 2026-12-24 | Pass | Pass | Status codes [200, 422, 422, 422]. |
| TC-06-03 | 2026-12-24 | Pass | Pass | HTTP 403 "Only mentors can publish a teaching profile."; HTTP 403 "Only mentors can submit credentials." |
| TC-06-04 | 2026-12-24 | Pass | Pass | HTTP 201; HTTP 409 "That credential type is already awaiting review."; HTTP 201 |
| TC-06-05 | 2026-12-24 | Fail | Pass | 1,000 characters: HTTP 201; 1,001 characters: HTTP 422. |

### UC-07 Share and access course resources

| ID | Date | Run 1 | Run 2 | Actual result in run 2 |
| --- | --- | --- | --- | --- |
| TC-07-01 | 2026-12-24 | Pass | Pass | Uploaded and listed; download HTTP 200, 51 identical bytes. |
| TC-07-02 | 2026-12-24 | Fail | Pass | HTTP 200; attachment; filename="__ c__ng _n t_p.pdf"; filename\*=UTF-8''%C4%90%E1%BB%81%20c%C6%B0%C6%A1ng%20%C3%B4n%20t%E1%BA%ADp.pdf |
| TC-07-03 | 2026-12-24 | Pass | Pass | HTTP 422 "Only PDF files are accepted."; HTTP 422 "The file is not a PDF."; HTTP 422 "The file is empty."; 0 listed |
| TC-07-04 | 2026-12-24 | Fail | Pass | HTTP 201; HTTP 422 "The file exceeds 50 MB." |
| TC-07-05 | 2026-12-24 | Pass | Pass | HTTP 403 "Only mentors can manage course resources." |
| TC-07-06 | 2026-12-24 | Pass | Pass | HTTP 409 "Publish your mentor profile before uploading." |
| TC-07-07 | 2026-12-24 | Pass | Pass | HTTP 422 "Select a course from the catalogue."; HTTP 422 "Input should be greater than or equal to 1"; HTTP 422 "Input should be less than or equal to 52" |
| TC-07-08 | 2026-12-24 | Pass | Pass | HTTP 201; HTTP 409 "You have already reported this resource."; HTTP 201 |
| TC-07-09 | 2026-12-24 | Pass | Pass | 2: 422, 1,001: 422, 1,000: 201. |
| TC-07-10 | 2026-12-24 | Pass | Pass | HTTP 404 "Resource not found."; HTTP 204; HTTP 404 "Resource not found." |

### UC-08 Rate and review the mentor

| ID | Date | Run 1 | Run 2 | Actual result in run 2 |
| --- | --- | --- | --- | --- |
| TC-08-01 | 2026-12-24 | Pass | Pass | Saved; averages (5.0, 4.0, 3.0), overall 4.0, 1 review. |
| TC-08-02 | 2026-12-24 | Pass | Pass | HTTP 409 "This session already has a review." |
| TC-08-03 | 2026-12-24 | Pass | Pass | Status codes [201, 409]; 1 review stored. |
| TC-08-04 | 2026-12-24 | Pass | Pass | Status codes [422, 422, 422]. |
| TC-08-05 | 2026-12-24 | Pass | Pass | 2,001: HTTP 422; 2,000: HTTP 201. |
| TC-08-06 | 2026-12-24 | Pass | Pass | HTTP 409 "Complete the study session before leaving a review." |
| TC-08-07 | 2026-12-24 | Pass | Pass | HTTP 409 "A cancelled session cannot be reviewed." |
| TC-08-08 | 2026-12-24 | Pass | Pass | HTTP 403 "Only learners can review a session." |
| TC-08-09 | 2026-12-24 | Pass | Pass | HTTP 404 "Booking not found."; 0 sessions waiting. |
| TC-08-10 | 2026-12-24 | Pass | Pass | 2 reviews, overall 3.5. |

### UC-09 Track study progress

| ID | Date | Run 1 | Run 2 | Actual result in run 2 |
| --- | --- | --- | --- | --- |
| TC-09-01 | 2026-12-24 | Pass | Pass | (sessions, hours, topics): learner (1, 1.0, 1), mentor (1, 1.0, 1). |
| TC-09-02 | 2026-12-24 | Pass | Pass | 'Nothing completed yet' and the mentor-search link are shown. |
| TC-09-03 | 2026-12-24 | Pass | Pass | 0 sessions, 0 topics. |

### UC-10 Verify mentor credentials

| ID | Date | Run 1 | Run 2 | Actual result in run 2 |
| --- | --- | --- | --- | --- |
| TC-10-01 | 2026-12-24 | Pass | Pass | Removed from the queue; 1 audit record; the card shows 'Grades checked'. |
| TC-10-02 | 2026-12-24 | Pass | Pass | HTTP 409 "This credential was already reviewed; decisions are not overwritten." |
| TC-10-03 | 2026-12-24 | Pass | Pass | HTTP 422 "String should have at least 3 characters"; the claim is pending. |
| TC-10-04 | 2026-12-24 | Pass | Pass | HTTP 403 "Only administrators can review credentials."; HTTP 403 "Only administrators can review credentials." |

### UC-11 Moderate resources and manage the catalogue

| ID | Date | Run 1 | Run 2 | Actual result in run 2 |
| --- | --- | --- | --- | --- |
| TC-11-01 | 2026-12-24 | Pass | Pass | Hidden: HTTP 404 "Resource not found."; restored: HTTP 200; report resolved. |
| TC-11-02 | 2026-12-24 | Pass | Pass | HTTP 200; HTTP 409 "Removed resources cannot be hidden or restored." |
| TC-11-03 | 2026-12-24 | Pass | Pass | HTTP 201; HTTP 409 "That course code or name already exists."; HTTP 200; HTTP 422 "Course code cannot be changed." |
| TC-11-04 | 2026-12-24 | Pass | Pass | HTTP 403 "Only administrators can manage resources."; HTTP 403 "Only administrators can manage resources."; HTTP 403 "Only administrators can manage resources." |

### UC-12 Request and answer a mentor connection

| ID | Date | Run 1 | Run 2 | Actual result in run 2 |
| --- | --- | --- | --- | --- |
| TC-12-01 | 2026-12-24 | Pass | Pass | The gate said "Waiting for Mentor 4f05 to accept"; after acceptance the open time is shown. |
| TC-12-02 | 2026-12-24 | Pass | Pass | HTTP 201, then HTTP 200 with the same ID; 1 request listed. |
| TC-12-03 | 2026-12-24 | Pass | Pass | Status codes [200, 200, 200, 200, 201]; 1 request stored. |
| TC-12-04 | 2026-12-24 | Pass | Pass | First 'declined', then 1 request, 'pending'. |
| TC-12-05 | 2026-12-24 | Pass | Pass | HTTP 409 "This connection request has already been answered." |
| TC-12-06 | 2026-12-24 | Pass | Pass | HTTP 404 "Connection not found."; HTTP 404 "Connection not found." |
| TC-12-07 | 2026-12-24 | Pass | Pass | HTTP 403 "Only learners can ask mentors to connect."; HTTP 403 "Only learners can ask mentors to connect." |
| TC-12-08 | 2026-12-24 | Pass | Pass | HTTP 404 "Mentor not found."; HTTP 404 "Mentor not found." |
| TC-12-09 | 2026-12-24 | Pass | Pass | 501: HTTP 422; 500: HTTP 201. |
| TC-12-10 | 2026-12-24 | Pass | Pass | HTTP 204; HTTP 404 "This slot is unavailable."; the booking is confirmed. |
| TC-12-11 | 2026-12-24 | Pass | Pass | HTTP 404 "Slot not found."; 0 bookings. |

### UC-13 Write a pre-session brief

| ID | Date | Run 1 | Run 2 | Actual result in run 2 |
| --- | --- | --- | --- | --- |
| TC-13-01 | 2026-12-24 | Pass | Pass | Saved; the mentor reads 'Pass the midterm'; edit: HTTP 403 "Only the learner can edit the brief." |
| TC-13-02 | 2026-12-24 | Pass | Pass | Status codes [422, 422, 200]. |
| TC-13-03 | 2026-12-24 | Pass | Pass | HTTP 404 "Booking not found." |

### UC-14 Generate and use AI revision

| ID | Date | Run 1 | Run 2 | Actual result in run 2 |
| --- | --- | --- | --- | --- |
| TC-14-01 | 2026-12-24 | Pass | Pass | All four parts and the label are shown (3 plan days); the answer is marked correct; the set survives reload. |
| TC-14-02 | 2026-12-24 | Pass | Pass | HTTP 403 "Both participants must consent before notes are sent to AI."; 0 provider calls. |
| TC-14-03 | 2026-12-24 | Pass | Pass | The provider received: ['Heaps: sift down after pop.']. |
| TC-14-04 | 2026-12-24 | Pass | Pass | The failure panel and 'Study without AI' are shown; the retry produced a revision set. |
| TC-14-05 | 2026-12-24 | Pass | Pass | HTTP 502 "Generation failed. Your saved notes and completed session are safe; you can retry."; 0 sets stored; notes at version 1. |
| TC-14-06 | 2026-12-24 | Pass | Pass | 3 times HTTP 422 "Revision is unavailable. Saved notes and completion are unchanged."; 0 provider calls. |
| TC-14-07 | 2026-12-24 | Fail | Pass | Status codes [422, 422, 422]; 0 requests reached the provider. |
| TC-14-08 | 2026-12-24 | Pass | Pass | HTTP 200 |
| TC-14-09 | 2026-12-24 | Pass | Pass | Three times HTTP 200; then HTTP 429 "Wait a minute before requesting more revision attempts." |
| TC-14-10 | 2026-12-24 | Pass | Pass | HTTP 409 "Source or consent changed during generation. Output was discarded."; 0 sets stored. |
| TC-14-11 | 2026-12-24 | Pass | Pass | HTTP [200, 200]; 1 provider call. |
| TC-14-12 | 2026-12-24 | Pass | Pass | HTTP 409 "Complete the session before generating revision assets." |
| TC-14-13 | — | Not Run | Not Run | Not executed: it needs the paid Gemini service. |
| TC-14-14 | — | Not Run | Not Run | Not executed: it needs the paid Gemini service. |

### UC-15 Take part in the study feed

| ID | Date | Run 1 | Run 2 | Actual result in run 2 |
| --- | --- | --- | --- | --- |
| TC-15-01 | 2026-12-24 | Pass | Pass | Shown; 1 Helpful, 1 reply. |
| TC-15-02 | 2026-12-24 | Pass | Pass | HTTP 403 "Learners post questions; mentors can also post offers and tips."; HTTP 201 |
| TC-15-03 | 2026-12-24 | Pass | Pass | Status codes [201, 422, 422]. |
| TC-15-04 | 2026-12-24 | Pass | Pass | HTTP 404 "Post not found."; HTTP 200; HTTP 404 "Post not found." |
| TC-15-05 | 2026-12-24 | Pass | Pass | Shown as text; the page title is still 'Mentora'. |
| TC-15-06 | 2026-12-24 | Fail | Pass | The button loaded the older posts, including the first. |

### UC-16 Suspend and restore an account

| ID | Date | Run 1 | Run 2 | Actual result in run 2 |
| --- | --- | --- | --- | --- |
| TC-16-01 | 2026-12-24 | — | Pass | "Learner 5876 is suspended. 1 future session was cancelled." The learner sees "This account is suspended. Contact the Mentora team if you think this is a mistake." |
| TC-16-02 | 2026-12-24 | — | Pass | "This account is suspended. Contact the Mentora team if you think this is a mistake." Current-account request: HTTP 401. |
| TC-16-03 | 2026-12-24 | — | Pass | 0 results; HTTP 404 "Mentor profile not found."; 0 times; HTTP 404 "This slot is unavailable." |
| TC-16-04 | 2026-12-24 | — | Pass | 0 cancelled; notes readable; 1 completed session. |
| TC-16-05 | 2026-12-24 | — | Pass | The account is active; the session is cancelled. |
| TC-16-06 | 2026-12-24 | — | Pass | HTTP 403 "Only administrators can manage accounts."; HTTP 403 "Administrator accounts cannot be suspended here."; HTTP 404 "Account not found." |
| TC-16-07 | 2026-12-24 | — | Pass | HTTP 422 "String should have at least 3 characters"; HTTP 409 "This account is already active."; HTTP 200; HTTP 409 "This account is already suspended." |

<!-- /generated -->

### 3.1 Screens recorded during the runs

![Run 1, TC-03-11: a completed session still offers Cancel booking.](evidence/PA5/run-1/TC-03-11-completed-session.png)

*Figure 1. BUG-05 in run 1: the completed session is listed as upcoming, with Cancel booking.*

![Run 2, TC-03-11: the completed session is in History without a cancel action.](evidence/PA5/TC-03-11-completed-session.png)

*Figure 2. The same case in run 2.*

![Run 2, TC-14-01: the generated revision set.](evidence/PA5/TC-14-01-revision.png)

*Figure 3. TC-14-01: the revision set, with the answer marked and the label "Suggestions to review with your mentor".*

![Run 2, TC-14-04: the AI service is down.](evidence/PA5/TC-14-04-ai-outage.png)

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
| Retest | Run 2, 2026-12-24 12:59:00: Pass. Mentor search opened; the account is a learner named 'An Pham'. |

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
| Retest | Run 2, 2026-12-24 12:59:00: Pass. The page shows "You cancelled Google sign-in or did not grant consent. Nothing was saved — try again when you are ready." |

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
| Retest | Run 2, 2026-12-24 12:59:04: Pass. The browser stays on /admin showing 'Skip to content Mentora Admin Find a mentor Resources Admin 0af7 Admin Sign out '. |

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
| Retest | Run 2, 2026-12-24 12:59:04: Pass. HTTP 422 "The text contains a character that cannot be saved." |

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
| Retest | Run 2, 2026-12-24 12:59:08: Pass. 0 Cancel booking button(s); History shown: True. |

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
| Retest | Run 2, 2026-12-24 12:59:20: Pass. 1,000 characters: HTTP 201; 1,001 characters: HTTP 422. |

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
| Retest | Run 2, 2026-12-24 12:59:20: Pass. HTTP 200; attachment; filename="__ c__ng _n t_p.pdf"; filename\*=UTF-8''%C4%90%E1%BB%81%20c%C6%B0%C6%A1ng%20%C3%B4n%20t%E1%BA%ADp.pdf |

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
| Retest | Run 2, 2026-12-24 12:59:21: Pass. HTTP 201; HTTP 422 "The file exceeds 50 MB." |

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
| Retest | Run 2, 2026-12-24 12:59:41: Pass. Status codes [422, 422, 422]; 0 requests reached the provider. |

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
| Retest | Run 2, 2026-12-24 12:59:46: Pass. The button loaded the older posts, including the first. |

<!-- /generated -->

## 5. Automated checks on the final code
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

| Check | Result on 2026-12-24 |
| --- | --- |
| `uv run ruff check .` and `ruff format --check .` | Passed |
| `uv run pytest -q` | 237 passed |
| `bun run lint` and `bun run build` | Passed |
| Browser journeys in `backend/tests/e2e/`: `admin_sections`, `a11y_sweep`, `booking_flow`, `complete_journey`, `connections`, `discovery_auth`, `focus_room`, `landing`, `learning`, `resources_admin`, `reviews_progress` | 11 passed |

`admin_sections`, `complete_journey` and `discovery_auth` failed at first because the scripts were out of date: a new administration tab, a renamed whiteboard label and removed sample data. The scripts were corrected, not the product.

## 6. Remaining risks
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

| Risk | Consequence | Next step |
| --- | --- | --- |
| Real Gemini output has not been validated. The PA4 check (`docs/pa4-implementation/live-gemini-check.json`) ended in provider timeouts | The live demo may show the failure panel instead of a revision set | Approve and run `run.py --live-ai` before the demo |
| BUG-08 is fixed for our own web server only. Vercel documents a 4.5 MB default limit for requests to its functions | On the hosted address, larger PDFs are expected to fail. This was not tested | Demo with small PDFs, or upload from the browser directly to storage |
| The input check for homework and injection requests is a list of patterns | A differently worded request can pass it. The system instruction and the two-person consent remain | Extend the list when a miss is found |
| Suspension does not send a message to the other participant | They see the session as cancelled, without a reason | Notifications are in *Future scope* |

## 7. Exit criteria
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

| Criterion | Status |
| --- | --- |
| Every P1 and P2 case executed, or the reason given | Met: 126 of 128 executed; two wait for approval of a paid call |
| Every failed case linked to a bug report | Met: 10 of 10 |
| No open bug of High severity | Met |
| Each fix retested, all other cases still pass | Met in run 2 |
| Approval by a teammate | Given by the reviewer on the pull request |
