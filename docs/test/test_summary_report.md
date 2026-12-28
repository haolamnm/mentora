# Test Summary Report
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
- **Run 7** repeated only the two cases for the real Gemini service, with the lighter model `gemini-3.5-flash-lite`. The first model, `gemini-3.8-flash`, had been overloaded in every earlier attempt (incident `EXT-01` in [`bug_report.md`](bug_report.md)). The lighter model answered, and showed `BUG-16` on both `TC-14-13` and `TC-14-14`.
- **Run 8** followed that fix. All 130 cases pass, with real answers from Gemini.
- **Run 9** repeats all cases after the learning service was split into one module per functional group. All pass.
- **Run 10** repeated all 130 cases on 27 December against application commit `6326e94` (`run-10.json` records `cc0173f` because a doc-only spec PDF commit landed 96 seconds into the run). `TC-01-01` now checks the discovery question before and after sign-in after the rehearsal fix (`RH-01`). Both live cases (`TC-14-13`, `TC-14-14`) used Gemini 3.5 Flash-Lite; the other provider scenarios use controlled responses.
- The branch was rewritten once to name the co-authors. The table shows the present commit ids; `evidence/PA5/commits.toml` maps them to the recorded ones.
- **Separate non-functional quality campaign (24 December).** Quality runs 1 and 2 measured the non-functional requirements before and after the fixes; three checks failed in quality run 1 (`BUG-13` to `BUG-15`) and all passed in quality run 2. Quality run 3 added backup/restore (`NT-11`) and six live AI note checks (`NT-12`); all passed. Run 10 on 27 December repeated the 130 functional cases and did not re-run the 24 December quality campaign.

Runs 1–9 were executed by the scripts in `backend/tests/campaign/`, started by Lam Chi Hao with Claude Code. The scripts compare each result with the expected one and record what they observed. The raw records are in `evidence/PA5/`.

## Summary per feature
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

Run 10 · 27 December 2026

| Feature | Tests | Passed | Failed | Skipped |
| --- | --- | --- | --- | --- |
| UC-01 Sign in, onboard and sign out | 15 | 15 | 0 | 0 |
| UC-02 Discover and compare mentors | 11 | 11 | 0 | 0 |
| UC-03 Book and manage a session | 14 | 14 | 0 | 0 |
| UC-04 Collaborate in the study room | 8 | 8 | 0 | 0 |
| UC-05 End the session | 4 | 4 | 0 | 0 |
| UC-06 Publish profile, credentials and open times | 5 | 5 | 0 | 0 |
| UC-07 Share and access course resources | 10 | 10 | 0 | 0 |
| UC-08 Rate and review the mentor | 10 | 10 | 0 | 0 |
| UC-09 Track study progress | 3 | 3 | 0 | 0 |
| UC-10 Verify mentor credentials | 4 | 4 | 0 | 0 |
| UC-11 Moderate resources and manage the catalogue | 4 | 4 | 0 | 0 |
| UC-12 Request and answer a mentor connection | 11 | 11 | 0 | 0 |
| UC-13 Write a pre-session brief | 3 | 3 | 0 | 0 |
| UC-14 Generate and use AI revision | 15 | 15 | 0 | 0 |
| UC-15 Take part in the study feed | 6 | 6 | 0 | 0 |
| UC-16 Suspend and restore an account | 7 | 7 | 0 | 0 |
| All 16 use cases | 130 | 130 | 0 | 0 |

## Defect summary
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

| Category | Total | Critical | High | Medium | Low | Open | Closed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| PA5 campaign defects (`BUG-01`–`BUG-16`) | 16 | 0 | 5 | 7 | 4 | 0 | 16 |
| 27 December rehearsal defect (`RH-01`) | 1 | 0 | 0 | 1 | 0 | 0 | 1 |
| Pre-PA5 historical defects (`PD-01`–`PD-13`) | 13 | 5 | 4 | 3 | 1 | 0 | 13 |
| External provider incident (`EXT-01`, outside Mentora) | 1 | 0 | 0 | 1 | 0 | 0 | 1 |

## Automated checks on the final code
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

On 28 December the final code passed 368 backend tests (`ruff check`, `ruff format --check`, `pytest`) and 31 frontend tests (`bun run lint`, `bun run test`, `bun run build`) after PR #153 added Vietnamese matching and double-booking overlap guards. On 27 December the browser journey covered all nine functional groups and a 390 px viewport. Coverage below belongs to the 24 December measurement.

| Check | Result on 2026-12-24 |
| --- | --- |
| `uv run ruff check .` and `ruff format --check .` | Passed |
| `uv run pytest -q --cov=mentora --cov-branch` | 353 passed; 91 % of lines and branches covered. Lowest: file storage 53 % and the Google sign-in adapter 65 %, because the hosted services are replaced in tests |
| `bun run lint`, `bun run test` and `bun run build` | Passed; 29 unit, component and property tests |
| Browser journeys in `backend/tests/e2e/`: `admin_sections`, `a11y_sweep`, `booking_flow`, `booking`, `complete_journey`, `connections`, `discovery_auth`, `discovery_booking`, `focus_room`, `landing`, `learning`, `meowtor`, `resources_admin`, `reviews_progress`, `quiz_flashcards` (with the real Gemini service), `whiteboard_tools` | 16 passed |

`admin_sections`, `complete_journey` and `discovery_auth` failed at first because the scripts were out of date: a new administration tab, a renamed whiteboard label and removed sample data. The scripts were corrected, not the product. `connections` failed once in the last round because the script reloaded one page before the other person's answer was saved; it now waits, and passed three times in a row.
## Remaining risks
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
## Exit criteria
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

| Criterion | Status |
| --- | --- |
| Every P1 and P2 case executed, or the reason given | Met: 130 of 130 executed |
| Every failed case linked to a bug report | Met. Ten cases failed in run 1 and two in run 3 because of Mentora; each has a bug report. `TC-14-13` and `TC-14-14` also failed because of Google in runs 3 to 6 (`EXT-01` in `bug_report.md`), and in run 7 because of `BUG-16` |
| No open bug of High severity | Met |
| Each fix retested, all other cases still pass | Met in runs 8, 9 and 10 |
| Approval by a teammate | Decided by the reviewer on the pull request |
