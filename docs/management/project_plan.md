# Software Development Plan
Performed: Van Phu Duc, Nguyen Pham Tuan Dat, Lam Chi Hao | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

## Mentora — project plan, final version
Performed: Van Phu Duc, Nguyen Pham Tuan Dat, Lam Chi Hao | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

**Course:** CSC13002, class 24C04 · **Group:** 09
**Version:** 5.0 · **Revision date:** 2026-12-24
**Baseline:** version 4.0 (2026-11-28) is kept in Git history. Version 5.0 adds the choice of process, staffing, the Gantt chart, milestones, Sprint 5 and a revised risk register. Section 4 keeps the state of Sprint 4 on 28 November.
**Data sources:** Jira project SCRUM (board 1), read on 2026-11-28. Git history of `main` at `4248fdb`, with commit identities mapped to students by `.mailmap`.

## 1. Objective and scope
Performed: Van Phu Duc, Nguyen Pham Tuan Dat, Lam Chi Hao | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

Mentora connects learners in secondary school, high school and university with peer mentors. The human mentor teaches and manages availability. The product combines mentor discovery, conflict-free booking, a private shared workspace, a bounded study assistant (Meowtor), revision assets, reviews, progress analytics and course resources. AI never solves homework or exams and never replaces the mentor.

The stack is a Next.js 16.4.6 client and a FastAPI server on Python 3.14 with PostgreSQL 17. Hosting uses Vercel and Supabase (see `docs/deployment.md`). PA3 delivered Session Booking (FG3). PA4 adds the two graded groups **Authentication (FG1)** and **Mentor Discovery (FG2)**. Sprint 4 also connected the remaining groups end to end.

Out of scope: native mobile apps, payments, custom video conferencing, enterprise analytics and training a custom model.

### 1.1 Account and role policy
Performed: Van Phu Duc, Nguyen Pham Tuan Dat, Lam Chi Hao | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

Learners and mentors sign in with any valid Google account, personal or school-issued, through Supabase Auth (PR #53, #71). A university domain is not required, because that would exclude school-age learners. Signing in does not verify a mentor's qualifications. Mentors submit credentials, and an administrator approves or rejects them with a reason (UC-10, PR #82). Administrator rights are assigned explicitly. The labelled demo accounts stay available only for local rehearsal (`MENTORA_DEMO_AUTH=1`).

### 1.2 Functional groups and delivery state
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

| Group | Vision | Use cases | Server code | Screens | State on `main` |
| --- | --- | --- | --- | --- | --- |
| FG1 Authentication and roles | 5.1 | UC-01, UC-10 | `features/auth`, `features/admin` | `/login`, `/auth`, `/onboarding`, `/credentials` | Google sign-in, onboarding, credential review |
| FG2 Mentor discovery and matching | 5.2 | UC-02, UC-06 | `features/learning/matching.py`, `features/connections` | `/discover`, `/mentors/[id]`, `/profile`, `/connections` | Stored profiles, explainable ranking, connect-before-book |
| FG3 Booking and availability | 5.3 | UC-03 | `features/booking` | `/booking` | Holds, confirmation, cancellation, ICS; server-side connection gate (PR #119) |
| FG4 Private study workspace | 5.4 | UC-04 | `features/learning` (workspace) | `/study-room` | Versioned notes, whiteboard v2, conflict recovery, focus-room presence |
| FG5 Meowtor study booster | 5.5 | UC-03, UC-05 | `features/learning`, `mentora/ai` | `/booking`, `/post-session` | Pre-session intake brief (PR #70); Gemini adapter on the server only |
| FG6 Revision assets | 5.6 | UC-05 | `features/learning`, `mentora/ai` | `/post-session` | Consented quiz and flashcard generation with retry |
| FG7 Reviews and reputation | 5.7 | UC-08 | `features/reviews` | `/reviews` | Three-rating review after an attended session |
| FG8 Progress analytics | 5.8 | UC-09 | `features/progress` | `/progress` | Hours and sessions from completed bookings |
| FG9 Course resources and moderation | 5.9 | UC-07, UC-11 | `features/resources`, `features/admin` | `/resources`, `/admin/resources` | Upload, download, reports, moderation queue |

Administrator verification and moderation are cross-cutting use cases inside these nine groups, not a tenth group. Migrations `001`–`015` in `backend/migrations/` hold the schema and row-level security.

### 1.3 Choice of process
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

| Model | Fits when | For Mentora |
| --- | --- | --- |
| Waterfall | Requirements are stable and complete before design | Rejected. Homework, reminders and a study schedule were planned in PA1 and dropped later. A fixed plan would have built them |
| Incremental without fixed roles | One person plans and integrates | Partly used: each functional group is one increment |
| Reuse-oriented | Large ready-made parts exist | Partly used: sign-in, storage and presence come from Supabase; matching, booking and the study room are our own |
| **Scrum** | Requirements change after each review; a small team | **Chosen.** Each PA is one sprint and ends with feedback from the lecturer, who acts as the customer |

Scrum has a cost: it needs meetings and an honest backlog. We were weak in both. Jira was behind the code in Sprints 4 and 5, and one four-week sprint is long. We add three plan-driven parts because the course and the risks need them: a written specification before the code (Spec Kit), a use-case document, and this plan.

| Scrum element | In this project |
| --- | --- |
| Product backlog | Stories in Jira, ordered by priority; the ones not built are in *Future scope* of the use cases, label `product-backlog` |
| Sprint planning | At the start of each PA: goal, tasks, owner, reviewer, estimate |
| Sprint backlog | The issues of the Jira sprint |
| Weekly Scrum | Two meetings per sprint: done, next, obstacles |
| Potentially shippable increment | `main`: every merge passes the checks and is deployed to the hosted address |
| Sprint review and retrospective | At the end of each PA; actions go into the next plan |
| Product owner and Scrum master | Shared. Le Nguyen Anh Tri leads product decisions; Lam Chi Hao removes technical obstacles and integrates |

## 2. Team, review rotation and capacity
Performed: Van Phu Duc, Nguyen Pham Tuan Dat, Lam Chi Hao | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

Every member works across the stack (team contract §2). Each task has one owner and a different reviewer from the rotation below. `main` requires one approving review before merge.

| Member (ID) | Sprint 4 ownership | Reviews work of | Sprint 4 Jira issues | Jira estimate (h) | Done in Jira | Commits since 2026-11-15 |
| --- | --- | --- | --- | ---: | ---: | ---: |
| Lam Chi Hao (24127034) | FG2 discovery, FG5 Meowtor, integration, architecture | Van Phu Duc | 17 | 31 | 0 | 16 |
| Le Nguyen Anh Tri (24127567) | FG3 booking, connections, UI system | Nguyen Minh Duc | 8 | 14 | 0 | 64 |
| Nguyen Minh Duc (24127345) | FG1 authentication and credentials, FG4 workspace | Le Nguyen Anh Tri | 14 | 24 | 11 | 28 |
| Nguyen Pham Tuan Dat (24127342) | FG8 progress, FG9 resources and moderation | Lam Chi Hao | 16 | 29 | 1 | 11 |
| Van Phu Duc (24127346) | FG6 revision, FG7 reviews, acceptance tests | Nguyen Pham Tuan Dat | 14 | 27 | 0 | 24 |
| **Total** | | | **69** | **125** | **12** | **143** |

**Staffing.** Five students fill the roles below. One person has several roles, so the quantities add up to more than five.

| Role | Quantity | Responsibility | People |
| --- | ---: | --- | --- |
| Product and UI lead | 1 | Vision, UI direction, demo journey | Le Nguyen Anh Tri |
| Technical lead and integrator | 1 | Architecture, AI integration, merges, hosting | Lam Chi Hao |
| Full-stack developer | 5 | One or two functional groups from database to screen | All members |
| Data engineer | 2 | Schema, migrations, data integrity | Nguyen Pham Tuan Dat, Van Phu Duc |
| Requirements analyst | 1 | Personas, use cases, traceability | Nguyen Minh Duc |
| Tester | 2 | Test plan, acceptance and regression tests. In Sprint 5, Lam Chi Hao did this work | Van Phu Duc, Nguyen Pham Tuan Dat |
| Reviewer | 5 | Approves the work of one other member | All members, by rotation |

The capacity basis is the team contract's availability window: weekday evenings 19:00–23:00, plus weekends. Sprint 4 ran from Sunday 15 to Thursday 19 November, which is one weekend day and four weekday evenings. At 4 h per evening that gives 16 h of evening time per member, and the weekend day's hours are not fixed by the contract. The estimates assigned in Jira (125 h over 69 issues) were larger than the evening capacity alone. Sprint 4 therefore overran its end date, and work continued until 28 November (§4.1).

Commit counts come from `git shortlog -sn --since=2026-11-15 main`. Commit size varies, so these counts show activity, not effort. Merged pull requests by author from 15 to 28 November: Le Nguyen Anh Tri 19, Nguyen Minh Duc 16, Lam Chi Hao 15, Van Phu Duc 10, Nguyen Pham Tuan Dat 4.

## 3. Schedule
Performed: Van Phu Duc, Nguyen Pham Tuan Dat, Lam Chi Hao | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

### 3.1 Sprint calendar
Performed: Van Phu Duc, Nguyen Pham Tuan Dat, Lam Chi Hao | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

The dates are taken from Jira. A sprint "closed" on a later date when its review happened after the planned end.

| Sprint (Jira name) | Planned start | Planned end | Closed in Jira | Assignment and goal |
| --- | --- | --- | --- | --- |
| Sprint 1 (PA1 - Docs and Submission) | 2026-10-15 | 2026-10-29 | 2026-10-20 | PA1 proposal, survey, team contract, tooling |
| Sprint 2 (PA2 - Plan, Vision & SpecKit) | 2026-10-20 | 2026-10-27 | 2026-11-05 | PA2 project plan, vision, Spec Kit initialisation, training evidence |
| Sprint 3 (PA3 - Use Cases & Auth FG) | 2026-11-05 | 2026-11-12 | 2026-11-15 | PA3 revised plan and vision, 11 use-case specifications with prototypes, first functional group (booking was delivered) |
| Sprint 4 (PA4 - Five-Day Complete App Build) | 2026-11-15 | 2026-11-19 | 2026-12-24 | All nine groups end to end, C4 architecture and deployment, PA4 evidence |
| Sprint 5 (PA5 - Test, Demo, Reflection) | 2026-12-03 | 2026-12-31 | Active | Test campaign, final demo, reflective report, final package |

Sprint 3's Jira name still says "Auth FG". The group actually delivered in PA3 was booking, as `Changes.md` records. The work of Sprint 5 began in the week of 3 December, but the team created the sprint in Jira only on 24 December and entered the earlier work afterwards. The description of each of those tickets says that it was entered late. Labels name the functional group (`FG1-authentication` to `FG9-resources-admin`). The unfinished Sprint 4 tickets whose code is merged moved to In Review on the same day.

### 3.2 Build plan
Performed: Van Phu Duc, Nguyen Pham Tuan Dat, Lam Chi Hao | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

| Build | Date | Content | Acceptance evidence |
| --- | --- | --- | --- |
| B0 — PA2 baseline | 2026-10-31 | Repository scaffold, constitution, Spec Kit templates | PA2 package and `specs/constitution.md` |
| B1 — PA3 booking | 2026-11-14 | Booking API, PostgreSQL and Next.js screens (PR #42) | 17 database tests, browser flow, narrated video |
| B2 — learning core | 2026-11-15 | Matching, workspace and revision core (PR #43) | Backend tests in CI |
| B3 — connected app | 2026-11-16 → 2026-11-19 | Sign-in, discovery, booking, workspace, revision, reviews, progress, resources, admin screens (PR #44–#116) | CI `backend` and `frontend` jobs, Playwright journeys in `backend/tests/e2e/` |
| B4 — PA4 release candidate | 2026-11-28 | Server connection gate, stored mentor profiles, whiteboard v2, UI system (PR #118–#122) | CI plus the integrated acceptance run SCRUM-101 on this revision |
| B5 — study feed | 2026-12-09 | Posts, replies and Helpful marks (PR #129) | CI, `test_feed.py` |
| B6 — PA5 final | 2026-12-24 | Fixes for the defects of the test campaign, account suspension (UC-16) | `docs/test/test_reports.md` |

### 3.3 Gantt chart
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

Dates come from the Jira sprints and the builds above. The last block is the plan until the end of the team contract on 31 December.

```mermaid
gantt
    title Schedule by sprint
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section Sprint 1
    Proposal, survey, contract          :done, s1, 2026-10-01, 2026-10-16
    section Sprint 2
    Plan, vision, constitution          :done, s2, 2026-10-17, 2026-11-05
    section Sprint 3
    Use cases and prototypes            :done, s3a, 2026-11-05, 2026-11-14
    Booking (FG3)                       :done, s3b, 2026-11-05, 2026-11-14
    section Sprint 4
    Core and sign-in (FG1, FG2)         :done, s4a, 2026-11-15, 2026-11-19
    Study room, revision (FG4 to FG6)   :done, s4b, 2026-11-15, 2026-11-19
    Reviews, progress, files (FG7 to FG9) :done, s4c, 2026-11-16, 2026-11-19
    Integration and PA4 documents       :done, s4d, after s4a, 2026-11-28
    section Sprint 5
    UI and UX polish                    :done, s5a, 2026-12-03, 2026-12-09
    Review of system and documents      :done, s5b, 2026-12-10, 2026-12-16
    Test campaign and fixes             :active, s5c, 2026-12-24, 2026-12-26
    Reflection input of each member     :s5d, 2026-12-24, 2026-12-28
    Demo parts and rehearsal            :s5e, 2026-12-26, 2026-12-30
    Final package                       :milestone, m7, 2026-12-31, 0d
```

### 3.4 Milestones and dependencies
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

| Milestone | Date | Deliverable | Depends on | Exit condition |
| --- | --- | --- | --- | --- |
| M1 Team ready | 2026-10-16 | PA1 package | — | Contract signed off, tools work |
| M2 Scope agreed | 2026-10-31 | PA2 package, constitution | M1 | Vision and plan reviewed |
| M3 First feature | 2026-11-14 | Booking works from screen to database | M2 | Tests pass; the flow is shown in a video |
| M4 Complete product | 2026-11-28 | All nine functional groups, PA4 package | M3 | All groups run together on the hosted address |
| M5 Tested product | 2026-12-26 | Test documents, fixed defects | M4 | No open defect of High severity; a teammate approved |
| M6 Demo ready | 2026-12-30 | Script, rehearsal, video | M5 | 15 minutes, every member speaks, both journeys work |
| M7 Final package | 2026-12-31 | `PA5-Group09.zip` | M5, M6, reflection of each member | `scripts/package_pa5.py` reports nothing missing |

The critical path is M4 → M5 → M6 → M7. The reflective report does not depend on the tests, so members can write it in parallel. The date of the final submission is announced by the course; if it is earlier than 31 December, M6 and M7 move with it.

## 4. Sprint 4 backlog and progress
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

### 4.1 Progress
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

The figure counts Sprint 4 issues that Jira has not resolved, per day: open issues = created by that day minus resolved (Done) by that day. Nine bug and scope tickets were added on 17 November, which is why the line rises that day.

```mermaid
xychart-beta
    title "Sprint 4: Jira issues not Done"
    x-axis ["11-15", "11-16", "11-17", "11-18", "11-19", "11-20", "11-22", "11-24", "11-26", "11-28"]
    y-axis "Issues" 0 --> 70
    line [60, 52, 58, 57, 57, 57, 57, 57, 57, 49]
```

| Jira status on 2026-11-28 (evening, after the ten Sprint 4 stories were closed) | Issues |
| --- | ---: |
| Done | 20 |
| In Review | 24 |
| In Progress | 2 |
| To Do | 23 |

Jira lags the code. Several issues still marked To Do have merged pull requests, for example SCRUM-85 and #90, SCRUM-86 and #109, SCRUM-88 and #114, and SCRUM-91 and #100. Their owners move these issues once the reviewer approves. Tickets go to Done only after a human review.

### 4.2 Sprint 4 task table
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

The estimate is the Jira original estimate in hours. The reviewer follows the rotation in §2. The last column lists merged pull requests whose title, branch or summary cites the ticket.

| Key | Task | Owner | Reviewer | Due | Est. (h) | Jira status | Merged PRs |
| --- | --- | --- | --- | --- | ---: | --- | --- |
| SCRUM-53 | Agree API boundaries and design-pattern contracts | Hao | Dat | 11-17 | 2 | In Review | #45 |
| SCRUM-54 | Draw C4 context and subsystem views | Hao | Dat | 11-17 | 3 | In Review | — |
| SCRUM-55 | Connect sign-in and onboarding screens | M. Duc | Tri | 11-17 | 3 | Done | #44, #71, #91 |
| SCRUM-56 | Build discovery UI against agreed API shapes | Hao | Dat | 11-17 | 2 | In Review | #44, #56 |
| SCRUM-57 | Implement account authentication and role authorization | M. Duc | Tri | 11-15 | 3 | Done | #53, #71 |
| SCRUM-58 | Implement mentor profile editing and visibility | M. Duc | Tri | 11-15 | 2 | Done | #53 |
| SCRUM-59 | Migrate profiles, courses and mentor scope | Dat | P. Duc | 11-17 | 3 | To Do | — |
| SCRUM-60 | Implement mentor search repository query | Hao | Dat | 11-17 | 2 | In Review | #96 |
| SCRUM-61 | Create executable use-case acceptance matrix | P. Duc | Hao | 11-17 | 2 | In Review | #63, #64, #65, #66, #86, #87, #88 |
| SCRUM-62 | Add authentication and booking regression tests | P. Duc | Hao | 11-17 | 3 | In Review | #63 |
| SCRUM-63 | Implement explainable matching strategy | Hao | Dat | 11-17 | 3 | In Review | — |
| SCRUM-64 | Define and enforce booking-to-workspace transition | Tri | M. Duc | 11-17 | 2 | In Review | — |
| SCRUM-65 | Integrate real discovery with booking navigation | Tri | M. Duc | 11-17 | 3 | In Review | #60 |
| SCRUM-66 | Finish booking error and lifecycle screens | Tri | M. Duc | 11-17 | 2 | In Review | #60 |
| SCRUM-67 | Implement participant workspace and versioned notes API | M. Duc | Tri | 11-16 | 3 | Done | #55 |
| SCRUM-68 | Implement administrator credential-review decisions | M. Duc | Tri | 11-16 | 2 | Done | #82 |
| SCRUM-69 | Migrate workspaces, note versions and revision assets | Dat | P. Duc | 11-16 | 3 | Done | #74 |
| SCRUM-70 | Verify booking database invariants under concurrency | Tri | M. Duc | 11-17 | 2 | To Do | — |
| SCRUM-71 | Automate learner discovery-to-booking journey | P. Duc | Hao | 11-17 | 3 | In Review | #64 |
| SCRUM-72 | Test workspace and admin access boundaries | P. Duc | Hao | 11-17 | 2 | In Review | #86 |
| SCRUM-73 | Implement consented Meowtor adapter and safety boundaries | Hao | Dat | 11-17 | 3 | In Review | — |
| SCRUM-74 | Implement source-linked revision generation service | P. Duc | Hao | 11-17 | 2 | In Review | — |
| SCRUM-75 | Connect shared notes and whiteboard workspace UI | M. Duc | Tri | 11-17 | 3 | Done | #68, #83 |
| SCRUM-76 | Connect post-session revision and retry screens | P. Duc | Hao | 11-17 | 2 | In Review | #68 |
| SCRUM-77 | Persist whiteboard content and session completion | M. Duc | Tri | 11-17 | 3 | Done | #73 |
| SCRUM-78 | Implement course-resource upload and download API | Dat | P. Duc | 11-17 | 2 | In Progress | #76, #98, #114 |
| SCRUM-79 | FG9 resource, catalogue and moderation schema | Dat | P. Duc | 11-17 | 3 | To Do | — |
| SCRUM-80 | FG8 progress aggregation service and API | Dat | P. Duc | 11-17 | 2 | To Do | — |
| SCRUM-81 | Test notes-to-revision persistence and AI failure paths | P. Duc | Hao | 11-17 | 3 | To Do | #65, #104 |
| SCRUM-82 | Test resource ownership and file validation | Dat | P. Duc | 11-17 | 2 | To Do | #87 |
| SCRUM-83 | Document implemented design patterns and component views | Hao | Dat | 11-17 | 3 | In Review | — |
| SCRUM-84 | Record logical deployment view and own Docker support | Hao | Dat | 11-17 | 2 | In Review | — |
| SCRUM-85 | FG7 connected review screens | P. Duc | Hao | 11-17 | 3 | To Do | #90 |
| SCRUM-86 | FG9 resource and moderation screens | Dat | P. Duc | 11-17 | 2 | To Do | #109 |
| SCRUM-87 | Implement eligible reviews and reputation service | P. Duc | Hao | 11-17 | 3 | To Do | #118 |
| SCRUM-88 | Implement content reports, moderation and catalogue API | Dat | P. Duc | 11-17 | 2 | To Do | #114 |
| SCRUM-89 | Audit migration and cross-group data integrity | Dat | P. Duc | 11-17 | 3 | To Do | — |
| SCRUM-90 | FG8 progress calculation and privacy tests | Dat | P. Duc | 11-17 | 2 | To Do | — |
| SCRUM-91 | Independent resources, review, progress and admin journeys | Hao | Dat | 11-17 | 3 | To Do | #88, #100 |
| SCRUM-92 | Reconcile eleven use cases with implemented behavior | P. Duc | Hao | 11-17 | 2 | To Do | — |
| SCRUM-93 | Integrate cross-group contracts and resolve critical defects | Hao | Dat | 11-17 | 3 | In Progress | #122 |
| SCRUM-94 | Audit architecture and final feature evidence | Hao | Dat | 11-17 | 2 | In Review | — |
| SCRUM-95 | Resolve responsive, keyboard and recovery defects | Tri | M. Duc | 11-17 | 3 | In Review | #92, #94, #99, #102, #103, #105, #107, #110, #120 |
| SCRUM-96 | Record narrated complete-app demonstration | Tri | M. Duc | 11-17 | 2 | To Do | — |
| SCRUM-97 | Finalize use-case specifications and change traceability | M. Duc | Tri | 11-17 | 3 | In Progress | — |
| SCRUM-98 | Resolve role and lifecycle acceptance defects | M. Duc | Tri | 11-17 | 2 | Done | #80 |
| SCRUM-99 | Run final persistence and data-regression rehearsal | Dat | P. Duc | 11-17 | 3 | To Do | — |
| SCRUM-100 | Complete functional-group traceability and test report | Dat | P. Duc | 11-17 | 2 | To Do | — |
| SCRUM-101 | Independent integrated complete-app acceptance | Hao | Dat | 11-17 | 3 | To Do | #66, #100 |
| SCRUM-102 | Package PA4 evidence and authentic process records | P. Duc | Hao | 11-17 | 2 | To Do | — |
| SCRUM-103 | Bug: Prevent cold-start migration deadlocks from breaking login | Hao | Dat | 11-17 | — | In Review | #95, #98 |
| SCRUM-104 | Bug: Upgrade vulnerable Next.js and restore production build | Hao | Dat | 11-17 | — | In Review | #93 |
| SCRUM-105 | Bug: Reconcile PR69 credential schema with merged auth migrations | Dat | P. Duc | 11-17 | — | To Do | — |
| SCRUM-106 | Bug: Remove destructive/incompatible schema changes from PR59 | P. Duc | Hao | 11-17 | — | To Do | — |
| SCRUM-107 | Resolve sample-only connection gate and assign real server contract | Tri | M. Duc | 11-17 | — | In Review | #119, #120 |
| SCRUM-108 | Bug: Make resource removal retry storage cleanup after failure | Dat | P. Duc | 11-17 | — | To Do | — |
| SCRUM-109 | Bug: Keep discovery relevance ordering correct across paginated results | Hao | Dat | 11-17 | — | In Review | #96 |
| SCRUM-110 | FG8: connect real progress dashboard and refresh/empty/error states | Dat | P. Duc | 11-17 | — | To Do | — |
| SCRUM-111 | FG1: connect mentor credential submission and admin review screens | M. Duc | Tri | 11-17 | — | Done | #82 |

### 4.3 Definition of Done
Performed: Van Phu Duc, Nguyen Pham Tuan Dat, Lam Chi Hao | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

An item is Done when all of the following hold:
- The behaviour matches its use case and `specs/` entry.
- UI, API and database are connected.
- The `backend`, `frontend` and `docs` CI checks pass.
- Defects are recorded in Jira.
- A different member has approved the pull request.

A document section is Done when its first line names a human performer, reviewer and editor, its PDF is rebuilt, and `scripts/doccheck.py` passes.

## 5. Sprint 5 (PA5) plan
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

PA5 (`docs/pa5/pa5-2026.md`) is worth 130 points: the test plan and test cases (25), the final product demo (100) and the reflective report (5). The final package contains every PA document in its final version.

| Work package | Owner | Reviewer | Output |
| --- | --- | --- | --- |
| Test plan, at least 50 test cases over 5+ use cases, execution and bug report | Van Phu Duc, Nguyen Pham Tuan Dat | Lam Chi Hao | `docs/test/test_plan.md`, `test_cases.md`, `test_reports.md` |
| FG1 and FG4 defect fixes from the campaign | Nguyen Minh Duc | Le Nguyen Anh Tri | Merged fixes with regression tests |
| FG2, FG5 and integration fixes; final acceptance | Lam Chi Hao | Nguyen Pham Tuan Dat | Acceptance report on the final revision |
| FG3 and connections fixes; demo script | Le Nguyen Anh Tri | Nguyen Minh Duc | 15-minute demo plan, with every member presenting one feature |
| FG6 and FG7 fixes | Van Phu Duc | Lam Chi Hao | Merged fixes with regression tests |
| FG8 and FG9 fixes | Nguyen Pham Tuan Dat | Van Phu Duc | Merged fixes with regression tests |
| Reflective report and final package | All members, each writing their own contribution paragraph | Rotation | `PA5-Group09.zip` |

### 5.1 Sprint 5 by week
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

The account of the weeks comes from Lam Chi Hao on 24 December. Pull requests and commits confirm the parts that left a trace.

| Week | Work | Trace |
| --- | --- | --- |
| 1, about 3–9 Dec | UI and UX. Le Nguyen Anh Tri polished the screens, and the others tried them and gave feedback face to face. Nguyen Pham Tuan Dat finished the study feed | PR #129; the feedback was spoken, so GitHub has no record of it |
| 2, about 10–16 Dec | The team checked the system as a whole: functional and non-functional requirements, functional groups, test cases, specifications, hosting. A quieter week | SCRUM-114, SCRUM-115 |
| 3 and 4, from 17 Dec | Final examinations, so little work until the team met on 23 December. All five members were present at the meetings of this sprint. Decisions on 23 December: record a demo video, and collect the input of every member for the reflective report | PR #130; SCRUM-116 to SCRUM-131 |

### 5.2 Sprint 5 backlog
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

| Key | Task | Owner | Reviewer | Due | Status on 2026-12-24 |
| --- | --- | --- | --- | --- | --- |
| SCRUM-112 | UI and UX polish with feedback | Le Nguyen Anh Tri | Nguyen Minh Duc | Week 1 | In Review |
| SCRUM-113 | Study feed | Nguyen Pham Tuan Dat | Lam Chi Hao | Week 1 | In Review; PR #129 is approved and merged |
| SCRUM-114, 115 | Review of the system; lessons from the PA4 feedback | Lam Chi Hao | Nguyen Pham Tuan Dat | Week 2 | In Review |
| SCRUM-116, 118 | Test campaign, non-functional tests, defect fixes | Lam Chi Hao | Nguyen Pham Tuan Dat | 2026-12-26 | In Review |
| SCRUM-117 | Account suspension (UC-16) | Lam Chi Hao | Nguyen Pham Tuan Dat | 2026-12-26 | In Review |
| SCRUM-119, 121, 123, 125, 127 | Reflection input, one per member | Each member | Rotation | 2026-12-28 | To Do; started for Lam Chi Hao |
| SCRUM-120, 122, 124, 126, 128 | Demo part, one per member | Each member | Rotation | 2026-12-29 | To Do |
| SCRUM-129 | Rehearsal and video | Lam Chi Hao | Le Nguyen Anh Tri | 2026-12-30 | To Do |
| SCRUM-130 | Sprint review and retrospective | All members | — | 2026-12-31 | To Do |
| SCRUM-131 | Final package | Lam Chi Hao | Nguyen Pham Tuan Dat | 2026-12-31 | To Do |

The table at the start of this section shows the owners planned in November. The test work moved from Van Phu Duc and Nguyen Pham Tuan Dat to Lam Chi Hao because of the examinations.

## 6. Deliverables
Performed: Van Phu Duc, Nguyen Pham Tuan Dat, Lam Chi Hao | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

| Assignment | Required delivery | Location | Owner (Jira) |
| --- | --- | --- | --- |
| PA1 | Proposal, survey, team contract, tooling | `docs/management/`, `docs/pa1/` | Whole team (Sprint 1) |
| PA2 | Plan, vision, Spec Kit initialisation and training | `docs/management/project_plan.md`, `docs/requirements/vision_document.md`, `specs/constitution.md` | Whole team (Sprint 2) |
| PA3 | Revised plan and vision, `Changes.md`, 11 use cases with prototypes, booking group, demo | `docs/requirements/use_cases.md`, `specs/001-session-booking/`, `docs/pa3-submission/` | Whole team (Sprint 3) |
| PA4 A | Revised use cases and `Changes.md` | `docs/requirements/use_cases.md`, `Changes.md` | Nguyen Minh Duc (SCRUM-43, SCRUM-97), Van Phu Duc (SCRUM-92) |
| PA4 B–D | Tech stack, C4 levels 1–3, deployment diagram | `docs/analysis-and-design/software_architecture_document.md` | Lam Chi Hao (SCRUM-44) |
| PA4 E | Authentication and Discovery end to end with Spec Kit, narrated video | `specs/003-auth-identity/`, `specs/004-mentor-profile/`, `specs/008-mentor-connections/`, `backend/`, `frontend/` | Nguyen Minh Duc (SCRUM-45), Lam Chi Hao (SCRUM-48), Le Nguyen Anh Tri (SCRUM-96) |
| PA4 F | AI usage report, weekly report with Jira screenshots | `docs/management/ai_usage_appendix.md`, `docs/management/weekly_reports/` | Van Phu Duc (SCRUM-102) |
| PA5 | Tests, final demo, reflection, final package | §5 | §5 |

Every document ships as Markdown plus PDF, built by `scripts/md2pdf.py` and checked by `scripts/doccheck.py`. `scripts/package_pa4.py` builds `PA4-Group09.zip` from an allowlist of files.

## 7. Risk register
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

We manage risk in four steps. **Identify:** at sprint planning, from the list of risk types. **Analyse:** probability (very low to very high) and effect (insignificant, tolerable, serious, catastrophic). **Plan:** avoid the risk, minimise its effect, or prepare a contingency. **Monitor:** look at the indicator in each Scrum meeting and in the retrospective.

### 7.1 Register

| ID | Risk | Type | Affects | Probability | Effect | Strategy | Indicator |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R1 | Members have no time during examinations | People | Project | Very high | Serious | **Contingency:** work that needs one person is done first; parts that need everyone are short and have a date | No commit for a week |
| R2 | The effort is estimated too low | Estimation | Project | High | Serious | **Minimise:** tasks of two to three hours; one day kept free for integration | Tasks still open at the end of the sprint |
| R3 | Documents and code say different things | Organisational | Product | High | Serious | **Minimise:** behaviour is written from merged code; test tables are generated; CI refuses old PDFs | `doccheck` fails |
| R4 | Process records are missing or written late | Organisational | Project | Very high | Serious | **Minimise:** minutes on the day of the meeting; a late record says that it is late | A meeting without a record after one day |
| R5 | The AI provider is slow or not available | Technology | Product | High | Tolerable | **Contingency:** study without AI, retry, a clear message; show this in the demo if it happens | 503 answers in the log |
| R6 | AI tools write code or tests that look right and are wrong | Tools | Product | High | Serious | **Minimise:** expected results come from the use cases; a teammate reviews; tests with random input | A defect in code whose tests pass |
| R7 | Private notes or a homework request reach the AI provider | Requirements | Product, users | Low | Catastrophic | **Avoid:** two consents, input check, only the notes are sent | TC-14-02, 03, 06, 07 fail |
| R8 | Two learners get the same time | Technology | Product | Very low | Serious | **Avoid:** row lock and unique index | TC-03-04, NT-04 fail |
| R9 | The hosted database differs from the migrations | Technology | Product | Low | Catastrophic | **Avoid:** only migrations change the schema; they only add | Start-up error on the hosted address |
| R10 | Free hosting limits stop the demo | Technology | Business | Moderate | Serious | **Contingency:** the demo runs on a local build; the hosted address is shown for a short time | Slow first request, upload over 4.5 MB fails |
| R11 | Work is spread unevenly over the members | People | Project | High | Serious | **Minimise:** one owner per functional group; each member presents and explains their own part | Commits and pull requests per member |
| R12 | Requirements change after feedback | Requirements | Project, product | Moderate | Tolerable | **Minimise:** one sprint per PA; feedback becomes a written rule | New comments on an old document |

### 7.2 Monitoring

| Risk | What happened | Change |
| --- | --- | --- |
| R1 | Came true in weeks 2 and 3 of Sprint 5 | One member did the test work; the others get short, dated tasks |
| R2 | Came true in Sprint 4: the end moved from 19 to 28 November | Sprint 5 has fewer and larger packages, and a free day before the package |
| R4 | Came true in Sprint 5: the Jira sprint was created on 24 December | Backfilled tickets are labelled, and the plan says so |
| R5 | Came true on 24 December: Gemini answered 503 in the test runs | The failure message and retry worked; the web server's wait was too short (BUG-12, fixed). A lighter model answered and showed BUG-16, also fixed |
| R6 | Came true: a generated test had the wrong limit (BUG-06), and generated tests never used Vietnamese text (BUG-07, BUG-09) | Property tests and a review of all generated tests |
| R9 | Came true in Sprint 4 (PR #75) | `012_connections_reconcile.sql` brought both back together |

