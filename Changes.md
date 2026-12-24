# PA5 changes from PA4

Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

The PA4 changes follow below, from *PA4 changes from PA3*. PA4 was graded 90/90 for all five members. Comments given to other groups are used as a checklist in `docs/management/feedback-lessons.md`.

## Product changes in PA5

Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

| Change | Where |
| --- | --- |
| New: an administrator can suspend and restore an account (UC-16). PA4 had promised it for PA5 | `specs/015-account-suspension/`, `/admin/accounts`, `014_account_status.sql` |
| New since the PA4 package: the study feed works end to end (UC-15, PR #129). PA5 added a way to reach older posts | `specs/011-social-feed/`, `/feed` |
| 16 defects found by the PA5 tests and fixed, among them real AI answers that were always refused, an unsafe return address after sign-in, slow search with 5,000 mentors and lost connections under constant load | `docs/test/test_reports.md` §4 |
| A file whose deletion failed once is now deleted when the removal is repeated (SCRUM-108) | `features/resources/service.py` |

## Test documents (`docs/test/`)

Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

- `test_plan.md`, `test_cases.md` and `test_reports.md` were rewritten. The PA1 versions described 82 cases for an earlier product idea; none had been executed.
- 130 cases now cover all 16 use cases. Seven use cases have ten or more. Each case is a card with description, type, input data, expected and actual output.
- New kinds of tests: property-based, component, load, stress, endurance, recovery, browser compatibility and accessibility.
- The plan explains levels, techniques, partitions and boundaries, and has a protocol for user tests. The report lists defects met before PA5 too.
- All generated tests were reviewed. One had a wrong expected result (evidence length), and two browser journeys were out of date.

## Use cases, vision and architecture

Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

- `use_cases.md`: UC-15 and UC-16 added; suspension and the feed moved out of *Future scope*; UC-01 2b now quotes the exact messages; UC-01 4d added; UC-10 2a corrected (the buttons are not disabled, the row shows a message).
- `use_cases.md`: one diagram per functional group, 25 user stories, and a row *Related use cases* in each specification.
- `specs/`: detailed requirements, edge cases and executed scenarios for every feature.
- `vision_document.md`: FG1 and FG2 list the new use cases; measured evidence for the non-functional requirements; their classification; ethics.
- `software_architecture_document.md`: the suspension check, its SQL function and the audit table; the architectural patterns (client–server and repository, layered inside); a sequence diagram of booking.
- `ui_design.md`: the feed is described as built.
- `api-contracts.md`: account routes; the evidence limit is 1,000 characters, as in the use case.

## Management documents

Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

- `vision_document.md` §6.5: rules for learners under 18. `docs/deployment.md`: backup, restore and waking the database.
- `weekly_reports/2026-12-24_PA5.md`: meetings of Sprint 5.
- `features/learning/service.py` is split into one module per functional group; behaviour is unchanged.
- `project_plan.md`: choice of process, staffing, Gantt chart, milestones, Sprint 5, risk register with monitoring.
- `ai_usage_appendix.md`: PA5 declaration.
- `team_contract.md`: status of the PA5 period.

# PA4 changes from PA3

Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

This file lists every change made to the PA3 documents for PA4, one section per revised document. The PA3 versions remain in Git history and in `docs/pa3-submission/`. The first section maps each comment from the PA3 TA feedback to the change that addresses it.

## TA feedback from PA3 and how it was addressed

Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

| PA3 feedback | Change in PA4 | Where |
| --- | --- | --- |
| Plan PDF shows raw Markdown bold and heading markers in most headings | The PDF builder now renders every heading level with inline formatting and adds a contents page to long documents. A CI check fails if a PDF contains raw Markdown, misses a heading, or is older than its Markdown. | `scripts/md2pdf.py`, `scripts/doccheck.py` |
| Vision PDF is broken and lost the page with sections 5.1–5.10 | The vision document was rewritten and rebuilt. The same check proves every section, including all of §5, is present in the PDF. | `docs/requirements/vision_document.pdf` |
| No Sprint Planning, Scrum or Review minutes; placeholders instead of meeting details | The PA4 weekly report records all four meetings in the course format: present and absent members; done, to-do and obstacles per member; actions, summary and retrospective. Placeholder wording now fails the check. | `docs/management/weekly_reports/2026-11-28_PA4.md` |
| Prototype differs from the spec | The PA3 prototypes are replaced by 73 screenshots of the real application, each placed under the flow it shows, with a caption. | `use_cases.md`, `docs/analysis-and-design/screenshots/pa4/` |
| Number of alternative flows does not match the spec | Every alternative flow is now written from the implemented behaviour. The booking spec has one scenario per UC-03 alternative flow. Unbuilt behaviour moved to a *Future scope* table. | `use_cases.md`, `specs/001-session-booking/spec.md` |
| Reviewer is not human | Every section names a human performer, reviewer and editor from the team roster. The reviewer is never the author. A CI check fails unless each named reviewer has approved the pull request on GitHub, and `main` now requires an approval. | `docs/management/roster.toml`, `.github/workflows/docs.yml` |
| One feature does not really match Spec Kit | The PA3 booking spec was rewritten in the Spec Kit template (prioritised stories, Given/When/Then, edge cases, FR/SC). It is marked as retro-specified from the PA3 code. Every spec folder now has a unique number and its spec, plan and tasks. | `specs/` |

## Use-case model and specifications (`docs/requirements/use_cases.md`)

Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Minh Duc | Edited: Lam Chi Hao (AI-assisted)

- The model grows from 11 to 14 use cases. UC-12 *Request and answer a mentor connection* covers the server-enforced connect-before-book rule. UC-13 *Write a pre-session brief* covers the Meowtor brief. UC-14 *Generate and use AI revision* was split out of the old UC-05. The diagram, the index and the traceability table use the same IDs.
- The old UC-05 is now *End the session*. Its revision steps moved to UC-14.
- Every step, field, limit and error is written from the merged code. Examples: slot length is 30–120 minutes rather than a fixed 60; discovery filters are course, subject, level and goal; the brief has goal, background and stuck-points fields with their length limits.
- Removed flows that were never built: rating and verified filters, AI match percentage, AI note formatting and `#quiz` tags, Koban rewards. They are listed in a new *Future scope* table (§3.3), each with a reason. The table also covers sign-out, account suspension, reschedule, reminders, no-show, favourites, user reports and data export.
- UC-01 states that sign-in is Google-only through Supabase Auth, so the app stores no passwords and has no reset flow.

| Use case | Alternative flows in PA3 | Alternative flows in PA4 | Main changes |
| --- | --- | --- | --- |
| UC-01 Sign in, onboard and sign out | 7 | 9 | Added sign-out, consent denied, expired sign-in attempt, expired session; Google-only note |
| UC-02 Discover and compare mentors | 6 | 7 | Real filters; compare; "Ask to connect" alternative |
| UC-03 Book and manage a session | 14 | 17 | Connection precondition; not connected; connection removed after a hold; 30–120-minute slots |
| UC-04 Collaborate in the study room | 7 | 8 | Version conflict recovery, read-only after completion, whiteboard v2, live presence |
| UC-05 End the session | 8 | 5 | Revision steps moved to UC-14 |
| UC-06 Publish profile, credentials and open times | 7 | 5 | Stored profile editor (`/profile`); flows match the implemented profile, credential and open-time screens |
| UC-07 Share and access course resources | 8 | 7 | Matches the FG9 implementation |
| UC-08 Rate and review the mentor | 6 | 6 | Moderation and rewards moved to *Future scope* |
| UC-09 Track study progress | 5 | 3 | All-time totals and history as implemented; period filter moved to *Future scope* |
| UC-10 Verify mentor credentials | 7 | 4 | Matches the admin review screens |
| UC-11 Moderate resources and the catalogue | 10 | 6 | Matches the FG9 moderation code |
| UC-12 Request and answer a connection | — | 6 | New |
| UC-13 Write a pre-session brief | — | 5 | New |
| UC-14 Generate and use AI revision | — | 11 | New; consent, revocation, retry, quota and provider failure |

## Vision document (`docs/requirements/vision_document.md`)

Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Minh Duc | Edited: Lam Chi Hao (AI-assisted)

- Every functional group in §5 lists its use-case IDs and its implementation state.
- New §2.4 *Business model and mentor incentives*. New §2.5 explains why discovery requires sign-in (privacy of young learners and mentors) and how booking compares with real tutoring marketplaces.
- New §5.6 *AI safety and cost*:
  - Gemini is called from the server only, with a 20-second timeout and a 4,096-token output cap.
  - Each workspace has at most one request in flight and three per minute.
  - Both participants must consent; input is filtered; the output carries a disclaimer and a hand-off to the human mentor.
  - The app keeps working when the AI is unavailable.
- The audience is widened from university students, as in our October registration, to secondary and high-school learners as well. This matches the onboarding levels in the product.

## Software architecture document (`docs/analysis-and-design/software_architecture_document.md`)

Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

The document was rewritten for PA4 sections B–D and derived from the source code. It contains:
- a tech stack with versions from the lockfiles
- C4 Level 1 (system context)
- C4 Level 2 (containers, with the protocol on every connection)
- C4 Level 3 component diagrams for the backend and the frontend
- a deployment diagram covering Vercel, Supabase, Gemini, GitHub Actions and the local Docker setup
- design patterns mapped to files, a security section and an entity diagram

Corrections against the PA3 version:
- Google sign-in through Supabase Auth is live, not planned.
- The browser talks to Supabase Auth and Realtime directly.
- Row-level security is listed table by table.

## Project plan (`docs/management/project_plan.md`)

Performed: Lam Chi Hao (AI-assisted) | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

Version 4.0 is rebuilt from Jira and Git. It adds:
- the state of all nine functional groups
- a calendar of every sprint with Jira dates
- the Sprint 4 task table (owner, reviewer, due date, estimate, status, pull request)
- the Sprint 5 plan
- the build plan, deliverables mapped to PA4 sections A–F, capacity, a burndown chart and an updated risk register

## UI design (`docs/analysis-and-design/ui_design.md`)

Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Minh Duc | Edited: Lam Chi Hao (AI-assisted)

- Documents the shipped design system.
- Links a screen table to real screenshots.
- Lists where the product departed from the PA2 design and why.

## Spec Kit artifacts (`specs/`)

Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

- Duplicate numbers are removed: `003-connected-discovery-auth-ui` → `009`, `003-executable-acceptance` → `010`, `004-social-feed` → `011`, `008-resource-review-migration` → `012`.
- `001-session-booking` is rewritten in the template and marked retro-specified on 2026-11-28; the 2026-11-14 version is in Git history.
- `008-mentor-connections` describes the server-enforced gate and gains its `plan.md`.
- `011-social-feed` is marked Deferred, because it has no backend.
- New `013-reviews-reputation` (FG7) and `014-progress-analytics` (FG8) are retro-specified from the merged code.
- The PA4 groups are FG1 Authentication (`003`, `009`) and FG2 Discovery (`004`, `008`, `009`). Their specs were checked against the code. The remaining gaps are listed in each spec.

## Test documents (`docs/test/`)

Performed: Lam Chi Hao (AI-assisted) | Reviewed: Van Phu Duc | Edited: Lam Chi Hao (AI-assisted)

- The test environment is filled in from the repository: ports, PostgreSQL 17.11, the AI model and Playwright.
- Every open decision is marked as either decided or not applicable.
- Cases for features that do not exist are marked as such.
- The test report states the real execution status.

## AI usage and weekly reports (`docs/management/`)

Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

- The AI usage appendix has a PA4 section in the format of the course *AI Usage Guidelines*: per member, the tool and version, platform, access times, purpose, what the AI produced and what the student checked, plus the recorded prompts.
- `weekly_reports/2026-11-28_PA4.md` is new.
- `.mailmap` maps every Git identity to the student's name and ID, so the Git log shows who is who.

## README and repository rules

Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

- `README.md` describes the PA4 product, the graded functional groups and how to run the app. The team table now includes each member's GitHub account.
- `AGENTS.md` and `docs/management/feedback-lessons.md` record the rules that come from PA1–PA3 feedback.
- `scripts/package_pa4.py` builds `PA4-Group09.zip` only when every item of the PA4 brief that a file can prove is present.
