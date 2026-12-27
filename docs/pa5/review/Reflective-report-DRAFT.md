# Reflective report · Group 09

**Team working copy.** Edited from the lead’s December 24 account and the four GitHub responses. Keep this copy out of Moodle until the members have checked their own wording and the team has recorded the actual editor and reviewer for each section. The issue-135 sections have been rewritten by the author and are no longer draft. The scorecard is a personal assessment.

## Verification status · 2026-12-27

Checked against the GitHub issue comments and the repository on 2026-12-27. The final version being prepared is `docs/management/reflective_report.md`.

| Source | Status | Use in the final report |
| --- | --- | --- |
| #131 Le Nguyen Anh Tri | Partial: comment posted 24 December; three answers are still coming per #141 (best week and what the team should change, a feature where Spec Kit did not help, and a suggestion for the course) | Posted answers quoted in sections 1 to 5; the three missing answers stay open in #131 until Tri adds them |
| #133 Nguyen Minh Duc | Author's own reply, complete; the section 1 wording now matches the comment ("Tri collected the feedback and polished the UI") | Quoted in sections 1 to 5 |
| #135 Van Phu Duc | Author's own rewrite posted 2026-12-27 15:29 UTC in Vietnamese; translated for the English report | Quoted in sections 1 to 5 |
| #137 Nguyen Pham Tuan Dat | Author's own reply; facts checked against git and docs | Quoted in sections 1 to 5 |
| Lead's 24 December account | Section 5 paragraph is edited from that account and stays for Lam Chi Hao to confirm | Team synthesis uses the account facts; the paragraph is reproduced for him to confirm |
| Section credits in the final report | Performed by all five members; edited by Nguyen Pham Tuan Dat (AI-assisted); reviewer Lam Chi Hao | Lam Chi Hao's review is requested before merge; Van Phu Duc is an author now that his text is included |

## 1. Team experience

The team sat together to try the screens and give feedback during the first week of Sprint 5. Those conversations helped us choose features and work out the system design. The decisions were harder to trace later because we did not record them carefully. Final examinations interrupted the sprint, and the team agreed on 23 December to finish the remaining work.

**Contributor 1** ([#131](https://github.com/haolamnm/mentora/issues/131))

The earlier milestones went smoothly for me because we had few exams. The hardest time is now, because I also have to study for my finals.

**Contributor 2** ([#133](https://github.com/haolamnm/mentora/issues/133))

The best week for me was the first week of Sprint 5 (around 3-9 December). The whole team sat together, tried the new screens and gave feedback face to face. Tri collected the feedback and polished the UI. The hardest week was the middle of December, because of final exams, so little work happened until 23 December. Next time I would create the Jira sprint and write meeting notes earlier, since the Sprint 5 sprint was only created on 24 December.

**Contributor 3** ([#135](https://github.com/haolamnm/mentora/issues/135))

The hardest stretch for me was 10–23 December. Final exams made it nearly impossible to work on the project, and I had to accept that progress would stop until they were done. The best week was 15–17 November, when I delivered the acceptance matrix, the E2E regression suites and the resource-validation test cases in a short concentrated push — all of it merged cleanly. If I could change one thing, I would set an internal test deadline two weeks before the PA deadline, so that exam season cannot block the final testing work the way it did this time.

**Contributor 4** ([#137](https://github.com/haolamnm/mentora/issues/137))

Best: 3–9 December (merged study feed #129, team met to review screens). Hardest: 10–23 December (final exams stopped most work). We should have created the Sprint 5 Jira board and wrote minutes from the start.

## 2. Spec Kit experience

| | Expected | What happened |
| --- | --- | --- |
| Benefit | Fewer misunderstandings between five people | True for connections: the contract was written first, and booking could use it (`specs/008-mentor-connections/`) |
| Benefit | Tests follow from the specification | True: each limit in a use case became a boundary test |
| Benefit | An AI tool gets clear input | True when the limit was a number. A quality such as "fast" or "accessible" was often ignored |
| Limit | Writing takes time | Small features got as much text as large ones |
| Limit | Documents get old | Several specifications were completed after the code. Then they document, but they do not guide |
| Limit | A specification can be wrong | Nobody noticed that search was slow with 5,000 mentors until we measured it (BUG-14) |

**Contributor 1** ([#131](https://github.com/haolamnm/mentora/issues/131))

It helped with connections (008). The spec and API contract were written on 16–18 November, before the backend on 28 November, so the main rule was already clear: a mentor must accept before a learner can book. For the UI polish (#120), I did not write a separate spec. We checked it with screenshots and browser tests instead.

**Contributor 2** ([#133](https://github.com/haolamnm/mentora/issues/133))

One feature where the spec helped me was Google sign-in (`specs/003-auth-identity`). The rules were clear before we started: only learner and mentor are allowed roles, nobody can choose admin, and onboarding is owned by the server. A feature where the spec did not help much was credential evidence. The spec says 3-1,000 characters, but the API, the form and the AI-generated tests all used 2,000. The test copied the value from the code instead of checking the requirement, and the PA5 tests found it later (BUG-06).

**Contributor 3** ([#135](https://github.com/haolamnm/mentora/issues/135))

**Helped:** The workspace and admin access-boundary tests (PR #86). The spec defined exactly who may read whose data, so I could translate every row in the access matrix directly into a Playwright assertion before writing a line of code.

**Did not help:** The quiz and flashcard flow (PRs #104, #118). The spec was written after the UI existed, so it documented what was there rather than guiding what to build. When I found mismatches between the spec and the real page, I had to update both the spec and the test at the same time — double the work.

**Contributor 4** ([#137](https://github.com/haolamnm/mentora/issues/137))

Helped for resources (#85): the spec set the limits before I coded. Did not help for the feed (#129): spec 011 asked for "load more", but the code showed only 20 posts (BUG-10, found in PA5).

## 3. AI tools

The team lead: "I admit that we could not have built this app fully without AI agents."

### 3.1 Expected benefits and limits

| Expected | Result |
| --- | --- |
| More features in less time | Yes. Nine functional groups were connected in two weeks |
| Fewer defects | No. The code came fast, and the defects came with it: 16 were found by the PA5 tests |
| Good tests without effort | Partly. Many tests, but they repeated the assumptions of the code (BUG-06) and used only English data (BUG-07, BUG-09) |
| Non-functional requirements included | Rarely, unless we asked for each one with a number |
| Documents for free | They are quick to write, but long, and each one has to be checked against the code |
| Everybody learns | Only if the person can explain the result. This is a risk for the demo |

### 3.2 Scorecard

From 1 (poor) to 5 (very good). The scores for Gemini 4 Neon and the documents score of Claude Code come from the team lead. Claude Code proposed the other numbers, also for itself, and the team lead left them as they are. The team compares them with the answers to question 3. They are opinions, not measurements. The tools did not get the same tasks, so the table does not prove that one is better.

| Tool | Used for (evidence) | Follows the plan | Code works at first | Thinks of quality requirements | Documents | Overall |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Claude Code with Claude Opus and Sonnet | Architecture, integration, UI, tests (commit trailers; PRs #45–#122, #130) | 5 | 4 | 3 | 3 | 4 |
| Codex CLI | Jira plan and documents in Sprints 3 and 4 | 3 | 3 | 2 | 3 | 3 |
| Google Antigravity with Gemini 4 Neon | Interface work (PRs #119, #120 name Antigravity) | 5 | 5 | 5 | 4 | 5 |
| OpenCode with DeepSeek | Features in Sprint 4 | 2 | 3 | 1 | 2 | 2 |

The product used Gemini 3.5 Flash-Lite for the December 27 campaign. The scorecard describes development tools.

**Reasons given**
- The team lead likes Gemini 4 Neon most: "it is just really nice".
- Claude Code matched what we expected best. It kept to the plan over long tasks.
- Codex did not fit our way of working well.
- A member who used OpenCode with DeepSeek reported that it does not follow the plan well and misses many non-functional requirements.

### 3.3 Limits we saw ourselves

| Limit | Example |
| --- | --- |
| It confirms its own mistake | A test accepted 2,000 characters because the code did. The requirement was 1,000 |
| It forgets who the users are | No generated test had a Vietnamese file name. Real files could not be downloaded |
| It does not see the running system | An AI answer after 30 seconds ended as a bare server error. Only a run with the real service showed it |
| It makes work look finished | Tickets, minutes and reviews still need people |
| The product's own AI depends on an outside service | `gemini-3.8-flash` was overloaded on the day of the test. A lighter model answered, and then showed that our own check refused every real answer (BUG-16) |


**Contributor 1** ([#131](https://github.com/haolamnm/mentora/issues/131))

I used Claude Code (including Opus 5.5) and Google Antigravity for code, tests and documents, and Codex for some work on 14 November. The scores are my overall impression, not one per tool. Follows the plan: 5/5. Code works at first: 5/5. Thinks of quality requirements: 5/5. It helped in #119: we found that a database security rule could hide the names of connected users, and fixed it before merging. It misled me in #123: the architecture document named an `AuthProvider` and R2 storage that our code does not have. A reviewer caught it.

**Contributor 2** ([#133](https://github.com/haolamnm/mentora/issues/133))

I used OpenCode with DeepSeek V4.1 for backend and test work in Sprint 4. That included Google sign-in (#53, #55), credentials (#82), workspace version history (#83), traceability (#84, #115), the production smoke test (#108) and stored mentor profiles (#121). My scores: follows the plan 2/5, code works at first 3/5, thinks of quality requirements 1/5. It helped with Google sign-in and workspace version history: it wrote code and tests quickly, and I ran the checks recorded in each PR. It also misled me once: it generated a test that repeated the 2,000-character value from the code instead of the 1,000-character requirement. The PA5 tests caught that bug later.

**Contributor 3** ([#135](https://github.com/haolamnm/mentora/issues/135))

I used **Claude Code (Kiro CLI, model Auto/Claude Sonnet)** for writing Playwright test scaffolding and for reading unfamiliar parts of the codebase. I used it on 2026-12-25 to draft my demo script from repository evidence, and again on 2026-12-27 to review the PA5 test execution document and rewrite the reflection sections marked as draft. I checked the talking points against `backend/mentora/ai/adapter.py`, `backend/mentora/features/learning/rooms.py`, `backend/mentora/features/learning/revisions.py` and `backend/mentora/features/reviews/models.py`. All facts were checked against the source files before I confirmed them.

| Criterion | Score (1–5) |
|---|---|
| Follows the plan | 4 |
| Code works at first | 3 |
| Thinks of quality requirements | 2 |

**Helped:** When I needed to write the first batch of E2E tests quickly, Claude Code generated the Playwright structure correctly on the first try and matched the existing repo pattern without me having to explain it.

**Misled:** It generated English-only test data throughout — no Vietnamese file names, no diacritics in display names. A test with a file named `Báo cáo.pdf` failed immediately. This became BUG-07 in the PA5 evidence. I had to add the failing cases by hand.

**Contributor 4** ([#137](https://github.com/haolamnm/mentora/issues/137))

On 26 December 2026 I used OpenCode with DeepSeek V4.1 Flash to draft these answers from repo evidence; I checked the facts against git and docs. Scores: follows plan 3/5, code at first — (no code), quality requirements 3/5. It helped me rebuild my timeline; it first said I could write "did not use any AI tools", which became untrue once I used it.

## 4. Suggestions for the course


- Give a small feature that must be demonstrated in PA2, so that the plan meets reality earlier.
- Ask for test cases together with each feature, not in the last PA.
- Accept a link to the Jira board and pull requests as process evidence, with fewer screenshots.
- Say early which records are needed when a team meets face to face.

**Contributor 1** ([#131](https://github.com/haolamnm/mentora/issues/131))

The last PA came at the same time as my final exams, and that made it the hardest part of the course for me.

**Contributor 2** ([#133](https://github.com/haolamnm/mentora/issues/133))

I would ask for test cases with each feature instead of waiting until the last PA. I would also accept Jira and pull request links as evidence instead of so many screenshots, and say earlier which records are needed when a team meets face to face. A small feature that has to be demonstrated earlier would help too.

**Contributor 3** ([#135](https://github.com/haolamnm/mentora/issues/135))

Two changes would have helped. First, require a runnable acceptance test for each use case in PA3, not only PA5 — writing tests that cover several earlier PAs all at once, under time pressure, is too much at once. Second, accept a Jira export or GitHub project board as process evidence instead of screenshots; the board already shows who did what and when, so screenshots duplicate the information without adding value.

**Contributor 4** ([#137](https://github.com/haolamnm/mentora/issues/137))

Ask for tests with each feature, not only in PA5 (BUG-07, BUG-08, BUG-10 were in my code); ask for hosted-deployment evidence earlier; accept Jira/PR links instead of screenshots.

## 5. Individual contributions

**Team lead · edited from the December 24 discussion, for confirmation**

I asked the team to test every use case and go back through earlier pull requests for defects we had already fixed. I also asked each teammate to describe their own experience. I found that an AI assistant could follow a feature plan and still miss non-functional requirements. Our face-to-face discussions helped us decide what to build, but we did not record those decisions carefully enough. I would keep those discussions and write down the decisions while we are together.

**Contributor 1** ([#131](https://github.com/haolamnm/mentora/issues/131))

I worked on the Study-Desk design, the sign-in, discovery and booking screens, and connections, both UI and backend (#119), with help from AI tools. The hardest moment is now, finishing the project while studying for finals. In October, my work was mostly documents, wireframes and a prototype. By the end of November, I had delivered a feature with a database, an API and a UI.

**Contributor 2** ([#133](https://github.com/haolamnm/mentora/issues/133))

I worked on Google sign-in and server-owned onboarding (#53, #71). I also connected the credential screens to admin review (#82), added saved version history to the study room (#55, #83), and replaced mentor sample data with stored mentor profiles (#121). I was part of the decisions to use Google sign-in only, store no passwords and never let users pick the admin role. The hardest part was the multi-step sign-in flow and keeping the database schema and RLS in line with other groups' work. Compared with October, I can now build backend and frontend code, write tests, and check APIs by running the product.

**Contributor 3** ([#135](https://github.com/haolamnm/mentora/issues/135))

I built the acceptance matrix and all the automated end-to-end regression tests (PRs #62–#66, #86–#88), and later rewrote the quiz and flashcard flow tests when the UI changed (PRs #104, #118). The hardest moment was running the full rehearsal in PR #66 and finding blocked test cases because features were still missing — I reported them honestly rather than waiting, which I think was the right call. I also built the initial review screen for completed sessions (PR #101). Since October I can read an unfamiliar codebase, trace the HTTP path from route to repository, and write tests that prove behavior rather than implementation.

**Contributor 4** ([#137](https://github.com/haolamnm/mentora/issues/137))

I designed the initial schema/migrations, built course resources (#85, #114, #116), the feed backend (#129) and fixed a resource-deletion bug (SCRUM-108). Hardest: BUG-07, a Vietnamese file name could not be downloaded because it was unencoded in `Content-Disposition`. I also reviewed PR #130. Now I can design RLS schemas, follow route → service → repository and test against the real DB.
