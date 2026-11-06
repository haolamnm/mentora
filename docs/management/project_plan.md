# Software Development Plan (Project Plan)
## Mentora - Peer Tutoring & Collaborative Study Platform

**Course:** CSC13002 - Introduction to Software Engineering (24C04)  
**Author:** Duc Van, Dat Nguyen  
**Review:** Hao Lam  
**Edit:** Tri Le, Duc Nguyen  
**Version:** 1.3  
**Date:** 2026-11-06

## **1. Scope and Project Planning**
*Author: Duc Van, Dat Nguyen | Review: Hao Lam | Edit: Tri Le*

### **1.1 Project Overview**
*Author: Duc Van | Review: Hao Lam | Edit: Tri Le*

Mentora is a web-based peer tutoring and collaborative learning platform for secondary, high-school, and university students. The system connects learners with verified peer mentors through Meowtor's semantic compatibility matching, supports conflict-free session booking, and provides a two-person shared academic workspace with collaborative notes and an interactive whiteboard. Meowtor also generates pre-session diagnostic briefs, post-session concept summaries, quizzes, and flashcards, while remaining a learning booster that never teaches directly or solves homework and exams. Ratings, reputation badges, a course resource repository, and admin verification complete the trust and quality loop.

The project addresses a common challenge in school and university learning: students often need timely academic support, but access to affordable, curriculum-grounded tutors and structured learning guidance is limited. Mentora provides a practical solution by helping students discover compatible mentors, book sessions without scheduling friction, collaborate in a focused workspace, and retain concepts through active recall without relying on a complex enterprise architecture.

### **1.2 Scope of the Project**
*Author: Duc Van | Review: Hao Lam | Edit: Tri Le*

This project covers the design and implementation of the core features required to support a functioning tutoring ecosystem between students and tutors.

#### In Scope
- User registration, authentication, and role-based access for students, mentors, and administrators.
- Meowtor-powered mentor discovery with semantic compatibility matching, search, and filters.
- Mentor profile management and verification workflow.
- Session booking, scheduling, rescheduling, and conflict-free slot locking.
- Two-person shared academic workspace with WYSIWYG notes and an interactive whiteboard.
- Meowtor AI diagnostic intake, pre-session study briefs, post-session summaries, quizzes, and flashcards that do not teach directly or solve homework and exams.
- Ratings, reputation badges, and Koban rewards after sessions.
- Course resource repository with uploads, tagging, preview, bookmarks, and downloads.
- Administrative verification, moderation, and course catalogue management.
- Documentation, testing, deployment, and Scrum-based project coordination.

#### Out of Scope
- Full mobile application development for iOS and Android in the initial phase.
- Real-time video conferencing infrastructure beyond lightweight integration support in the prototype.
- Payment processing or monetization systems for tutors.
- Large-scale enterprise analytics and advanced recommendation systems beyond basic matching logic.
- Highly complex AI model fine-tuning or large-scale generative features outside the academic scope of the project.

### **1.3 Project Objectives**
*Author: Duc Van | Review: Hao Lam | Edit: Tri Le*

The main objectives of Mentora are as follows:

1. Provide a simple and reliable way for students to find academic support in courses they are struggling with.
2. Improve tutoring accessibility by matching students to verified mentors based on subject expertise, availability, and learning goals.
3. Support collaborative learning through a two-person shared workspace, collaborative notes, a whiteboard, and curated study resources.
4. Integrate a Meowtor AI companion that encourages conceptual reasoning instead of directly giving answers, and never solves assignments or exams.
5. Help students retain knowledge through diagnostic study briefs, post-session summaries, adaptive study plans, quizzes, and flashcards.
6. Build the platform using affordable and student-friendly technology so it remains practical for classroom deployment.
7. Maintain a clear development process through Scrum planning, task tracking, and documentation.

### **1.4 Team Allocation and Responsibilities**
*Author: Hao Lam | Review: Tri Le | Edit: Dat Nguyen*

The project is developed by a five-member team. Each member is assigned responsibilities based on technical strengths, delivery priorities, and project coordination needs.

| Member | Role | Main Responsibilities |
|---|---|---|
| Hao Lam | Team Lead / Architecture | Project direction, architecture design, Git workflow, documentation integration, system coordination |
| Dat Nguyen | Data Engineer & Tester | Requirement validation, survey analysis, Jira setup, testing, quality assurance |
| Nguyen Minh Duc | Full Stack Engineer | Use case development, interface design support, feature implementation |
| Duc Van | Data Engineer & Tester | Risk management, governance, documentation quality, testing coordination |
| Tri Le | Full Stack Engineer | Frontend implementation, feature development, documentation review |

The team follows a cooperative workflow where design, implementation, testing, and documentation are developed in parallel to ensure each sprint produces a usable and reviewable product increment.

### **1.5 Functional Decomposition and Work Breakdown Structure (WBS)**
*Author: Hao Lam | Review: Tri Le | Edit: Duc Nguyen*

The project is decomposed into functional work packages that correspond to the main product capabilities and delivery phases. Each package is designed to produce a verifiable outcome and support the Scrum-based development workflow.

#### 1.5.1 Account Registration and Role Setup
*Author: Hao Lam | Review: Tri Le | Edit: Duc Nguyen (inherits Section 1.5 attribution)*
- Register and authenticate users through Google SSO or academic credentials.
- Collect role (Student or Mentor) and academic level (Secondary, High School, University) during onboarding.
- Provision role-specific dashboards and navigation permissions.
- Enforce account status, suspended-account handling, and role-based access control.

#### 1.5.2 Meowtor-Powered Mentor Discovery and Semantic Matching
*Author: Hao Lam | Review: Tri Le | Edit: Duc Nguyen (inherits Section 1.5 attribution)*
- Present goal-driven compatibility cards and comprehensive mentor profiles.
- Evaluate course syllabi, natural-language learning goals, and schedule overlap.
- Display a transparent compatibility percentage with contextual match rationale.
- Support course, subject, academic level, availability, rating, and fee filters.

#### 1.5.3 Session Booking and Smart Schedule Coordinator
*Author: Hao Lam | Review: Tri Le | Edit: Duc Nguyen (inherits Section 1.5 attribution)*
- Allow mentors to publish availability and students to book 30- or 60-minute slots.
- Prevent double-booking with atomic database locks and 10-minute temporary holds.
- Support confirmation, cancellation, rescheduling, and calendar synchronization.
- Provision the shared workspace automatically when a booking is confirmed.

#### 1.5.4 Two-Person Shared Academic Workspace
*Author: Hao Lam | Review: Tri Le | Edit: Duc Nguyen (inherits Section 1.5 attribution)*
- Provide real-time dual-cursor WYSIWYG note co-authoring with rich formatting, checklists, LaTeX, and code blocks.
- Provide an interactive infinite whiteboard supporting stylus, touch, and mouse input.
- Allow whiteboard snapshots and tagged notes to feed post-session AI processing.
- Enforce private access so only the two session participants can open the workspace.

#### 1.5.5 AI Diagnostic Intake
*Author: Hao Lam | Review: Tri Le | Edit: Duc Nguyen (inherits Section 1.5 attribution)*
- Ask the mentee 2-3 targeted diagnostic questions during booking.
- Structure the answers into a concise pre-session Study Brief for the mentor.
- Keep the brief grounded in the selected course, topic, and learning goal.
- Provide a safe fallback when the AI service is unavailable.

#### 1.5.6 Post-Session Concept Synthesis
*Author: Hao Lam | Review: Tri Le | Edit: Duc Nguyen (inherits Section 1.5 attribution)*
- Convert collaborative session notes into an executive concept summary.
- Highlight key formulas, definitions, and mentor recommendations.
- Generate a 3-day adaptive study plan for revision.
- Preserve raw notes if synthesis fails and offer regeneration.

#### 1.5.7 Practice Quiz and Flashcard Generator
*Author: Hao Lam | Review: Tri Le | Edit: Duc Nguyen (inherits Section 1.5 attribution)*
- Generate 3-5 diagnostic self-assessment quiz questions from session content.
- Generate spaced-repetition flashcards with Hard, Good, and Easy ratings.
- Add generated items to the student's personal revision queue.
- Keep outputs grounded in mentor-approved notes and session content.

#### 1.5.8 Ratings, Reputation Badges, and Koban Rewards
*Author: Hao Lam | Review: Tri Le | Edit: Duc Nguyen (inherits Section 1.5 attribution)*
- Collect multi-dimensional ratings for clarity, patience, and punctuality.
- Aggregate review data into mentor rating averages and public profiles.
- Award verified competence badges and Koban reputation points.
- Support admin review of suspicious or low-quality feedback.

#### 1.5.9 Course Resource Repository
*Author: Hao Lam | Review: Tri Le | Edit: Duc Nguyen (inherits Section 1.5 attribution)*
- Allow mentors to upload course-grounded study sheets, cheat sheets, and past-exam walkthroughs.
- Tag resources by course code, week, and topic.
- Support bookmarking, preview, download, and download counters.
- Use direct-to-storage uploads and access control to keep storage costs and exposure low.

#### 1.5.10 Admin Verification and Content Moderation
*Author: Hao Lam | Review: Tri Le | Edit: Duc Nguyen (inherits Section 1.5 attribution)*
- Verify mentor transcripts, certificates, and academic credentials.
- Manage the global course catalogue.
- Review reported content, profiles, and reviews.
- Enforce academic integrity and community standards within the 24-hour response target.

#### 1.5.11 Documentation, Quality Assurance, and Delivery
*Author: Hao Lam | Review: Tri Le | Edit: Duc Nguyen (inherits Section 1.5 attribution)*
- Maintain project documentation for requirements, design, management, and testing.
- Define acceptance criteria for each sprint deliverable.
- Validate functionality through test cases, bug review, and user flow checks.
- Prepare final presentations, reports, deployment evidence, and versioned project artifacts.

This decomposition yields **11 functional groups**: 10 product capability groups (WBS 1.5.1-1.5.10) and 1 delivery group (WBS 1.5.11, documentation, quality assurance, and delivery). The PA2 wording "10 functional groups" referred to the product groups only; this revision makes the split explicit so that the plan, the vision document, and the use-case model use one consistent count. The delivery group is a real workstream with owners, tasks, and exit criteria, not a placeholder.

### **1.6 Schedule and Build Plan**
*Author: Duc Van, Hao Lam | Review: Dat Nguyen | Edit: Tri Le*

The project follows five PA-aligned sprints. Dates below use the windows agreed in the team contract; exact submission times are confirmed at each Sprint Planning meeting.

#### 1.6.1 Sprint Calendar
*Author: Duc Van, Hao Lam | Review: Dat Nguyen | Edit: Tri Le*

| Sprint | Assignment | Planned Window | Main Output |
|---|---|---|---|
| Sprint 1 | PA1 | 2026-10-01 to 2026-10-16 | Project proposal, existing-app survey, team contract, tool setup, initial architecture and vision |
| Sprint 2 | PA2 | 2026-10-17 to 2026-11-06 | Project plan v1.2, vision document v1.2, Spec Kit initialization, backlog baseline |
| Sprint 3 | PA3 | 2026-11-07 to 2026-11-27 | Revised plan and vision, full use-case model and specification with prototypes, Account Registration and Role Setup FG, PA3 package |
| Sprint 4 | PA4 | 2026-11-28 to 2026-12-18 | C4 architecture and deployment documentation, Discovery FG, Booking FG, generated tests, PA4 package |
| Sprint 5 | PA5 | 2026-12-19 to 2026-12-31 | Remaining seven product FGs (1.5.4-1.5.10), final delivery group (1.5.11), at least 50 executed test cases, bug report, live deployment, final demo, reflective report, PA5 package |

Internal completion targets remain 24-48 hours before each course submission deadline, consistent with the team contract.

**Measured velocity and PA3 re-baseline.** Sprint 2 closed 18 of 18 committed Jira issues (SCRUM-15 to SCRUM-32) within 15 working days, which is 1.2 completed issues per working day and 3.6 issues per member per sprint. A normal 15-working-day sprint therefore has a capacity of 18 tasks. Sprint 3 commits 20 tasks (S3-01 to S3-20); the 2-task overcommit is absorbed by running the two PA3 document tasks in parallel with implementation and by the 2026-11-25 freeze. Sprint 4 is re-baselined to 18 core tasks plus 3 time-boxed readiness spikes, with S4-19, S4-20, S4-R4, S4-R5, and S4-R6 moved to Sprint 5. Sprint 5 spans 9 holiday-adjusted working days, so its measured capacity is about 11 tasks; the 27-task list is delivered by running documentation, testing, and packaging tasks in parallel and by reducing the depth (not the presence) of the resource-repository and analytics items. The resulting variance is tracked as R17 and protected by the 2026-12-26 to 2026-12-29 buffer.

#### 1.6.2 Build Plan
*Author: Duc Van, Hao Lam | Review: Dat Nguyen | Edit: Tri Le*

| Build | Sprint | Target Date | Scope | Purpose |
|---|---|---|---|---|
| B0 | Sprint 2 | 2026-11-06 | Repository scaffold, Spec Kit initialization, database schema draft, UI prototype | Implementation baseline |
| B1 | Sprint 3 | 2026-11-22 | Authentication FG complete with seeded roles and onboarding | PA3 demo and internal verification |
| B2 | Sprint 4 | 2026-12-13 | Discovery and Booking FGs complete and integrated | PA4 demo and generated tests |
| B3 | Sprint 5 | 2026-12-25 | All 11 functional groups feature-complete (10 product + 1 delivery) | Test execution and defect fixing |
| B4 | Sprint 5 | 2026-12-29 | Release candidate deployed with demo data | Final demo and submission |
| B4-buffer | Sprint 5 | 2026-12-26 to 2026-12-29 | Integration, regression, and defect-fix buffer before the release candidate | Protects the release candidate from carry-over defects |

Each build must be reproducible from the `main` branch and pass the sprint's smoke test before it is used for a demo or test execution. The backlogs in Sections 1.7-1.9 are derived from `project_proposal.md`, `PAs/PA3-2026.md`, `PAs/PA4-2026.md`, `PAs/PA5-2026.md`, `use_cases.md`, `software_architecture_document.md`, and the test documents. The 11 functional groups (10 product plus 1 delivery) are the baseline.

The schedule is re-baselined for a five-person student team using the measured Sprint 2 velocity in Section 1.6.1. Sprint 3 and Sprint 4 produce reviewable increments; Sprint 5 is protected by starting Sprint 5 enablers during Sprint 4, freezing features on 2026-12-25, and reserving 2026-12-26 to 2026-12-29 as a named integration and defect-fix buffer before the release candidate on 2026-12-29. Each milestone is reviewed in Scrum meetings to identify blockers early and adjust priorities where necessary.

### **1.7 Sprint 3 Backlog — Use Cases, Specification, and Authentication (PA3)**
*Author: Nguyen Minh Duc | Review: Hao Lam | Edit: Duc Van*

Sprint 3 corresponds to PA3. The sprint completes the second submission of the project plan and vision document, produces the full use-case model and specification with prototype screenshots, and delivers the first functional group end-to-end: Account Registration and Role Setup. Tasks not tied to a PA3 section are included because they are required for the Sprint 3 demo, testing evidence, or Sprint 4 readiness.

#### 1.7.1 Sprint Goal and Dates
*Author: Nguyen Minh Duc | Review: Hao Lam | Edit: Duc Van*

| Item | Detail |
|---|---|
| Sprint window | 2026-11-07 to 2026-11-27 |
| Sprint goal | Deliver a reviewed PA3 package and a working authentication FG with role onboarding, protected routes, and a narrated demo. |
| Internal freeze | 2026-11-25 |
| Submission target | 2026-11-27 |
| Definition of Done | Code implemented, tests pass, at least one peer approves the PR, and documentation plus Jira are updated (team contract Section 4). |

#### 1.7.2 Detailed Task Backlog
*Author: Nguyen Minh Duc | Review: Hao Lam | Edit: Duc Van*

**Documents and specification**

| ID | Task | Owner | Reviewer | Target date | Deliverable / exit criterion |
|---|---|---|---|---|---|
| S3-01 | Create the PA3 Jira sprint, assign tasks, and record Sprint Planning minutes | Tri Le | Hao Lam | 2026-11-09 | Jira sprint with owners and planning minutes |
| S3-02 | Revise the project plan, WBS, schedule, risks, and Changes.md entry | Duc Van | Hao Lam | 2026-11-18 | `project_plan.md` v1.3 and Changes.md section |
| S3-03 | Revise the vision document against PA2 TA feedback and the 11-group baseline (10 product + delivery) | Tri Le | Hao Lam | 2026-11-18 | `vision_document.md` v1.3 and Changes.md section |
| S3-04 | Update the Mermaid use-case diagram with actors and include/extend/generalization relationships | Nguyen Minh Duc | Hao Lam | 2026-11-16 | Use-case diagram covering all 11 UCs |
| S3-05 | Revise UC-01 to UC-06 specifications: flows, preconditions, postconditions, and special requirements | Nguyen Minh Duc | Tri Le | 2026-11-20 | Updated UC-01 to UC-06 |
| S3-06 | Revise UC-07 to UC-11 specifications: flows, preconditions, postconditions, and special requirements | Tri Le | Nguyen Minh Duc | 2026-11-20 | Updated UC-07 to UC-11 |
| S3-07 | Build the requirement traceability matrix (proposal FG ↔ vision FG ↔ UC ↔ prototype) and close gaps | Dat Nguyen | Hao Lam | 2026-11-21 | Traceability matrix and gap list |
| S3-08 | Extend the UI prototype for missing flows and capture screenshots for every UC | Tri Le | Nguyen Minh Duc | 2026-11-21 | Updated prototype and embedded screenshots |
| S3-09 | Consolidate Changes.md for PA3 and verify every revised section is listed | Duc Van | Hao Lam | 2026-11-24 | Single review-ready Changes.md |

**Authentication functional group (FG1)**

| ID | Task | Owner | Reviewer | Target date | Deliverable / exit criterion |
|---|---|---|---|---|---|
| S3-10 | Run Spec Kit specify → plan → tasks for FG1 and commit artifacts under `/src` | Nguyen Minh Duc | Hao Lam | 2026-11-12 | Spec Kit spec, plan, and tasks |
| S3-11 | Create users, roles, onboarding, account-status schema, migrations, RLS policies, and seed data | Dat Nguyen | Duc Van | 2026-11-14 | Migrations and seed script |
| S3-12 | Implement Google token verification, JWT cookie, onboarding, RBAC middleware, and suspended-account handling | Hao Lam | Nguyen Minh Duc | 2026-11-19 | FastAPI auth endpoints |
| S3-13 | Implement sign-in, onboarding, role dashboards, and protected routes | Tri Le | Nguyen Minh Duc | 2026-11-19 | Next.js authentication UI |
| S3-14 | Integrate FG1 end-to-end and verify first login, denied OAuth, suspended account, and RBAC | Nguyen Minh Duc | Hao Lam | 2026-11-22 | Working authentication FG |
| S3-15 | Generate and refine auth tests, execute them, and record results | Dat Nguyen | Duc Van | 2026-11-23 | Auth test cases and execution record |
| S3-16 | Record a narrated demo video of FG1 and upload it as unlisted or public | Tri Le | Hao Lam | 2026-11-24 | Video link |

**Testing, reports, and delivery**

| ID | Task | Owner | Reviewer | Target date | Deliverable / exit criterion |
|---|---|---|---|---|---|
| S3-17 | Compile the Sprint 3 AI usage report and interaction log | Duc Van | Dat Nguyen | 2026-11-25 | Updated AI usage appendix |
| S3-18 | Write the weekly report covering planning, two Scrum meetings, review, and Jira screenshots | Dat Nguyen | Hao Lam | 2026-11-26 | Weekly report with Jira evidence |
| S3-19 | Run Sprint Review and retrospective, then update Jira statuses and velocity | Tri Le | Hao Lam | 2026-11-25 | Review notes and updated Jira |
| S3-20 | Build PDFs, verify links and screenshots, export the Git log, and package `PA3-Group09.zip` | Hao Lam | Tri Le | 2026-11-27 | Submission package |

#### 1.7.3 Sprint Ceremonies
*Author: Nguyen Minh Duc | Review: Hao Lam | Edit: Duc Van*

| Ceremony | Date | Facilitator | Purpose |
|---|---|---|---|
| Sprint Planning | 2026-11-09 | Tri Le | Confirm scope, Jira tasks, owners, and dependencies |
| Scrum 1 | 2026-11-16 | Tri Le | Review use-case and Auth progress; resolve blockers |
| Scrum 2 | 2026-11-23 | Tri Le | Verify integration, tests, demo video, and submission readiness |
| Sprint Review and Retrospective | 2026-11-25 | Hao Lam | Demo the Auth FG, review exit criteria, record improvements |

#### 1.7.4 Sprint 3 Exit Criteria
*Author: Nguyen Minh Duc | Review: Hao Lam | Edit: Duc Van*

- PA3 sections A-F have owner-reviewed drafts by 2026-11-25.
- The Mermaid use-case diagram covers all 11 use cases with actors and include/extend/generalization relationships where applicable.
- Every use case has a complete specification and prototype screenshots for its main and alternative flows.
- Authentication works end-to-end on a clean environment, including first login, denied OAuth, suspended account, and RBAC checks.
- Spec Kit artifacts, auth tests, demo video, Changes.md, AI usage log, weekly report, and Jira evidence are included in `PA3-Group09.zip`.
- No open Critical or High defect remains in authentication; any known gap is recorded in the Sprint Review.

---

### **1.8 Sprint 4 Backlog — Architecture, Discovery, and Booking (PA4)**
*Author: Nguyen Minh Duc | Review: Hao Lam | Edit: Duc Van*

Sprint 4 corresponds to PA4. It delivers the revised use-case specification, the full C4 architecture and deployment documentation, and two additional functional groups end-to-end: Mentor Discovery & Semantic Matching and Session Booking & Smart Schedule Coordinator. Per the PA2 guidance, owners and exact dates are assigned at Sprint 4 Planning; this section lists the planned backlog.

#### 1.8.1 Sprint Goal and Dates
*Author: Nguyen Minh Duc | Review: Hao Lam | Edit: Duc Van*

| Item | Detail |
|---|---|
| Sprint window | 2026-11-28 to 2026-12-18 |
| Sprint goal | Deliver a documented architecture that matches the code and two working core FGs: discovery with compatibility scoring and conflict-free booking. |
| Sprint Planning | 2026-11-30 |
| Scrum meetings | 2026-12-07 and 2026-12-14 |
| Sprint Review and internal freeze | 2026-12-16 |
| Submission target | 2026-12-18 |
| Definition of Done | Code implemented, tests pass, at least one peer approves the PR, and documentation plus Jira are updated (team contract Section 4). |

#### 1.8.2 Planned Task Backlog
*Author: Nguyen Minh Duc | Review: Hao Lam | Edit: Duc Van*

**Documents and architecture**

| ID | Planned task | Expected output |
|---|---|---|
| S4-01 | Revise the use-case model and specifications from PA3 feedback; update Changes.md | Use-case document v1.4 and Changes.md section |
| S4-02 | Finalize the tech-stack table for frontend, edge, backend, database, storage, and AI | Complete tech-stack section |
| S4-03 | Draw and explain the C4 Level 1 System Context diagram | Context diagram with actors and external systems |
| S4-04 | Draw and explain the C4 Level 2 Container diagram with technologies and protocols | Container diagram and per-container descriptions |
| S4-05 | Draw and explain the C4 Level 3 frontend component diagram | Frontend components, responsibilities, and interactions |
| S4-06 | Draw and explain the C4 Level 3 backend component diagram | Backend components, responsibilities, and interactions |
| S4-07 | Draw the deployment diagram mapping containers to infrastructure nodes | Deployment diagram with nodes, services, and protocols |
| S4-08 | Audit the architecture diagrams against the actual code and correct inconsistencies | Consistency checklist and corrected diagrams |

**Discovery and booking implementation**

| ID | Planned task | Expected output |
|---|---|---|
| S4-09 | Run Spec Kit specify → plan → tasks for FG2 Discovery and Semantic Matching | Spec Kit artifacts for FG2 |
| S4-10 | Run Spec Kit specify → plan → tasks for FG3 Booking and Smart Schedule | Spec Kit artifacts for FG3 |
| S4-11 | Create course, mentor profile, availability, booking, and compatibility data models with constraints and RLS | Migrations and seed data |
| S4-12 | Implement search, filter, and mentor-profile APIs plus the semantic compatibility service with Gemini fallback | Discovery backend endpoints |
| S4-13 | Implement the discovery feed, filters, compatibility cards, and mentor profile UI | Discovery frontend |
| S4-14 | Implement booking APIs with atomic slot lock, 10-minute hold, conflict response, cancel, reschedule, and calendar sync | Booking backend endpoints |
| S4-15 | Implement the booking calendar, slot selection, confirmation, cancel, and reschedule UI | Booking frontend |
| S4-16 | Generate tests with Spec Kit and run smoke and end-to-end checks for both FGs | Test artifacts and execution record |
| S4-17 | Record a narrated demo video for Discovery and Booking | Video link |

**Quality, reports, and release**

| ID | Planned task | Expected output |
|---|---|---|
| S4-18 | Update the project plan, Jira backlog, risk register, and Sprint 5 backlog with actual progress | Revised plan and Jira evidence |
| S4-19 | Compile the AI usage report and weekly report with Jira screenshots | PA4 reports |
| S4-20 | Build PDFs, verify diagrams, export the Git log, and package `PA4-Group09.zip` | Submission package |

#### 1.8.3 Sprint 5 Readiness Tasks
*Author: Nguyen Minh Duc | Review: Hao Lam | Edit: Duc Van*

These tasks do not count toward the two required PA4 functional groups, but they reduce the risk of completing seven FGs in Sprint 5. They must be merged or documented as technical decisions before Sprint 4 ends.

| ID | Readiness task | Expected output |
|---|---|---|
| S4-R1 | Realtime notes spike with WebSocket/CRDT and dual cursor | Technical decision and working prototype |
| S4-R2 | Whiteboard spike with infinite canvas, stylus/touch, and snapshot | Library decision and prototype |
| S4-R3 | Prompt guard and structured AI output prototype for summaries and flashcards | Guardrail prompt and response contract |
| S4-R4 | R2 presigned upload and download spike | Proof of direct storage flow |
| S4-R5 | Admin verification scaffold | Role guard and queue shell |
| S4-R6 | Draft data models for workspace notes, AI outputs, flashcards, reviews, and resources | Migration draft for Sprint 5 |

#### 1.8.4 Sprint 4 Exit Criteria
*Author: Nguyen Minh Duc | Review: Hao Lam | Edit: Duc Van*

- The revised use-case specification and Changes.md are complete and internally reviewed.
- The tech-stack table, C4 Level 1-3 diagrams, and deployment diagram match the actual implementation.
- Discovery and Booking work end-to-end, including compatibility scoring, filters, slot locking, temporary holds, conflict handling, cancel, and reschedule.
- Spec Kit artifacts and generated tests are included, and the demo video is recorded.
- The Sprint 5 readiness tasks are merged or documented, and the Sprint 5 backlog is updated with actual progress.
- No open Critical or High defect remains in Discovery or Booking.

---

### **1.9 Sprint 5 Backlog — Completion, Testing, Deployment, and Demo (PA5)**
*Author: Nguyen Minh Duc | Review: Hao Lam | Edit: Duc Van*

Sprint 5 corresponds to PA5 and is the highest-risk sprint. It completes the remaining seven product functional groups (1.5.4-1.5.10), finishes the delivery group (1.5.11), executes at least 50 test cases across at least five use cases, fixes defects, deploys the product, and delivers the final demo and package. Owners and exact dates are assigned at Sprint 5 Planning; every task will have exactly one owner and one reviewer.

#### 1.9.1 Sprint Goal and Dates
*Author: Nguyen Minh Duc | Review: Hao Lam | Edit: Duc Van*

| Item | Detail |
|---|---|
| Sprint window | 2026-12-19 to 2026-12-31 |
| Sprint goal | Complete all 11 functional groups (10 product + 1 delivery), pass the test exit criteria, deploy a working release, and deliver the final demo and package. |
| Sprint Planning | 2026-12-21 |
| Scrum meetings | 2026-12-23 and 2026-12-28 |
| Feature-complete build B3 | 2026-12-25 |
| Integration and defect-fix buffer | 2026-12-26 to 2026-12-28 |
| Sprint Review and release candidate B4 | 2026-12-29 |
| Submission target | 2026-12-31 |
| Definition of Done | Code implemented, tests pass, at least one peer approves the PR, and documentation plus Jira are updated (team contract Section 4). |

#### 1.9.2 Feature Completion Backlog
*Author: Nguyen Minh Duc | Review: Hao Lam | Edit: Duc Van*

| ID | Planned task | Expected output |
|---|---|---|
| S5-01 | FG4 Workspace: real-time dual-cursor WYSIWYG notes with headings, lists, checklists, LaTeX, and code blocks | Working collaborative notes editor |
| S5-02 | FG4 Whiteboard: infinite canvas with stylus/touch input and snapshot-to-notes | Working whiteboard and note integration |
| S5-03 | FG5 AI diagnostic intake: 2-3 questions and grounded Study Brief | Booking-time intake and mentor brief |
| S5-04 | FG6 Post-session synthesis: executive summary and 3-day adaptive study plan | Generated synthesis with fallback |
| S5-05 | FG7 Practice quiz and flashcards: 3-5 questions, spaced-repetition deck, Hard/Good/Easy ratings | Student revision queue |
| S5-06 | FG8 Ratings and reputation: clarity, patience, punctuality, badges, and Koban points | Review flow and reputation update |
| S5-07 | FG9 Course resource repository: R2 uploads, tags, bookmarks, previews, and download counters | Working resource library |
| S5-08 | FG10 Admin verification and moderation: transcript queue, approve/reject, reports, and course catalogue | Working admin console |
| S5-09 | Supporting UC-09 analytics widgets for student and mentor dashboards | Study hours, topics, sessions, and rating trends |
| S5-10 | Cross-feature integration: role navigation, permissions, and discoverability of all 11 functional groups | Integrated product with complete navigation |

#### 1.9.3 Testing Backlog
*Author: Nguyen Minh Duc | Review: Hao Lam | Edit: Duc Van*

| ID | Planned task | Expected output |
|---|---|---|
| S5-11 | Re-baseline and finalize the test plan against the 11-group baseline (10 product + delivery) and implemented routes | Updated `test_plan.md` |
| S5-12 | Review and refine all Spec Kit tests; select at least 5 use cases and write at least 10 cases per use case (50+ total) | Updated `test_cases.md` with reviewed cases |
| S5-13 | Add AI correctness and guardrail cases for intake, synthesis, quizzes, and flashcards | AI test coverage |
| S5-14 | Execute all test cases and record build, date, tester, status, and actual result | Execution log with evidence |
| S5-15 | Create the bug report with ID, description, reproduction steps, expected versus actual result, severity, and status | `test_reports.md` bug section |
| S5-16 | Fix, retest, and run regression; update the test summary, metrics, and release recommendation | Final test report |

#### 1.9.4 Deployment Backlog
*Author: Nguyen Minh Duc | Review: Hao Lam | Edit: Duc Van*

| ID | Planned task | Expected output |
|---|---|---|
| S5-17 | Provision Cloudflare Pages/Workers, DigitalOcean, Supabase, R2, and Gemini services and secrets | Configured environments |
| S5-18 | Apply production RLS, TLS, CORS, rate limits, backups, and environment variables; deploy build B3 | Staging deployment |
| S5-19 | Seed demo data and run a deployment smoke test for all roles and key workflows | Smoke-test record |
| S5-20 | Deploy release candidate B4 and freeze the codebase for the demo | Live release URL and frozen commit |

#### 1.9.5 Demo, Reflective Report, and Final Submission
*Author: Nguyen Minh Duc | Review: Hao Lam | Edit: Duc Van*

| ID | Planned task | Expected output |
|---|---|---|
| S5-21 | Write the 15-minute demo script: 1-2 minute intro, 10-12 minute live demo, 2-3 minute technical overview | Demo script covering key workflows and architecture |
| S5-22 | Rehearse the demo twice and prepare fallbacks: local build, screenshots, and recorded clips | Rehearsal notes and fallback assets |
| S5-23 | Write the reflective report covering team experience, Spec Kit, AI tools, SDLC feedback, and individual 3-5 sentence reflections | `reflective_report.md` |
| S5-24 | Consolidate the full-project AI usage report and interaction log | Final AI usage report |
| S5-25 | Update PA1-PA5 documents to final versions and verify consistency across requirements, architecture, tests, and source code | Final document set |
| S5-26 | Package source code, Spec Kit artifacts, test documents, PDFs, and the Git log into `PA5-Group09.zip` and submit | Final submission package |
| S5-27 | Write the PA5 weekly reports covering planning, two Scrum meetings, review, and Jira screenshots | Weekly report with Jira evidence |

#### 1.9.6 Sprint 5 Risks and Exit Criteria
*Author: Nguyen Minh Duc | Review: Hao Lam | Edit: Duc Van*

**Risks**

- **Seven product FGs concentrated in Sprint 5:** Sprint 5 carries 1.5.4-1.5.10 plus the delivery group in 9 holiday-adjusted working days. Start the workspace, AI, storage, and admin enablers in Sprint 4; freeze features on 2026-12-25; run feature, testing, deployment, and demo workstreams in parallel; protect the release candidate with the 2026-12-26 to 2026-12-29 buffer.
- **Measured capacity below the backlog:** Sprint 2 velocity is 18 tasks per 15-day sprint. Sprint 5 has about 11 tasks of capacity against a 27-task list. Apply the preserve-the-group rule: keep all 11 groups, reduce the depth of the resource repository and analytics items, and parallelize documentation and QA with engineering.
- **Holiday availability:** Confirm ceremony dates early and use asynchronous check-ins between 2026-12-24 and 2026-12-27.
- **Live deployment or AI quota failure:** Deploy build B3 early, monitor quotas, and keep a local build plus recorded clips as the demo fallback.
- **Test scope drift:** Re-baseline `test_plan.md` and `test_cases.md` to the 11-group baseline and the implemented routes before execution.
- **Realtime workspace complexity:** Use the Sprint 4 spike results; if CRDT slips, fall back to autosave/polling for notes and static snapshots for the whiteboard.
- **Mermaid or PDF build failure:** Validate diagram syntax during authoring, keep the mermaid.ink to kroki.io fallback, and run the PDF build before the internal freeze rather than on the submission day.

**Exit criteria**

- All 11 functional groups (10 product + 1 delivery) are implemented and discoverable through role-based navigation.
- At least 50 test cases across at least 5 use cases are executed with evidence, failed cases are linked to bug reports, and no Critical or High defect remains open.
- The live deployment is smoke-tested for all roles and at least 2-3 key workflows.
- The 2026-12-26 to 2026-12-29 integration buffer is consumed or explicitly released in the Sprint Review, and no unplanned feature work enters after 2026-12-25.
- The demo is rehearsed, every member presents at least one feature or section, and the reflective report and AI usage report are complete.
- PA1-PA5 documents are updated to their final versions, and `PA5-Group09.zip` is submitted before the deadline.

---

### **1.10 Risk Management Matrix**
*Author: Duc Van | Review: Hao Lam | Edit: Dat Nguyen*

The project involves several risks related to scheduling, technical complexity, and team coordination. The following risk matrix identifies the main issues and the mitigation strategies planned to reduce their impact. Section 2.6 is the authoritative register with trigger, contingency, owner, and review cadence; this table is the sprint-level summary and carries the PA3 re-scored entries.

| Risk | Probability | Impact | Mitigation |
|---|---|---|---|
| Scope creep during feature development | Medium | High | Keep a clear requirement baseline and review changes in sprint planning |
| Incomplete knowledge of chosen technologies | Medium | High | Use short learning tasks, document frameworks, and share implementation guidance |
| Delay in design or architecture decisions | Medium | High | Finalize architecture early and align team on interfaces before coding |
| Team coordination problems | Low | Medium | Use Jira tasks, weekly stand-ups, and shared documentation |
| Technical bugs in booking, workspace, and AI workflows | Medium | High | Perform unit and functional testing before sprint completion |
| Seven functional groups concentrated in Sprint 5 | High | High | Start workspace, AI, storage, and admin readiness tasks in Sprint 4; freeze features on 2026-12-25; run parallel workstreams |
| Real-time workspace and whiteboard complexity | Medium | High | Run technical spikes in Sprint 4; fall back to autosave/polling for notes and static snapshots for the whiteboard if CRDT slips |
| AI gives direct answers or solves homework | Medium | High | Enforce guardrails in prompts, add adversarial test cases, review AI outputs before release |
| Test documents drift from the current feature baseline | High | High | Re-baseline `test_plan.md` and `test_cases.md` to the 11-group baseline and implemented routes before execution |
| Time constraints from academic workload | High | Medium | Break work into small tasks and prioritize must-have features |
| Live deployment or AI quota failure during the demo | Medium | High | Deploy build B3 early, monitor quotas, and keep a local build plus recorded clips as fallback |
| Holiday availability during Sprint 5 | Medium | Medium | Confirm ceremony dates early and use asynchronous check-ins between 2026-12-24 and 2026-12-27 |
| Cost or deployment issues | Low | Medium | Use low-cost architecture and keep deployment choices simple |
| Capacity shortfall after velocity measurement | High | High | Use the measured 18-task-per-sprint capacity, reduce depth instead of removing groups, freeze features on 2026-12-25, and protect 2026-12-26 to 2026-12-29 as a buffer (owner: Hao Lam; trigger: Sprint 3 closes below 16 of 20 tasks) |
| Mermaid or PDF build failure before submission | Medium | Medium | Validate diagram syntax during authoring, keep the mermaid.ink to kroki.io fallback, and build PDFs before the internal freeze rather than on the submission day (owner: Hao Lam; trigger: any Mermaid parse error) |
| Ambiguous or late TA feedback | Medium | Medium | Transcribe every note into the Changes.md Feedback Closure Matrix, confirm the interpretation with a reviewer, and record deferrals with a rationale (owner: Duc Van; trigger: a note stays unclear for more than one day) |

### **1.11 Summary**
*Author: Duc Van | Review: Hao Lam | Edit: Tri Le*

Mentora is designed as a practical, student-centered software project that balances usability, academic value, and manageable implementation complexity. The project plan organizes work through clear scope boundaries, team responsibilities, a work breakdown structure aligned with the 11 functional groups (10 product plus 1 delivery group), a five-sprint schedule with a build plan re-baselined from measured Sprint 2 velocity, detailed Sprint 3-5 backlogs, and a risk management strategy that names the Sprint 5 integration buffer. Sprint 3 focuses on use cases, prototypes, and authentication; Sprint 4 on architecture, discovery, and booking; Sprint 5 on completing the remaining product functional groups, the delivery group, testing, deployment, and the final demo. This structure supports the delivery of a functional early version of the platform while maintaining strong documentation and project discipline throughout the development cycle.
---

## **2. PA2 Plan Additions (PLAN-01, PLAN-02, PLAN-06)**
*Author: Duc Van | Review: Hao Lam | Edit: Minh Duc, Anh Tri, Tuan Dat*

This section adds the PA2-2026 requirements without modifying the baseline above. Sections 1.6-1.9 remain as the schedule and sprint-backlog planning records. For PA2 submission and later sprints, this section is authoritative where it adds or updates requirements.

### **2.1 Course Deliverables (PA1-PA5)**
*Author: Duc Van | Review: Hao Lam | Edit: Minh Duc, Anh Tri, Tuan Dat*

A deliverable is a verifiable output with an owner, a reviewer, a due date, a recipient, and an acceptance criterion. An increment is different: it is a deliverable that satisfies the sprint Definition of Done and can be used or demonstrated. A submitted document, a merged pull request, or a successful build is evidence of work, not automatically an increment.

| ID | Sprint | Deliverable | Owner | Reviewer | Due | Recipient | Acceptance criterion | Jira |
|---|---|---|---|---|---|---|---|---|
| D1.1 | PA1 | Project proposal and existing app survey | Tri Le, Dat Nguyen | Hao Lam | 2026-10-16 | TAs | Survey, positioning, and feature proposal reviewed | SCRUM-1, SCRUM-9 |
| D1.2 | PA1 | Vision Document draft | Tri Le | Hao Lam | 2026-10-16 | TAs | Problem statement, product position, features, and NFRs present | SCRUM-1 |
| D1.3 | PA1 | Use cases, architecture, and test documents | Duc Nguyen, Hao Lam, Duc Van | Hao Lam | 2026-10-16 | TAs | Documents reviewed and merged | SCRUM-6, SCRUM-8, SCRUM-10 |
| D1.4 | PA1 | Team contract, tool and Scrum setup, weekly reports, AI log | Duc Van, Dat Nguyen, Hao Lam | Hao Lam | 2026-10-16 | TAs | Team approval and review evidence recorded | SCRUM-3, SCRUM-7, SCRUM-8 |
| D2.1 | PA2 | Project Plan v1.2 | Duc Van, Dat Nguyen, Duc Nguyen, Hao Lam | Hao Lam | 2026-11-06 | TAs | All PA2 plan sections complete and consistent with Jira | SCRUM-17, SCRUM-18, SCRUM-19, SCRUM-20, SCRUM-21, SCRUM-22 |
| D2.2 | PA2 | Vision Document v1.2 | Tri Le, Duc Nguyen, Dat Nguyen, Hao Lam | Hao Lam | 2026-11-06 | TAs | Positioning, stakeholders, assumptions, features, NFRs, and Mermaid workflows complete | SCRUM-23, SCRUM-24, SCRUM-25, SCRUM-26, SCRUM-27, SCRUM-28 |
| D2.3 | PA2 | Spec Kit initialization and training evidence | Hao Lam, Tri Le, All members | Dat Nguyen | 2026-11-06 | TAs | Artifacts under `/src`; `constitution.md` present; training log complete | SCRUM-15, SCRUM-16 |
| D2.4 | PA2 | AI usage report and weekly reports | Duc Nguyen, Dat Nguyen, Hao Lam | Hao Lam | 2026-11-06 | TAs | AI log and Sprint Planning, Scrum, and Review records complete | SCRUM-29, SCRUM-30, SCRUM-31 |
| D2.5 | PA2 | PA2 submission package | Hao Lam | Team (All) | 2026-11-06 | Moodle / TAs | Markdown and PDF sources, Git log, and `PA2-Group09.zip` verified | SCRUM-32 |
| D3.1 | PA3 | Revised plan and vision after TA feedback | Duc Van, Tri Le | Hao Lam | 2026-11-27 | TAs | Every TA comment addressed or answered | TBD |
| D3.2 | PA3 | Core vertical slice | Duc Nguyen, Tri Le | Hao Lam | 2026-11-27 | Product Owner / team | Slice meets the sprint Definition of Done | TBD |
| D4.1 | PA4 | Feature-complete release candidate | Team (All) | Hao Lam | 2026-12-18 | Product Owner / team | Planned features implemented; tests pass | TBD |
| D5.1 | PA5 | Final demo and submission package | Team (All) | Hao Lam | 2026-12-31 | Instructors | Demo works end to end; final documents and package complete | TBD |

### **2.2 Project Assumptions**
*Author: Duc Van, Dat Nguyen | Review: Hao Lam | Edit: Tri Le*

Assumptions are conditions the plan treats as true without proof. They are not risks: a risk is a possible future event, while an assumption is a current belief. If an assumption becomes false, it is promoted to a risk and re-scored.

| ID | Assumption | Basis | Validation method and date | Owner | Impact if false | Linked risk |
|---|---|---|---|---|---|---|
| A1 | The technology stack remains Next.js 16, FastAPI 0.143, PostgreSQL 16, Tailwind CSS 4, and the Google Gemini API | Software Architecture Document and PA1 AI usage log | Confirm at Sprint 2 Planning and before the first build | Hao Lam | Architecture and task estimates must be revised | R2, R3 |
| A2 | Free and student tiers are sufficient: Cloudflare Pages/Workers, Supabase 500 MB, Cloudflare R2 10 GB, DigitalOcean student credit, and Gemini free quota (15 requests per minute) | Software Architecture Document, Section 2 | Check usage at every Sprint Review | Hao Lam | New hosting or API costs; possible feature limits | R9, R12, R15 |
| A3 | All five members remain available for the planned part-time workload across the semester | Team contract and sprint availability | Weekly check in Scrum; confirm at each Sprint Planning | Hao Lam | Tasks slip; scope must be reduced | R4, R8 |
| A4 | Five sprints of 2-3 weeks fit the semester calendar | PA2-2026, Section A, item 4 | Confirm against the Jira sprint dates before PA2 submission | Hao Lam | The final demo or submission date is at risk | R1, R8 |
| A5 | Jira, GitHub, and Spec Kit accounts and training are available to every member | Tool and Scrum setup document; PA2 Spec Kit requirement | Account and training check by 2026-11-03 | Dat Nguyen | PA2 evidence and task tracking are incomplete | R10 |
| A6 | LLM use is permitted when declared, and no confidential or personal data is sent to the provider | Course AI guidelines and team AI usage appendix | Review the AI log at every Sprint Review | Duc Van | AI features must be removed or reworked | R14, R16 |
| A7 | TA feedback on PA2 arrives in time to revise the plan and vision for PA3 | PA2-2026, Section A | Confirm the feedback date at the PA2 review | Hao Lam | PA3 revision is compressed | R1, R8 |
| A8 | Payment processing, full native mobile apps, and enterprise analytics remain out of scope | Project scope, Section 1.2 | Reconfirm at every Sprint Planning | Hao Lam | Scope creep and schedule pressure | R1 |

### **2.3 Five-Sprint Scrum Schedule**
*Author: Duc Van, Dat Nguyen | Review: Hao Lam | Edit: Tri Le*

The project follows the PA2-2026 Scrum structure: five sprints, each mapped to one project assignment (Sprint 1 = PA1 through Sprint 5 = PA5) and lasting 2-3 weeks. Sprint 3 is the active PA3 sprint; Sprints 1-2 are closed and their measured outcomes feed the capacity model in Section 1.6.1. Sprints 4-5 list the planned scope and are detailed at their own Sprint Planning. The Jira board is the source of truth for task status and dates.

| Sprint | PA | Duration | Sprint goal | Main outcomes | Detail level | Jira sprint |
|---|---|---|---|---|---|---|
| Sprint 1 | PA1 | 2026-10-01 to 2026-10-16 (2 weeks) | Establish the requirements and planning baseline | Project proposal, existing app survey, vision draft, use cases, architecture, test documents, team contract, Scrum setup | Completed | PA1 - Docs and Submission |
| Sprint 2 | PA2 | 2026-10-17 to 2026-11-06 (3 weeks) | Produce the reviewed plan, vision, and Spec Kit baseline | Project Plan v1.2, Vision Document v1.2, Spec Kit artifacts in `/src`, AI usage report, weekly reports, Jira evidence; 18/18 committed issues completed | Closed — measured velocity 18/18 | PA2 |
| Sprint 3 | PA3 | 2026-11-07 to 2026-11-27 (3 weeks) | Deliver the first core vertical slice | Revised plan and vision after TA feedback, full use-case model and specification with prototypes, authentication FG (1.5.1), updated tests, PA3 package | **Detailed backlog (Section 1.7)** | PA3 |
| Sprint 4 | PA4 | 2026-11-28 to 2026-12-18 (3 weeks) | Complete the planned feature set | C4 architecture and deployment documentation, discovery FG (1.5.2), booking FG (1.5.3), generated tests, release-candidate documentation | Task list (Section 1.8) | PA4 |
| Sprint 5 | PA5 | 2026-12-19 to 2026-12-31 (2 weeks) | Release and demonstrate the product | Remaining seven product FGs (1.5.4-1.5.10), delivery group (1.5.11), 50+ executed tests, defect fixes, final documentation, demo rehearsal, final submission | Task list (Section 1.9) | PA5 |

Sprint 3 is the active PA3 window. The Sprint 4-5 dates follow the team contract milestone windows and must be confirmed in Jira at each Sprint Planning. Sprint 2 closed at 18/18 committed issues on 2026-10-31, ahead of the 2026-11-06 window; that result is the measured velocity baseline used in Section 1.6.1. The PA3 Jira sprint starts on 2026-11-09.

**Five-sprint timeline**

```mermaid
flowchart LR
    S1[Sprint 1<br/>PA1 baseline] --> S2[Sprint 2<br/>PA2 plan and spec]
    S2 --> S3[Sprint 3<br/>PA3 core slice]
    S3 --> S4[Sprint 4<br/>PA4 feature complete]
    S4 --> S5[Sprint 5<br/>PA5 demo and final]
```

**Scrum workflow**

```mermaid
flowchart TD
    DOD{Increment meets<br/>Definition of Done?} -->|Yes| SR[Sprint Review]
    SR --> RET[Retrospective]
    RET --> UPB[Update Product Backlog]
    UPB --> SP[Sprint Planning]
    PB[(Product Backlog)] --> SP
    SP --> SB[Sprint Backlog]
    SB --> DEV[Development and Daily Scrum]
    DEV --> DOD
    DOD -->|No| DEV
```

### **2.4 Sprint 2 Detailed Backlog**
*Author: Duc Van | Review: Dat Nguyen | Edit: Hao Lam*

Each row is one Jira issue. The Plan task column links the issue to the original PA2 work package. Sprint 2 Planning was held on 2026-10-17; the weekly report records the Jira board creation on 2026-10-19 and the owner/date mapping finalized on 2026-10-21. Those dates are shown as the ticket creation and assignment baseline for this table. The acceptance criterion is the issue's verifiable completion condition.

| Jira key | Plan task | Task | Owner | Reviewer | Created | Assigned | Due date | Acceptance criteria |
|---|---|---|---|---|---|---|---|---|
| [SCRUM-15](https://clc-team-eg19w8mh.atlassian.net/browse/SCRUM-15) | PLAN-04 | PA2: Integrate Spec Kit and initialize `constitution.md` in `/src` | Hao Lam | Dat Nguyen | 2026-10-19 | 2026-10-21 | 2026-10-30 | `constitution.md` and Spec Kit artifacts present under `/src` |
| [SCRUM-16](https://clc-team-eg19w8mh.atlassian.net/browse/SCRUM-16) | PLAN-05 | PA2: Compile Spec Kit tutorial training logs and evidence | Tri Le | Hao Lam | 2026-10-19 | 2026-10-21 | 2026-11-03 | Training log or summary submitted for every member |
| [SCRUM-17](https://clc-team-eg19w8mh.atlassian.net/browse/SCRUM-17) | PLAN-01 | PA2: Define project deliverables and assumptions in plan | Duc Van | Hao Lam | 2026-10-19 | 2026-10-21 | 2026-10-24 | PA1-PA5 deliverables and 6-8 testable assumptions documented |
| [SCRUM-18](https://clc-team-eg19w8mh.atlassian.net/browse/SCRUM-18) | PLAN-02 | PA2: Restructure project schedule into 5-Sprint Scrum rhythm | Duc Van | Dat Nguyen | 2026-10-19 | 2026-10-21 | 2026-10-27 | Five sprints with 2-3 week durations and Jira-aligned dates |
| [SCRUM-19](https://clc-team-eg19w8mh.atlassian.net/browse/SCRUM-19) | PLAN-02 | PA2: Detail Sprint 2 task breakdown and assignments in plan | Dat Nguyen | Duc Van | 2026-10-19 | 2026-10-21 | 2026-10-27 | Sprint 2 tasks have owner, reviewer, due date, and Definition of Done |
| [SCRUM-20](https://clc-team-eg19w8mh.atlassian.net/browse/SCRUM-20) | PLAN-02 | PA2: Define planned roadmap tasks for Sprints 3, 4 and 5 | Duc Nguyen | Dat Nguyen | 2026-10-19 | 2026-10-21 | 2026-10-27 | Sprint 3-5 roadmap task lists present |
| [SCRUM-21](https://clc-team-eg19w8mh.atlassian.net/browse/SCRUM-21) | PLAN-02 | PA2: Establish multi-sprint software build plan (Build 1.0-5.0) | Hao Lam | Dat Nguyen | 2026-10-19 | 2026-10-21 | 2026-10-27 | Build plan B0-B4 defined with exit criteria |
| [SCRUM-22](https://clc-team-eg19w8mh.atlassian.net/browse/SCRUM-22) | PLAN-06 | PA2: Update risk management matrix with Spec Kit and LLM entries | Duc Van | Hao Lam | 2026-10-19 | 2026-10-21 | 2026-10-29 | Existing risks retained; Spec Kit and LLM risks added with owners |
| [SCRUM-23](https://clc-team-eg19w8mh.atlassian.net/browse/SCRUM-23) | PLAN-03 | PA2: Add formal IEEE and syllabus references in Vision Document | Tri Le | Hao Lam | 2026-10-19 | 2026-10-21 | 2026-11-03 | IEEE and syllabus references added |
| [SCRUM-24](https://clc-team-eg19w8mh.atlassian.net/browse/SCRUM-24) | PLAN-03 | PA2: Add Stakeholder and User Summary tables | Tri Le | Hao Lam | 2026-10-19 | 2026-10-21 | 2026-11-03 | Stakeholder and user summary tables complete |
| [SCRUM-25](https://clc-team-eg19w8mh.atlassian.net/browse/SCRUM-25) | PLAN-03 | PA2: Create key stakeholder and user needs matrix | Duc Nguyen | Hao Lam | 2026-10-19 | 2026-10-21 | 2026-11-03 | Stakeholder and user needs matrix complete |
| [SCRUM-26](https://clc-team-eg19w8mh.atlassian.net/browse/SCRUM-26) | PLAN-03 | PA2: Write alternatives and competition section referencing PA1 | Dat Nguyen | Hao Lam | 2026-10-19 | 2026-10-21 | 2026-11-03 | Alternatives and competition section references the PA1 survey |
| [SCRUM-27](https://clc-team-eg19w8mh.atlassian.net/browse/SCRUM-27) | PLAN-03 | PA2: Define Product Overview, perspective, and assumptions | Hao Lam | Tri Le | 2026-10-19 | 2026-10-21 | 2026-11-03 | Product overview, perspective, and assumptions complete |
| [SCRUM-28](https://clc-team-eg19w8mh.atlassian.net/browse/SCRUM-28) | PLAN-03 | PA2: Draw 2 end-to-end Mermaid user workflow diagrams | Tri Le | Hao Lam | 2026-10-19 | 2026-10-21 | 2026-11-03 | Two end-to-end Mermaid user workflows complete |
| [SCRUM-29](https://clc-team-eg19w8mh.atlassian.net/browse/SCRUM-29) | PLAN-08 | PA2: Document Sprint 2 Planning and Scrum meeting minutes | Duc Nguyen | Tri Le | 2026-10-19 | 2026-10-21 | 2026-11-05 | Sprint Planning and Scrum meeting minutes recorded |
| [SCRUM-30](https://clc-team-eg19w8mh.atlassian.net/browse/SCRUM-30) | PLAN-08 | PA2: Manage Jira Sprint 2 board and capture progress evidence | Dat Nguyen | Tri Le | 2026-10-19 | 2026-10-21 | 2026-11-05 | Jira board assigned and progress evidence captured |
| [SCRUM-31](https://clc-team-eg19w8mh.atlassian.net/browse/SCRUM-31) | PLAN-07 | PA2: Maintain Sprint 2 AI usage log and prompt history | Hao Lam | Dat Nguyen | 2026-10-19 | 2026-10-21 | 2026-11-05 | AI usage log and prompt history maintained |
| [SCRUM-32](https://clc-team-eg19w8mh.atlassian.net/browse/SCRUM-32) | PLAN-09 | PA2: Recompile deliverable PDFs and package PA2 | Hao Lam | Team (All) | 2026-10-19 | 2026-10-21 | 2026-11-06 | Deliverable PDFs rebuilt and PA2 package verified |

Jira board: [SCRUM board](https://clc-team-eg19w8mh.atlassian.net/jira/software/projects/SCRUM/boards/1). Board access requires a team account.

![Jira Sprint 2 Board](../assets/jira-sprint2.png)

Sprint 2 closed on 2026-10-31 with 18 of 18 committed Jira issues in DONE state, which is the measured velocity baseline cited in Sections 1.6.1 and 2.3. Sprint 3 is now fully detailed in Section 1.7; Sprints 4-5 remain task lists and will be detailed at their own Sprint Planning.

### **2.5 Multi-Sprint Software Build Plan**
*Author: Hao Lam | Review: Dat Nguyen | Edit: Duc Van, Tri Le*

In accordance with Scrum principles and the PA2-2026 syllabus, software builds represent testable, deployable integration checkpoints rather than speculative snapshots. An increment is formally accepted into the baseline only when it satisfies the Sprint Definition of Done (DoD) and passes all automated verification gates.

The Mentora software release cycle spans 5 progressive builds mapped directly across Sprints 1 through 5:

```mermaid
flowchart LR
    subgraph S1 ["Sprint 1 (PA1)"]
        B0["Build 0.1 Proto<br/>(UI Prototype & Architecture)"]
    end
    subgraph S2 ["Sprint 2 (PA2)"]
        B1["Build 0.2 Spec Baseline<br/>(Spec Kit & Scaffold Core)"]
    end
    subgraph S3 ["Sprint 3 (PA3)"]
        B2["Build 0.3 Alpha<br/>(Authentication Slice & Use Cases)"]
    end
    subgraph S4 ["Sprint 4 (PA4)"]
        B3["Build 0.4 Beta<br/>(Discovery, Booking & Architecture)"]
    end
    subgraph S5 ["Sprint 5 (PA5)"]
        B4["Build 1.0 Demo RC<br/>(Remaining FGs, QA & Release)"]
    end

    B0 -->|Spec Scaffolding| B1
    B1 -->|Vertical Slice Dev| B2
    B2 -->|Match & Book| B3
    B3 -->|Workspace, AI & QA| B4
```

#### **2.5.1 Multi-Sprint Build Schedule Overview**
*Author: Hao Lam | Review: Dat Nguyen | Edit: Duc Van, Tri Le*

| Build | Sprint / Phase | Target Date | Milestone Focus | Primary Artifact Bundle | Deployment Target | Exit Gate Criterion |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Build 0.1 Proto** | Sprint 1 (PA1) | 2026-10-16 | Requirements & UI Prototype Baseline | Interactive HTML/Tailwind Prototype (`ui-prototype/`), Architecture Baseline (`software_architecture_document.md`), Vision Document v1.2 | Local static preview, GitHub Pages | All PA1 documentation merged; interactive UI screens navigable; zero critical UX blockers |
| **Build 0.2 Spec Baseline** | Sprint 2 (PA2) | 2026-11-06 | Specification-Driven Dev & Scaffolding | GitHub Spec Kit integration under `/src`, `constitution.md`, Project Plan v1.2, Vision Document v1.2, CI lint & test harness | GitHub Actions CI, Local Node.js 20 environment | `specify-cli` validated; constitution ratified; clean build with 0 TypeScript/ESLint errors |
| **Build 0.3 Alpha** | Sprint 3 (PA3) | 2026-11-27 | Authentication Vertical Slice & Use-Case Baseline | Next.js 16 App Router, Google SSO gate, onboarding and RBAC, use-case model and specifications with prototype screenshots, PA3 package | Cloudflare Pages Preview + Supabase Staging | Mentee, mentor, and admin sign in; RBAC and suspended-account checks pass; UC-01 to UC-11 specified; PA3 package complete |
| **Build 0.4 Beta** | Sprint 4 (PA4) | 2026-12-18 | Discovery, Booking & Architecture Baseline | C4 Level 1-3 and deployment diagrams, Meowtor compatibility ribbon (% match), 10-minute pessimistic slot lock, cancel and reschedule, generated tests | Vercel / Cloudflare Staging + Supabase Production | Mentee finds a mentor by course code and books a conflict-free slot; concurrent booking test passes; C4 diagrams match the code |
| **Build 1.0 Final Demo RC** | Sprint 5 (PA5) | 2026-12-29 | Remaining Product FGs, Delivery Group & Release Candidate | Hardened production app, two-person workspace, Meowtor synthesis, ratings, resource repository, admin console, 50+ executed tests, demo package | Production Public Edge URL + Archived Demo Package | Zero P0/P1 defects; 50+ test cases executed; live deployment smoke-tested; rehearsal completed within the demo limit; archive < 20MB |

---

#### **2.5.2 Detailed Build Specifications & Exit Criteria**
*Author: Hao Lam | Review: Dat Nguyen | Edit: Duc Van, Tri Le*

##### **1. Build 0.1 Proto (Sprint 1 / PA1 — Baseline)**
- **Scope & Objectives:** Establish architectural viability and validate user experience patterns across secondary, high school, and university student cohorts.
- **Artifacts:**
  - Complete PA1 documentation suite (Vision, SAD, Project Plan, UI Design, Test Plan, Team Contract).
  - High-fidelity interactive prototype screens covering Course Search, Mentor Match Cards, Slot Booking, and Distraction-Free Workspace.
- **Verification & DoD Exit Criteria:**
  - Design review sign-off by all 5 team members.
  - Verification that the text-and-whiteboard paradigm successfully replaces high-bandwidth video conferencing.

##### **2. Build 0.2 Spec Baseline (Sprint 2 / PA2 — Closed Increment)**
- **Scope & Objectives:** Implement Specification-Driven Development (SDD) via official Spec Kit tooling under `/src`, ratify operational invariants, and formalize Scrum governance.
- **Artifacts:**
  - Ratified `src/constitution.md` defining the 5 foundational engineering principles (Vendor neutrality, Zero-cost edge, Student privacy, Human-led pedagogy, Sub-100ms real-time sync).
  - Official Spec Kit template registry (`src/.specify/templates/`) and workflow commands (`specify init`).
  - Sprint 2 Jira backlog synchronization and updated `project_plan.md` and `vision_document.md`.
- **Verification & DoD Exit Criteria:**
  - Spec Kit CLI runs cleanly without dependency warnings.
  - Automated PDF build pipeline (`scripts/md2pdf.py`) successfully builds all documentation without layout truncation.

##### **3. Build 0.3 Alpha (Sprint 3 / PA3 — Authentication Vertical Slice)**
- **Scope & Objectives:** Deliver the first end-to-end functional group and the complete use-case baseline required by PA3.
- **Artifacts:**
  - Google SSO authentication with institutional domain detection (`@clc.fitus.edu.vn`, `@hcmus.edu.vn`), onboarding, role provisioning, protected routes, and suspended-account handling.
  - Use-case model with actors and include/extend/generalization relationships covering all 11 functional groups.
  - Use-case specifications for UC-01 to UC-11 with main flow, alternative flows, preconditions, postconditions, and prototype screenshots.
  - `Changes.md` documenting the plan and vision revisions.
- **Verification & DoD Exit Criteria:**
  - First login, denied OAuth, suspended account, and RBAC checks pass end-to-end on a clean environment.
  - Every functional requirement maps to at least one use case and one prototype screen.
  - No open Critical or High defect remains in authentication by 2026-11-25.

##### **4. Build 0.4 Beta (Sprint 4 / PA4 — Discovery & Booking)**
- **Scope & Objectives:** Deliver the discovery and booking functional groups and a C4 architecture that matches the implemented code.
- **Artifacts:**
  - C4 Level 1 System Context, Level 2 Container, Level 3 frontend and backend components, and deployment diagram.
  - Course-grounded mentor discovery with multi-facet filtering (course codes, syllabus tags, availability).
  - Meowtor Semantic Matching Ribbon displaying contextual compatibility match percentage (`% match`).
  - Conflict-free booking with PostgreSQL pessimistic row locks (`FOR UPDATE SKIP LOCKED`), 10-minute holds, cancel, and reschedule.
  - Spec Kit artifacts and generated tests for FG2 and FG3.
- **Verification & DoD Exit Criteria:**
  - Multi-facet search latency < 300 ms across 1,000 synthetic tutor listings.
  - Double-booking prevention tested under concurrent booking requests.
  - C4 diagrams and deployment diagram match the actual repository and runtime configuration.
  - No open Critical or High defect remains in discovery or booking.

##### **5. Build 1.0 Final Demo RC (Sprint 5 / PA5 — Remaining FGs & Release)**
- **Scope & Objectives:** Complete the remaining seven product functional groups and the delivery group, execute the test plan, deploy, and package the final demo.
- **Artifacts:**
  - Two-person shared workspace with dual-cursor WYSIWYG notes, LaTeX, code blocks, and stylus whiteboard.
  - Meowtor diagnostic intake, post-session synthesis, and quiz/flashcard generation with guardrails.
  - Ratings, reputation badges, Koban rewards, course resource repository, and admin verification and moderation.
  - 50+ executed test cases, bug report, deployment evidence, reflective report, and `PA5-Group09.zip`.
- **Verification & DoD Exit Criteria:**
  - All 11 functional groups (10 product + 1 delivery) are implemented and discoverable through role-based navigation.
  - Zero unresolved Critical (P0) or High (P1) defects in Jira.
  - At least 50 test cases across at least 5 use cases are executed with evidence.
  - The 2026-12-26 to 2026-12-29 integration buffer is consumed or released, and the live deployment is smoke-tested for all roles.
  - The final submission archive respects the 20 MB size constraint.

### **2.6 Risk Management Matrix Update with Spec Kit & LLM entries**
*Author: Duc Van | Review: Hao Lam | Edit: Dat Nguyen*

This matrix retains all risks from Section 1.10 and adds the risks introduced by the PA2 tooling and AI stack, plus the PA3 re-plan entries. Probability and impact are qualitative team estimates; they are reviewed every sprint and revised when new evidence appears. The PA3 re-score uses the measured Sprint 2 result of 18 completed issues in 15 working days as the capacity baseline.

| ID | Risk | Category | Probability | Impact | Response | Mitigation | Trigger | Contingency | Owner | Review |
|---|---|---|---|---|---|---|---|---|---|---|
| R1 | Scope creep during feature development | Process | Medium | High | Reduce | Keep a clear requirement baseline and review changes in sprint planning | New feature requested after sprint start | Defer to product backlog; Product Owner decides | Hao Lam | Each Sprint Planning |
| R2 | Incomplete knowledge of chosen technologies | Technology | Medium | High | Reduce | Use short learning tasks, document frameworks, and share implementation guidance | A task is blocked for more than 2 days | Pair with another member and reduce the task scope | Hao Lam | Each Daily Scrum |
| R3 | Delay in design or architecture decisions | Process | Medium | High | Reduce | Finalize architecture early and align team on interfaces before coding | An interface remains unresolved for more than 2 days | Record an architecture decision and let the lead decide | Hao Lam | Sprint 2-3 |
| R4 | Team coordination problems | People | Low | Medium | Reduce | Use Jira tasks, weekly stand-ups, and shared documentation | Two missed daily updates in a row | Escalate in Scrum and rebalance tasks | Tri Le | Each week |
| R5 | Technical bugs in booking and AI workflows | Technology | Medium | High | Reduce | Perform unit and functional testing before sprint completion | Failing build or failed test case | Fix before merge; roll back the change if needed | Nguyen Minh Duc | Each build |
| R6 | Reminder and schedule logic errors (time zones, duplicates, stale reminders) | Technology | Medium | Medium | Reduce | Add dedicated test cases and a way to simulate time in the test environment | Timezone or duplicate-reminder defect found | Disable the feature flag and patch | Dat Nguyen | Sprint 4 |
| R7 | AI gives direct answers or solves homework | AI | Medium | High | Reduce | Enforce guardrails in prompts, add adversarial test cases, review AI outputs before release | An adversarial prompt bypasses the guardrail | Disable the endpoint until the guardrail is fixed | Tri Le | Each AI release |
| R8 | Time constraints from academic workload | People | High | Medium | Reduce | Break work into small tasks, prioritize must-have features, and de-scope depth instead of removing a functional group | Two missed due dates in one sprint | Descope nice-to-have depth and ask the team for help | Hao Lam | Each Sprint Planning |
| R9 | Cost or deployment issues | Technology | Low | Medium | Reduce | Use low-cost architecture and keep deployment choices simple | Usage reaches 80% of a free-tier quota | Switch to a fallback free provider or manual mode | Hao Lam | Each sprint |
| R10 | Spec Kit setup and workflow friction | Tooling | High | Medium | Reduce | Train every member, assign one setup owner, and verify artifacts under `/src` | Setup is blocked for more than 1 day | Pair session and manual spec fallback | Hao Lam | Sprint 2 |
| R11 | Spec Kit artifacts or constitution drift from the implementation | Tooling | Medium | High | Reduce | Treat `constitution.md` as a review checklist and re-sync the spec each sprint | A pull request changes behaviour without a spec update | Block the merge and add a spec-sync task | Dat Nguyen | Each Sprint Review |
| R12 | LLM API cost or free-quota overrun | AI | Medium | High | Reduce | Set a token budget, cache repeated prompts, rate-limit requests, and monitor usage | Usage reaches 80% of the quota or unexpected billing appears | Disable non-critical AI features and use mock responses | Hao Lam | Each sprint |
| R13 | LLM latency and timeouts | AI | Medium | Medium | Reduce | Stream responses, set timeout thresholds, use async calls, and show a fallback message | p95 latency exceeds 5 seconds or requests time out | Disable the AI feature temporarily and serve a static fallback | Nguyen Minh Duc | Each build |
| R14 | LLM hallucination in explanations, code, or documentation | AI | Medium | High | Reduce | Require human review, add tests, and keep prompt guardrails; never merge unreviewed AI output | An incorrect AI output is found in review | Block the release, correct the output, and retest | Tri Le | Each AI release |
| R15 | LLM provider outage, rate limiting, or model deprecation | AI | Low | High | Accept | Monitor provider status and keep prompts model-agnostic | Provider returns 5xx or rate-limit errors for more than 1 day | Switch to a fallback model or manual mode | Hao Lam | Each sprint |
| R16 | Prompt data privacy or AI-policy violation | AI | Low | High | Avoid | Do not send personal data or secrets in prompts; redact inputs and follow the AI declaration policy | PII or a secret is detected in a prompt or log | Stop the use case, purge the log, and review the policy | Duc Van | Each AI release |
| R17 | Capacity shortfall after the PA3 velocity measurement | Process | High | High | Reduce | Plan to the measured 18-task capacity per 15-day sprint, reduce depth rather than removing groups, freeze features on 2026-12-25, and protect the 2026-12-26 to 2026-12-29 buffer | Sprint 3 closes below 16 of 20 tasks, or a Sprint 5 task slips past 2026-12-25 | Reduce the depth of the resource repository and analytics items; move documentation and packaging into the buffer | Hao Lam | Each Sprint Review |
| R18 | Mermaid or PDF build failure before submission | Tooling | Medium | Medium | Reduce | Validate diagram syntax during authoring, keep the mermaid.ink to kroki.io fallback, and run the PDF build before the internal freeze | Any `Mermaid rendering failed` or `Markdown image not found` error | Fix the diagram source or use a local Mermaid CLI; never delete a required diagram | Hao Lam | Every build |
| R19 | Ambiguous or late PA2 TA feedback | Process | Medium | Medium | Reduce | Transcribe every TA note into the Changes.md Feedback Closure Matrix, confirm the interpretation with a reviewer, and record deferrals with a rationale | A TA note stays unclear for more than one working day | Ask the TA for clarification or record the chosen interpretation as an approved assumption | Duc Van | PA3 revision window |

**Response key**

- **Avoid:** change the plan or scope so the risk cannot occur.
- **Reduce (mitigate):** lower the probability, the impact, or both.
- **Transfer:** move the consequence to another party, such as a vendor or insurer.
- **Accept:** take no action now; monitor the risk and prepare a contingency.
- **Escalate:** the decision belongs outside the team.

Probability and impact are not measurements. If the team adopts numeric scores, it must first define a written 1-5 rubric, have two members score independently, discuss differences greater than one point, and record the evidence behind the consensus score. Re-score at every Sprint Planning and whenever a trigger fires. Each mitigation is tracked as a Jira task with an owner and reviewer.

```mermaid
flowchart LR
    A[Identify risk] --> B[Assess probability and impact]
    B --> C[Choose response]
    C --> D[Assign owner and Jira task]
    D --> E[Monitor trigger]
    E --> F{Sprint review}
    F -->|re-score| B
    F -->|contingency fired| G[Update plan]
    G --> B
```
