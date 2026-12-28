# Bug Report
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

This report lists every defect found during the PA5 system-test campaign (`BUG-01`–`BUG-16`), the separate rehearsal defect fixed before run 10 (`RH-01`), the external Gemini provider overload incident (`EXT-01`), and earlier sprint defects (`PD-01`–`PD-13`). The original 16-defect campaign count stays tied to the 24 December campaign; `RH-01` is recorded separately. All product defects are closed and verified in run 10 or quality run 3.

## 1. PA5 campaign defects (BUG-01 to BUG-16)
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

## 2. Rehearsal defect found before run 10 (RH-01)
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

During the 27 December demo rehearsal, a separate `TC-01-01` defect was found and fixed before run 10. It is tracked here as `RH-01` so the original 16-defect campaign register (`BUG-01`–`BUG-16`) keeps its original scope.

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

## 3. Summary by severity
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

- **PA5 campaign (`BUG-01`–`BUG-16`):** 16 defects — 5 High (`BUG-07`, `BUG-08`, `BUG-09`, `BUG-11`, `BUG-16`), 7 Medium (`BUG-01`, `BUG-03`, `BUG-05`, `BUG-10`, `BUG-12`, `BUG-13`, `BUG-14`), 4 Low (`BUG-02`, `BUG-04`, `BUG-06`, `BUG-15`). All 16 are closed.
- **27 December rehearsal (`RH-01`):** 1 Medium defect, closed and retested in run 10.
- **Pre-PA5 historical (`PD-01`–`PD-13`):** 13 defects — 5 Critical, 4 High, 3 Medium, 1 Low. All 13 are closed.

## 4. External service incidents (outside Mentora)
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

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

## 5. Defects met before PA5
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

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
