# Test execution results
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted), Van Phu Duc (AI-assisted)

Run 10 · 27 December 2026 · UTC+7 · application commit `6326e94` (`fix(demo): preserve discovery goals and gate paid revision calls`). All 130 cases ran against the local Next.js, FastAPI and PostgreSQL stack. The Google consent screen was simulated. `TC-14-13` and `TC-14-14` called Gemini 3.5 Flash-Lite. The other provider scenarios used controlled responses. See [`test_reports.md`](test_reports.md) for runs 1–9 and the separate 24 December quality campaign.

The raw evidence file (`evidence/PA5/run-10.json`) records commit `cc0173f` because a documentation-only commit refreshing spec PDFs landed 96 seconds into the run, between TC-01 and TC-04. That commit made no change to application code. The application under test throughout run 10 was `6326e94`.

| Case | Date and time | Status | Actual result |
| --- | --- | --- | --- |
| TC-01-01 | 2026-12-27 13:51:21 | Pass | Mentor search opened; the account is a learner named 'An Pham'. |
| TC-01-02 | 2026-12-27 13:51:21 | Pass | HTTP 201; role mentor, status active. |
| TC-01-03 | 2026-12-27 13:51:21 | Pass | Signed in; /learn opened with no onboarding. |
| TC-01-04 | 2026-12-27 13:51:21 | Pass | HTTP 422 "Input should be 'learner' or 'mentor'"; administrators unchanged (1). |
| TC-01-05 | 2026-12-27 13:51:21 | Pass | The page shows "You cancelled Google sign-in or did not grant consent. Nothing was saved — try again when you are ready." |
| TC-01-06 | 2026-12-27 13:51:21 | Pass | HTTP 302 to /login?error=invalid_state; no cookie set. |
| TC-01-07 | 2026-12-27 13:51:21 | Pass | HTTP 409 "This sign-up expired or was already used. Sign in again." |
| TC-01-08 | 2026-12-27 13:51:22 | Pass | Step 2 stays open and shows "Enter the name other people will see." |
| TC-01-09 | 2026-12-27 13:51:22 | Pass | "Your session expired. Sign in again to continue where you left off." at /login?next=%2Fbooking%3Fcourse%3Dcs162&reason=expired |
| TC-01-10 | 2026-12-27 13:51:22 | Pass | 9 requests: /bookings 401, /slots 401, /mentors 401, /connections 401, /progress 401, /reviews/eligible 401, /resources 401, /feed 401, /admin/credentials 401 |
| TC-01-11 | 2026-12-27 13:51:22 | Pass | Old cookie: HTTP 401 "Your session expired. Select your account again."; second device: HTTP 200. |
| TC-01-12 | 2026-12-27 13:51:22 | Pass | Opened /discover on Mentora. |
| TC-01-13 | 2026-12-27 13:51:22 | Pass | HTTP 302 to /login?error=account_exists |
| TC-01-14 | 2026-12-27 13:51:25 | Pass | The browser stays on /admin showing 'Skip to content Mentora Admin Find a mentor Resources Admin 4c8b Admin Sign out '. |
| TC-01-15 | 2026-12-27 13:51:25 | Pass | Opened ['/discover', '/discover']. |
| TC-02-01 | 2026-12-27 13:51:25 | Pass | Order correct; (course, need) points [(60, 30), (60, 0)]. |
| TC-02-02 | 2026-12-27 13:51:25 | Pass | Score 60 before and 70 after publishing. |
| TC-02-03 | 2026-12-27 13:51:25 | Pass | 0 results; HTTP 404 "Mentor profile not found." |
| TC-02-04 | 2026-12-27 13:51:25 | Pass | The empty state and Start over are shown; course field keeps 'ZZZ999'. |
| TC-02-05 | 2026-12-27 13:51:25 | Pass | 500 characters: HTTP 200; 501 characters: HTTP 422. |
| TC-02-06 | 2026-12-27 13:51:25 | Pass | HTTP 200 with 0 mentors; HTTP 200. |
| TC-02-07 | 2026-12-27 13:51:25 | Pass | HTTP 422 "The text contains a character that cannot be saved." |
| TC-02-08 | 2026-12-27 13:51:26 | Pass | 5 different mentors over 3 pages. |
| TC-02-09 | 2026-12-27 13:51:26 | Pass | The card shows "Grades not checked yet". |
| TC-02-10 | 2026-12-27 13:51:26 | Pass | HTTP 404 "Mentor profile not found."; HTTP 404 "Mentor profile not found." |
| TC-02-11 | 2026-12-27 13:51:26 | Pass | 1 mentor returned, level high_school. |
| TC-03-01 | 2026-12-27 13:51:27 | Pass | Booked with links ['Open the study room', 'Add to calendar (.ics)']; the booking is listed after reload. |
| TC-03-02 | 2026-12-27 13:51:27 | Pass | HTTP 200; 600 seconds remain. |
| TC-03-03 | 2026-12-27 13:51:27 | Pass | Listed as 'held' with no learner name; HTTP 409 "Another learner is holding this slot. Choose another time." |
| TC-03-04 | 2026-12-27 13:51:28 | Pass | Five races: [[200, 409], [200, 409], [200, 409], [200, 409], [200, 409]]. |
| TC-03-05 | 2026-12-27 13:51:28 | Pass | HTTP 409 "Your hold expired or is not yours. Select the slot again."; after a new hold HTTP 201 |
| TC-03-06 | 2026-12-27 13:51:29 | Pass | Status by length: {2: 422, 3: 201, 160: 201, 161: 422, 'spaces': 422}. |
| TC-03-07 | 2026-12-27 13:51:30 | Pass | HTTP 422 "Value error, Choose a future time including a timezone."; HTTP 409 "This time overlaps your existing availability."; HTTP 201 |
| TC-03-08 | 2026-12-27 13:51:31 | Pass | HTTP 403 "Only mentors can perform this action."; HTTP 403 "Only learners can perform this action." |
| TC-03-09 | 2026-12-27 13:51:32 | Pass | Not listed; HTTP 404 "This slot is unavailable."; the connect gate is shown. |
| TC-03-10 | 2026-12-27 13:51:33 | Pass | The record is 'cancelled'; the other learner's hold: HTTP 200. |
| TC-03-11 | 2026-12-27 13:51:34 | Pass | 0 Cancel booking button(s); History shown: True. |
| TC-03-12 | 2026-12-27 13:51:35 | Pass | HTTP 409 "Past sessions cannot be cancelled." |
| TC-03-13 | 2026-12-27 13:51:35 | Pass | 0 bookings listed; HTTP 404 "Booking not found."; HTTP 404 "Confirmed booking not found." |
| TC-03-14 | 2026-12-27 13:51:36 | Pass | DTSTART:20261229T065135Z; after cancelling HTTP 404 "Confirmed booking not found." |
| TC-04-01 | 2026-12-27 13:51:37 | Pass | Saved as version 1; after reload the notes return with 1 drawing. |
| TC-04-02 | 2026-12-27 13:51:39 | Pass | HTTP 404 "Workspace not found." for all 5 requests |
| TC-04-03 | 2026-12-27 13:51:40 | Pass | Conflict panel shown, draft kept, history has 2 versions. |
| TC-04-04 | 2026-12-27 13:51:40 | Pass | Status codes [200, 409]. |
| TC-04-05 | 2026-12-27 13:51:42 | Pass | HTTP 200, HTTP 422; the room is at version 1. |
| TC-04-06 | 2026-12-27 13:51:43 | Pass | Status codes [200, 422, 422]. |
| TC-04-07 | 2026-12-27 13:51:52 | Pass | The mentor's notes appeared after 8 seconds. |
| TC-04-08 | 2026-12-27 13:51:53 | Pass | HTTP 409 "The booking was cancelled; workspace access is closed."; 1 saved version kept. |
| TC-05-01 | 2026-12-27 13:51:53 | Pass | The wrap-up shows "Completed 27 Dec, 13:51" and Rate this session. |
| TC-05-02 | 2026-12-27 13:51:54 | Pass | 'Save some notes first' shown, no End button; HTTP 409 "Save a workspace snapshot before completing the session." |
| TC-05-03 | 2026-12-27 13:51:56 | Pass | HTTP 409 "Completed notes are read-only."; HTTP 409 "Completed sessions cannot update the pre-session brief."; HTTP 409 "Completed sessions cannot be cancelled." |
| TC-05-04 | 2026-12-27 13:51:56 | Pass | HTTP 200; the completion time did not change. |
| TC-06-01 | 2026-12-27 13:51:56 | Pass | Results 1 then 0; the booking is confirmed. |
| TC-06-02 | 2026-12-27 13:51:56 | Pass | Status codes [200, 422, 422, 422]. |
| TC-06-03 | 2026-12-27 13:51:57 | Pass | HTTP 403 "Only mentors can publish a teaching profile."; HTTP 403 "Only mentors can submit credentials." |
| TC-06-04 | 2026-12-27 13:51:57 | Pass | HTTP 201; HTTP 409 "That credential type is already awaiting review."; HTTP 201 |
| TC-06-05 | 2026-12-27 13:51:57 | Pass | 1,000 characters: HTTP 201; 1,001 characters: HTTP 422. |
| TC-07-01 | 2026-12-27 13:51:57 | Pass | Uploaded and listed; download HTTP 200, 51 identical bytes. |
| TC-07-02 | 2026-12-27 13:51:58 | Pass | HTTP 200; attachment; filename="__ c__ng _n t_p.pdf"; filename*=UTF-8''%C4%90%E1%BB%81%20c%C6%B0%C6%A1ng%20%C3%B4n%20t%E1%BA%ADp.pdf |
| TC-07-03 | 2026-12-27 13:51:58 | Pass | HTTP 422 "Only PDF files are accepted."; HTTP 422 "The file is not a PDF."; HTTP 422 "The file is empty."; 0 listed |
| TC-07-04 | 2026-12-27 13:52:00 | Pass | HTTP 201; HTTP 422 "The file exceeds 50 MB." |
| TC-07-05 | 2026-12-27 13:52:00 | Pass | HTTP 403 "Only mentors can manage course resources." |
| TC-07-06 | 2026-12-27 13:52:00 | Pass | HTTP 409 "Publish your mentor profile before uploading." |
| TC-07-07 | 2026-12-27 13:52:00 | Pass | HTTP 422 "Select a course from the catalogue."; HTTP 422 "Input should be greater than or equal to 1"; HTTP 422 "Input should be less than or equal to 52" |
| TC-07-08 | 2026-12-27 13:52:00 | Pass | HTTP 201; HTTP 409 "You have already reported this resource."; HTTP 201 |
| TC-07-09 | 2026-12-27 13:52:00 | Pass | 2: 422, 1,001: 422, 1,000: 201. |
| TC-07-10 | 2026-12-27 13:52:01 | Pass | HTTP 404 "Resource not found."; HTTP 204; HTTP 404 "Resource not found." |
| TC-08-01 | 2026-12-27 13:52:02 | Pass | Saved; averages (5.0, 4.0, 3.0), overall 4.0, 1 review. |
| TC-08-02 | 2026-12-27 13:52:03 | Pass | HTTP 409 "This session already has a review." |
| TC-08-03 | 2026-12-27 13:52:03 | Pass | Status codes [201, 409]; 1 review stored. |
| TC-08-04 | 2026-12-27 13:52:05 | Pass | Status codes [422, 422, 422]. |
| TC-08-05 | 2026-12-27 13:52:05 | Pass | 2,001: HTTP 422; 2,000: HTTP 201. |
| TC-08-06 | 2026-12-27 13:52:07 | Pass | HTTP 409 "Complete the study session before leaving a review." |
| TC-08-07 | 2026-12-27 13:52:07 | Pass | HTTP 409 "A cancelled session cannot be reviewed." |
| TC-08-08 | 2026-12-27 13:52:07 | Pass | HTTP 403 "Only learners can review a session." |
| TC-08-09 | 2026-12-27 13:52:08 | Pass | HTTP 404 "Booking not found."; 0 sessions waiting. |
| TC-08-10 | 2026-12-27 13:52:10 | Pass | 2 reviews, overall 3.5. |
| TC-09-01 | 2026-12-27 13:52:12 | Pass | (sessions, hours, topics): learner (1, 1.0, 1), mentor (1, 1.0, 1). |
| TC-09-02 | 2026-12-27 13:52:12 | Pass | 'Nothing completed yet' and the mentor-search link are shown. |
| TC-09-03 | 2026-12-27 13:52:13 | Pass | 0 sessions, 0 topics. |
| TC-10-01 | 2026-12-27 13:52:15 | Pass | Removed from the queue; 1 audit record; the card shows 'Grades checked'. |
| TC-10-02 | 2026-12-27 13:52:15 | Pass | HTTP 409 "This credential was already reviewed; decisions are not overwritten." |
| TC-10-03 | 2026-12-27 13:52:15 | Pass | HTTP 422 "String should have at least 3 characters"; the claim is pending. |
| TC-10-04 | 2026-12-27 13:52:16 | Pass | HTTP 403 "Only administrators can review credentials."; HTTP 403 "Only administrators can review credentials." |
| TC-11-01 | 2026-12-27 13:52:16 | Pass | Hidden: HTTP 404 "Resource not found."; restored: HTTP 200; report resolved. |
| TC-11-02 | 2026-12-27 13:52:16 | Pass | HTTP 200; HTTP 409 "Removed resources cannot be hidden or restored." |
| TC-11-03 | 2026-12-27 13:52:16 | Pass | HTTP 201; HTTP 409 "That course code or name already exists."; HTTP 200; HTTP 422 "Course code cannot be changed." |
| TC-11-04 | 2026-12-27 13:52:17 | Pass | HTTP 403 "Only administrators can manage resources."; HTTP 403 "Only administrators can manage resources."; HTTP 403 "Only administrators can manage resources." |
| TC-12-01 | 2026-12-27 13:52:19 | Pass | The gate said "Waiting for Mentor c022 to accept"; after acceptance the open time is shown. |
| TC-12-02 | 2026-12-27 13:52:19 | Pass | HTTP 201, then HTTP 200 with the same ID; 1 request listed. |
| TC-12-03 | 2026-12-27 13:52:20 | Pass | Status codes [200, 200, 200, 200, 201]; 1 request stored. |
| TC-12-04 | 2026-12-27 13:52:20 | Pass | First 'declined', then 1 request, 'pending'. |
| TC-12-05 | 2026-12-27 13:52:20 | Pass | HTTP 409 "This connection request has already been answered." |
| TC-12-06 | 2026-12-27 13:52:20 | Pass | HTTP 404 "Connection not found."; HTTP 404 "Connection not found." |
| TC-12-07 | 2026-12-27 13:52:20 | Pass | HTTP 403 "Only learners can ask mentors to connect."; HTTP 403 "Only learners can ask mentors to connect." |
| TC-12-08 | 2026-12-27 13:52:21 | Pass | HTTP 404 "Mentor not found."; HTTP 404 "Mentor not found." |
| TC-12-09 | 2026-12-27 13:52:21 | Pass | 501: HTTP 422; 500: HTTP 201. |
| TC-12-10 | 2026-12-27 13:52:22 | Pass | HTTP 204; HTTP 404 "This slot is unavailable."; the booking is confirmed. |
| TC-12-11 | 2026-12-27 13:52:22 | Pass | HTTP 404 "Slot not found."; 0 bookings. |
| TC-13-01 | 2026-12-27 13:52:23 | Pass | Saved; the mentor reads 'Pass the midterm'; edit: HTTP 403 "Only the learner can edit the brief." |
| TC-13-02 | 2026-12-27 13:52:23 | Pass | Status codes [422, 422, 200]. |
| TC-13-03 | 2026-12-27 13:52:23 | Pass | HTTP 404 "Booking not found." |
| TC-14-01 | 2026-12-27 13:52:25 | Pass | All four parts and the label are shown (3 plan days); the answer is marked correct; the set survives reload. |
| TC-14-02 | 2026-12-27 13:52:26 | Pass | HTTP 403 "Both participants must consent before notes are sent to AI."; 0 provider calls. |
| TC-14-03 | 2026-12-27 13:52:26 | Pass | The provider received: ['Heaps: sift down after pop.']. |
| TC-14-04 | 2026-12-27 13:52:27 | Pass | The failure panel and 'Study without AI' are shown; the retry produced a revision set. |
| TC-14-05 | 2026-12-27 13:52:28 | Pass | HTTP 502 "Generation failed. Your saved notes and completed session are safe; you can retry."; 0 sets stored; notes at version 1. |
| TC-14-06 | 2026-12-27 13:52:29 | Pass | 3 times HTTP 422 "Revision is unavailable. Saved notes and completion are unchanged."; 0 provider calls. |
| TC-14-07 | 2026-12-27 13:52:30 | Pass | Status codes [422, 422, 422]; 0 requests reached the provider. |
| TC-14-08 | 2026-12-27 13:52:31 | Pass | HTTP 200 |
| TC-14-09 | 2026-12-27 13:52:31 | Pass | Three times HTTP 200; then HTTP 429 "Wait a minute before requesting more revision attempts." |
| TC-14-10 | 2026-12-27 13:52:31 | Pass | HTTP 409 "Source or consent changed during generation. Output was discarded."; 0 sets stored. |
| TC-14-11 | 2026-12-27 13:52:32 | Pass | HTTP [200, 200]; 1 provider call. |
| TC-14-12 | 2026-12-27 13:52:32 | Pass | HTTP 409 "Complete the session before generating revision assets." |
| TC-14-13 | 2026-12-27 13:52:35 | Pass | 5 summary points, 0 off topic; 4 valid quiz questions (gemini-3.5-flash-lite). First: An AVL tree is a specific type of binary search tree. |
| TC-14-14 | 2026-12-27 13:52:38 | Pass | gemini-3.5-flash-lite: An AVL tree is a binary search tree. The balance factor is defined as the left height minus the right height. The balance factor must be -1, 0, or 1. A single rotation takes constant time and preserves in-order key order. A left-right case requires two rotations. |
| TC-14-15 | 2026-12-27 13:53:10 | Pass | HTTP 200 after more than 32 seconds. |
| TC-15-01 | 2026-12-27 13:53:11 | Pass | Shown; 1 Helpful, 1 reply. |
| TC-15-02 | 2026-12-27 13:53:11 | Pass | HTTP 403 "Learners post questions; mentors can also post offers and tips."; HTTP 201 |
| TC-15-03 | 2026-12-27 13:53:11 | Pass | Status codes [201, 422, 422]. |
| TC-15-04 | 2026-12-27 13:53:11 | Pass | HTTP 404 "Post not found."; HTTP 200; HTTP 404 "Post not found." |
| TC-15-05 | 2026-12-27 13:53:11 | Pass | Shown as text; the page title is still 'Mentora'. |
| TC-15-06 | 2026-12-27 13:53:11 | Pass | The button loaded the older posts, including the first. |
| TC-16-01 | 2026-12-27 13:53:12 | Pass | "Learner aa30 is suspended. 1 future session was cancelled." The learner sees "This account is suspended. Contact the Mentora team if you think this is a mistake." |
| TC-16-02 | 2026-12-27 13:53:12 | Pass | "This account is suspended. Contact the Mentora team if you think this is a mistake." Current-account request: HTTP 401. |
| TC-16-03 | 2026-12-27 13:53:12 | Pass | 0 results; HTTP 404 "Mentor profile not found."; 0 times; HTTP 404 "This slot is unavailable." |
| TC-16-04 | 2026-12-27 13:53:12 | Pass | 0 cancelled; notes readable; 1 completed session. |
| TC-16-05 | 2026-12-27 13:53:13 | Pass | The account is active; the session is cancelled. |
| TC-16-06 | 2026-12-27 13:53:13 | Pass | HTTP 403 "Only administrators can manage accounts."; HTTP 403 "Administrator accounts cannot be suspended here."; HTTP 404 "Account not found." |
| TC-16-07 | 2026-12-27 13:53:13 | Pass | HTTP 422 "String should have at least 3 characters"; HTTP 409 "This account is already active."; HTTP 200; HTTP 409 "This account is already suspended." |
