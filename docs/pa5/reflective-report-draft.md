# Reflective report: working draft

**Do not submit this file.** The course rules (AI Usage Guidelines, 4.5) forbid an AI tool to write a whole report, also if it is edited afterwards. The opinions below come from Lam Chi Hao, who dictated them on 2026-12-24; Claude Code put them in order and added facts from the repository. Before the submission, the team rewrites the text in its own words, adds the answers from the GitHub issues, and saves it as `docs/management/reflective_report.md`.

## 1. Team experience

**From Lam Chi Hao**
- In the first week of the last sprint the team sat together, and feedback on the screens was given face to face, not on Jira or GitHub.
- The ideas came from people. The team sat together to choose the features and to work out the system design. We did not simply give an AI a vague prompt and take what came back. We still need to sit together like this.
- We did the work, but we did not keep the records carefully.
- Examinations made the last weeks quiet. In the meeting on 23 December everyone agreed to work again until the end.

**Facts that support or question this**

| Fact | Source |
| --- | --- |
| PA scores: 30/30, 46/60, 71/90, 90/90 | Lecturer's feedback |
| Sprint 4 was planned until 19 November and ended on 28 November | `project_plan.md` §3.1 |
| The Jira sprint for PA5 was created on 24 December | SCRUM-112 and following |
| Two members built connections in parallel | PRs #119, #121, joined in #122 |

**From the team:** question 1 of the reflection issue.

## 2. Spec Kit

| | Expected | What happened |
| --- | --- | --- |
| Benefit | Fewer misunderstandings between five people | True for connections: the contract was written first, and booking could use it (`specs/008-mentor-connections/`) |
| Benefit | Tests follow from the specification | True: each limit in a use case became a boundary test |
| Benefit | An AI tool gets clear input | True when the limit was a number. A quality such as "fast" or "accessible" was often ignored |
| Limit | Writing takes time | Small features got as much text as large ones |
| Limit | Documents get old | Several specifications were completed after the code. Then they document, but they do not guide |
| Limit | A specification can be wrong | Nobody noticed that search was slow with 5,000 mentors until we measured it (BUG-14) |

**From the team:** question 2.

## 3. AI tools

Lam Chi Hao: "I admit that we could not have built this app fully without AI agents."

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

From 1 (poor) to 5 (very good). The scores for Gemini 4 Neon and the documents score of Claude Code come from Lam Chi Hao. Claude Code proposed the other numbers, also for itself, and Lam Chi Hao left them as they are. The team compares them with the answers to question 3. They are opinions, not measurements. The tools did not get the same tasks, so the table does not prove that one is better.

| Tool | Used for (evidence) | Follows the plan | Code works at first | Thinks of quality requirements | Documents | Overall |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Claude Code with Claude Opus and Sonnet | Architecture, integration, UI, tests (commit trailers; PRs #45–#122, #130) | 5 | 4 | 3 | 3 | 4 |
| Codex CLI | Jira plan and documents in Sprints 3 and 4 | 3 | 3 | 2 | 3 | 3 |
| Google Antigravity with Gemini 4 Neon | Interface work (PRs #119, #120 name Antigravity) | 5 | 5 | 5 | 4 | 5 |
| OpenCode with DeepSeek | Features in Sprint 4 | 2 | 3 | 1 | 2 | 2 |

Mentora itself does not use Gemini 4 Neon: the free tier of our API key has a limit of zero for it.

**Reasons given**
- Lam Chi Hao likes Gemini 4 Neon most: "it is just really nice".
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

**From the team:** question 3.

## 4. Suggestions for the course

Ideas to discuss; each needs a reason from our own experience. **From the team:** question 4.

- Give a small feature that must be demonstrated in PA2, so that the plan meets reality earlier.
- Ask for test cases together with each feature, not in the last PA.
- Accept a link to the Jira board and pull requests as process evidence, with fewer screenshots.
- Say early which records are needed when a team meets face to face.

## 5. Individual contributions

Three to five sentences by each member, in their own words. The answers to question 5 go here. An AI tool may correct the English, but not invent the content.

| Member | Facts to start from |
| --- | --- |
| Lam Chi Hao | Architecture, matching, AI integration, merges, hosting, PA5 tests |
| Le Nguyen Anh Tri | UI direction, booking screens, connections (#119), design system (#120), accessibility (#110) |
| Nguyen Minh Duc | Google sign-in (#53, #71), credentials (#82), room history (#55, #83), stored profiles (#121) |
| Nguyen Pham Tuan Dat | Resources and moderation (#85, #114, #116), study feed (#129) |
| Van Phu Duc | Acceptance matrix and tests (#62–#66, #86–#88), quiz and flashcards test (#104, #118) |
