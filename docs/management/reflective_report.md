# Reflective report · Group 09
Performed: Lam Chi Hao, Le Nguyen Anh Tri, Nguyen Minh Duc, Nguyen Pham Tuan Dat, Van Phu Duc | Reviewed: Lam Chi Hao | Edited: Nguyen Pham Tuan Dat (AI-assisted)

**Course:** CSC13002, class 24C04 · **Group:** 09
**Revision date:** 2026-12-27
**Sources:** each member's own reply in GitHub issues #131, #133, #135 and #137; the lead's 24 December account; and the repository evidence cited in those answers. Member answers are quoted in their own words; Van Phu Duc's Vietnamese rewrite in #135 is translated for this English report.

## 1. Team experience
Performed: Lam Chi Hao, Le Nguyen Anh Tri, Nguyen Minh Duc, Nguyen Pham Tuan Dat, Van Phu Duc | Reviewed: Lam Chi Hao | Edited: Nguyen Pham Tuan Dat (AI-assisted)

In the first week of Sprint 5 (3–9 December) the whole team sat together, tried the new screens and gave feedback face to face; Tri collected that feedback and polished the UI. The middle of December was much quieter because of final examinations, until the meeting on 23 December, when the team agreed to record a demo video, keep working until the end of the sprint and collect each member's reflection input. The Sprint 5 Jira sprint was only created on 24 December, and the December meetings had no written minutes, so two earlier meetings are dated by week only. Our lesson is to create the sprint board and record decisions while the team is together.

**Lam Chi Hao (team lead, account of 24 December):** In the first week of the last sprint the team sat together and gave feedback on the screens face to face, not on Jira or GitHub. The ideas came from people: the team chose the features and worked out the system design together rather than taking the output of a vague prompt. We did the work but did not keep the records carefully. Examinations made the last weeks quiet; at the meeting on 23 December everyone agreed to work again until the end.

**Le Nguyen Anh Tri** ([#131](https://github.com/haolamnm/mentora/issues/131)):

The earlier milestones went smoothly for me because we had few exams. The hardest time is now, because I also have to study for my finals.

My best week was 16–22 November: 17 of my pull requests were merged, including the study room, the booking week grid and mentor comparison. We should have started PA5 in early December, before we had to study for finals.

**Nguyen Minh Duc** ([#133](https://github.com/haolamnm/mentora/issues/133)):

The best week for me was the first week of Sprint 5 (around 3-9 December). The whole team sat together, tried the new screens and gave feedback face to face. Tri collected the feedback and polished the UI. The hardest week was the middle of December, because of final exams, so little work happened until 23 December. Next time I would create the Jira sprint and write meeting notes earlier, since the Sprint 5 sprint was only created on 24 December.

**Nguyen Pham Tuan Dat** ([#137](https://github.com/haolamnm/mentora/issues/137)):

Best: 3–9 December (merged study feed #129, team met to review screens). Hardest: 10–23 December (final exams stopped most work). We should have created the Sprint 5 Jira board and wrote minutes from the start.

**Van Phu Duc** ([#135](https://github.com/haolamnm/mentora/issues/135)):

The best week for me was 15–17 November: I pushed the acceptance matrix, the whole E2E regression suite and the resource-validation cases in one focused run, and everything merged cleanly. The hardest week was from after the sprint meeting in the week of 10–16 December until 23 December — with final exams and the project at the same time, I could hardly contribute. What should have changed: set an internal test deadline two weeks earlier so exam season would not affect progress.

## 2. Spec Kit experience
Performed: Lam Chi Hao, Le Nguyen Anh Tri, Nguyen Minh Duc, Nguyen Pham Tuan Dat, Van Phu Duc | Reviewed: Lam Chi Hao | Edited: Nguyen Pham Tuan Dat (AI-assisted)

| | Expected | What happened |
| --- | --- | --- |
| Benefit | Fewer misunderstandings between five people | True for connections: the spec and API contract were written on 16–18 November, before the backend on 28 November, and booking could rely on the rule that a mentor accepts first (`specs/008-mentor-connections/`) |
| Benefit | Tests follow from the specification | True: each limit in a use case became a boundary test |
| Benefit | An AI tool gets clear input | True when the requirement was a number. A quality such as "fast" or "accessible" was often ignored |
| Limit | Writing takes time | Small features got as much text as large ones |
| Limit | Documents get old | Several specifications were completed after the code. Then they document the result, but they do not guide the build |
| Limit | A specification can be wrong | Nobody noticed that search was slow with 5,000 mentors until we measured it (BUG-14) |

**Le Nguyen Anh Tri** ([#131](https://github.com/haolamnm/mentora/issues/131)):

It helped with connections (008). The spec and API contract were written on 16–18 November, before the backend on 28 November, so the main rule was already clear: a mentor must accept before a learner can book. For the UI polish (#120), I did not write a separate spec. We checked it with screenshots and browser tests instead.

It did not help with the social feed. I wrote a spec and a mock UI on 15 November, but the feature was deferred on 28 November. The spec described how to build it, but did not help us decide whether we should build it then.

**Nguyen Minh Duc** ([#133](https://github.com/haolamnm/mentora/issues/133)):

One feature where the spec helped me was Google sign-in (`specs/003-auth-identity`). The rules were clear before we started: only learner and mentor are allowed roles, nobody can choose admin, and onboarding is owned by the server. A feature where the spec did not help much was credential evidence. The spec says 3-1,000 characters, but the API, the form and the AI-generated tests all used 2,000. The test copied the value from the code instead of checking the requirement, and the PA5 tests found it later (BUG-06).

**Nguyen Pham Tuan Dat** ([#137](https://github.com/haolamnm/mentora/issues/137)):

Helped for resources (#85): the spec set the limits before I coded. Did not help for the feed (#129): spec 011 asked for "load more", but the code showed only 20 posts (BUG-10, found in PA5).

**Van Phu Duc** ([#135](https://github.com/haolamnm/mentora/issues/135)):

Helped: the access-boundary tests for the workspace and admin (PR #86). The spec defined clearly who may read whose data, so I translated each line of the access matrix directly into a Playwright assertion before writing code.

Did not help: quiz and flashcards (PR #104, #118). The spec was written after the UI existed, so it documented what had been built rather than guiding what to build. When I found a mismatch between the spec and the real page, I had to fix both the spec and the test at the same time — twice the work.

## 3. AI tools
Performed: Lam Chi Hao, Le Nguyen Anh Tri, Nguyen Minh Duc, Nguyen Pham Tuan Dat, Van Phu Duc | Reviewed: Lam Chi Hao | Edited: Nguyen Pham Tuan Dat (AI-assisted)

The team lead: "I admit that we could not have built this app fully without AI agents."

### 3.1 Expected benefits and limits

| Expected | Result |
| --- | --- |
| More features in less time | Yes. The nine functional groups were connected in about two weeks |
| Fewer defects | No. The code came fast, and the defects came with it: 16 were found by the PA5 tests |
| Good tests without effort | Partly. Many tests, but they repeated the assumptions of the code (BUG-06) and used only English data (BUG-07, BUG-09) |
| Non-functional requirements included | Rarely, unless we asked for each one with a number |
| Documents for free | Quick to write, but long, and each one had to be checked against the code |
| Everybody learns | Only if the person can explain the result. This is a risk for the demo |

### 3.2 Scorecard

Scores run from 1 (poor) to 5 (very good) and are opinions, not measurements. The tools did not receive the same tasks, so the table does not prove that one is better. The scores for Gemini 4 Neon and the documents score for Claude Code come from the team lead; Claude Code proposed the other numbers, also for itself, and the lead left them as they are. The table is compared with the members' own answers below.

| Tool | Used for (evidence) | Follows the plan | Code works at first | Thinks of quality requirements | Documents | Overall |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Claude Code with Claude Opus and Sonnet | Architecture, integration, UI, tests (commit trailers; PRs #45–#122, #130) | 5 | 4 | 3 | 3 | 4 |
| Codex CLI | Jira plan and documents in Sprints 3 and 4; PA5 fixes and review packet (PRs #139, #140) | 3 | 3 | 2 | 3 | 3 |
| Google Antigravity with Gemini 4 Neon | Interface work (PRs #119, #120 name Antigravity) | 5 | 5 | 5 | 4 | 5 |
| OpenCode with DeepSeek | Features and tests in Sprint 4; PA5 drafting and to-do tracking | 2 | 3 | 1 | 2 | 2 |

**Reasons given**
- The team lead likes Gemini 4 Neon most: "it is just really nice".
- Claude Code matched what we expected best. It kept to the plan over long tasks.
- Codex did not fit our way of working well.
- A member who used OpenCode with DeepSeek reported that it does not follow the plan well and misses many non-functional requirements.

### 3.3 Limits we saw ourselves

| Limit | Example |
| --- | --- |
| It confirms its own mistake | A test accepted 2,000 characters because the code did. The requirement was 1,000 (BUG-06) |
| It forgets who the users are | No generated test had a Vietnamese file name. Real files could not be downloaded (BUG-07) |
| It does not see the running system | An AI answer after 30 seconds ended as a bare server error. Only a run with the real service showed it (BUG-12) |
| It makes work look finished | Tickets, minutes and reviews still need people |
| The product's own AI depends on an outside service | `gemini-3.8-flash` was overloaded on the day of the test. A lighter model answered, and then showed that our own check refused every real answer (BUG-16) |

**Le Nguyen Anh Tri** ([#131](https://github.com/haolamnm/mentora/issues/131)):

I used Claude Code (including Opus 5.5) and Google Antigravity for code, tests and documents, and Codex for some work on 14 November. The scores are my overall impression, not one per tool. Follows the plan: 5/5. Code works at first: 5/5. Thinks of quality requirements: 5/5. It helped in #119: we found that a database security rule could hide the names of connected users, and fixed it before merging. It misled me in #123: the architecture document named an `AuthProvider` and R2 storage that our code does not have. A reviewer caught it.

**Nguyen Minh Duc** ([#133](https://github.com/haolamnm/mentora/issues/133)):

I used OpenCode with DeepSeek V4.1 for backend and test work in Sprint 4. That included Google sign-in (#53, #55), credentials (#82), workspace version history (#83), traceability (#84, #115), the production smoke test (#108) and stored mentor profiles (#121). My scores: follows the plan 2/5, code works at first 3/5, thinks of quality requirements 1/5. It helped with Google sign-in and workspace version history: it wrote code and tests quickly, and I ran the checks recorded in each PR. It also misled me once: it generated a test that repeated the 2,000-character value from the code instead of the 1,000-character requirement. The PA5 tests caught that bug later.

**Nguyen Pham Tuan Dat** ([#137](https://github.com/haolamnm/mentora/issues/137)):

On 26 December 2026 I used OpenCode with DeepSeek V4.1 Flash to draft these answers from repo evidence; I checked the facts against git and docs. Scores: follows plan 3/5, code at first — (no code), quality requirements 3/5. It helped me rebuild my timeline; it first said I could write "did not use any AI tools", which became untrue once I used it.

**Van Phu Duc** ([#135](https://github.com/haolamnm/mentora/issues/135)):

I used Claude Code (Sonnet / Opus) to write Playwright test scaffolding and to understand unfamiliar parts of the codebase. Scores: follows the plan 4/5, code works at first 3/5, thinks of quality requirements 2/5.

Helped: it produced the Playwright structure correctly on the first try, matching the repo pattern without further explanation.

Misled: it generated English-only test data — no Vietnamese file names and no diacritics. A file named `Báo cáo.pdf` failed immediately. This was BUG-07; I had to add those cases by hand.

## 4. Suggestions for the course
Performed: Lam Chi Hao, Le Nguyen Anh Tri, Nguyen Minh Duc, Nguyen Pham Tuan Dat, Van Phu Duc | Reviewed: Lam Chi Hao | Edited: Nguyen Pham Tuan Dat (AI-assisted)

Our suggestions come from this project's own experience:

- Give a small feature that must be demonstrated in PA2, so that the plan meets reality earlier.
- Ask for test cases together with each feature instead of only in the last PA. Several defects in our final campaign (BUG-06, BUG-07, BUG-08, BUG-10) were in code written before PA5.
- Accept a link to the Jira board and pull requests as process evidence, with fewer screenshots.
- Say early which records are needed when a team meets face to face.
- Avoid placing the last PA in the same weeks as final examinations, or announce the workload earlier so teams can plan around it.

**Le Nguyen Anh Tri** ([#131](https://github.com/haolamnm/mentora/issues/131)):

The last PA came at the same time as my final exams, and that made it the hardest part of the course for me.

I would drop the final written exam and keep only the oral exam. Preparing for both at the same time is too much.

**Nguyen Minh Duc** ([#133](https://github.com/haolamnm/mentora/issues/133)):

I would ask for test cases with each feature instead of waiting until the last PA. I would also accept Jira and pull request links as evidence instead of so many screenshots, and say earlier which records are needed when a team meets face to face. A small feature that has to be demonstrated earlier would help too.

**Nguyen Pham Tuan Dat** ([#137](https://github.com/haolamnm/mentora/issues/137)):

Ask for tests with each feature, not only in PA5 (BUG-07, BUG-08, BUG-10 were in my code); ask for hosted-deployment evidence earlier; accept Jira/PR links instead of screenshots.

**Van Phu Duc** ([#135](https://github.com/haolamnm/mentora/issues/135)):

Two changes would help. First, require a runnable acceptance test for each use case from PA3 instead of waiting until PA5 — writing tests that cover several PAs at once under time pressure is too much. Second, accept a Jira export or GitHub project board as process evidence instead of screenshots: the board already shows who did what and when, so screenshots duplicate the information.

## 5. Individual contributions
Performed: Lam Chi Hao, Le Nguyen Anh Tri, Nguyen Minh Duc, Nguyen Pham Tuan Dat, Van Phu Duc | Reviewed: Lam Chi Hao | Edited: Nguyen Pham Tuan Dat (AI-assisted)

**Lam Chi Hao (team lead, from the 24 December account):**

I asked the team to test every use case and go back through earlier pull requests for defects we had already fixed. I also asked each teammate to describe their own experience. I found that an AI assistant could follow a feature plan and still miss non-functional requirements. Our face-to-face discussions helped us decide what to build, but we did not record those decisions carefully enough. I would keep those discussions and write down the decisions while we are together.

**Le Nguyen Anh Tri** ([#131](https://github.com/haolamnm/mentora/issues/131)):

I worked on the Study-Desk design, the sign-in, discovery and booking screens, and connections, both UI and backend (#119), with help from AI tools. The hardest moment is now, finishing the project while studying for finals. In October, my work was mostly documents, wireframes and a prototype. By the end of November, I had delivered a feature with a database, an API and a UI.

**Nguyen Minh Duc** ([#133](https://github.com/haolamnm/mentora/issues/133)):

I worked on Google sign-in and server-owned onboarding (#53, #71). I also connected the credential screens to admin review (#82), added saved version history to the study room (#55, #83), and replaced mentor sample data with stored mentor profiles (#121). I was part of the decisions to use Google sign-in only, store no passwords and never let users pick the admin role. The hardest part was the multi-step sign-in flow and keeping the database schema and RLS in line with other groups' work. Compared with October, I can now build backend and frontend code, write tests, and check APIs by running the product.

**Nguyen Pham Tuan Dat** ([#137](https://github.com/haolamnm/mentora/issues/137)):

I designed the initial schema/migrations, built course resources (#85, #114, #116), the feed backend (#129) and fixed a resource-deletion bug (SCRUM-108). Hardest: BUG-07, a Vietnamese file name could not be downloaded because it was unencoded in `Content-Disposition`. I also reviewed PR #130. Now I can design RLS schemas, follow route → service → repository and test against the real DB.

**Van Phu Duc** ([#135](https://github.com/haolamnm/mentora/issues/135)):

I built the acceptance matrix and all the automated E2E regression tests (PRs #62–#66, #86–#88), then rewrote the quiz and flashcard flow tests when the UI changed (PRs #104, #118), and built the review screen for completed sessions (PR #101). The hardest moment was running the full rehearsal in PR #66 and finding blocked test cases because features were not finished — I reported it honestly instead of waiting, and I think that was the right decision. Since October, I can read an unfamiliar codebase, trace the HTTP path from route to repository, and write tests that check behavior rather than implementation.
