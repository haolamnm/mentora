# Software Development Plan (Project Plan)
## Mentora - Peer Tutoring & Collaborative Study Platform

**Course:** CSC13002 - Introduction to Software Engineering (24C04)  
**Author:** Duc Van, Dat Nguyen  
**Review:** Hao Lam  
**Edit:** Tri Le, Duc Nguyen  
**Version:** 1.2  
**Date:** 2026-10-21

## **1. Scope and Project Planning**

### **1.1 Project Overview**
Mentora is a web-based peer tutoring and collaborative learning platform for secondary, high-school, and university students. The system connects learners with verified peer mentors through Meowtor's semantic compatibility matching, supports conflict-free session booking, and provides a two-person shared academic workspace with collaborative notes and an interactive whiteboard. Meowtor also generates pre-session diagnostic briefs, post-session concept summaries, quizzes, and flashcards, while remaining a learning booster that never teaches directly or solves homework and exams. Ratings, reputation badges, a course resource repository, and admin verification complete the trust and quality loop.

The project addresses a common challenge in school and university learning: students often need timely academic support, but access to affordable, curriculum-grounded tutors and structured learning guidance is limited. Mentora provides a practical solution by helping students discover compatible mentors, book sessions without scheduling friction, collaborate in a focused workspace, and retain concepts through active recall without relying on a complex enterprise architecture.

### **1.2 Scope of the Project**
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
The main objectives of Mentora are as follows:

1. Provide a simple and reliable way for students to find academic support in courses they are struggling with.
2. Improve tutoring accessibility by matching students to verified mentors based on subject expertise, availability, and learning goals.
3. Support collaborative learning through a two-person shared workspace, collaborative notes, a whiteboard, and curated study resources.
4. Integrate a Meowtor AI companion that encourages conceptual reasoning instead of directly giving answers, and never solves assignments or exams.
5. Help students retain knowledge through diagnostic study briefs, post-session summaries, adaptive study plans, quizzes, and flashcards.
6. Build the platform using affordable and student-friendly technology so it remains practical for classroom deployment.
7. Maintain a clear development process through Scrum planning, task tracking, and documentation.

### **1.4 Team Allocation and Responsibilities**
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
The project is decomposed into functional work packages that correspond to the main product capabilities and delivery phases. Each package is designed to produce a verifiable outcome and support the Scrum-based development workflow.

#### 1.5.1 Account Registration and Role Setup
- Register and authenticate users through Google SSO or academic credentials.
- Collect role (Student or Mentor) and academic level (Secondary, High School, University) during onboarding.
- Provision role-specific dashboards and navigation permissions.
- Enforce account status, suspended-account handling, and role-based access control.

#### 1.5.2 Meowtor-Powered Mentor Discovery and Semantic Matching
- Present goal-driven compatibility cards and comprehensive mentor profiles.
- Evaluate course syllabi, natural-language learning goals, and schedule overlap.
- Display a transparent compatibility percentage with contextual match rationale.
- Support course, subject, academic level, availability, rating, and fee filters.

#### 1.5.3 Session Booking and Smart Schedule Coordinator
- Allow mentors to publish availability and students to book 30- or 60-minute slots.
- Prevent double-booking with atomic database locks and 10-minute temporary holds.
- Support confirmation, cancellation, rescheduling, and calendar synchronization.
- Provision the shared workspace automatically when a booking is confirmed.

#### 1.5.4 Two-Person Shared Academic Workspace
- Provide real-time dual-cursor WYSIWYG note co-authoring with rich formatting, checklists, LaTeX, and code blocks.
- Provide an interactive infinite whiteboard supporting stylus, touch, and mouse input.
- Allow whiteboard snapshots and tagged notes to feed post-session AI processing.
- Enforce private access so only the two session participants can open the workspace.

#### 1.5.5 AI Diagnostic Intake
- Ask the mentee 2-3 targeted diagnostic questions during booking.
- Structure the answers into a concise pre-session Study Brief for the mentor.
- Keep the brief grounded in the selected course, topic, and learning goal.
- Provide a safe fallback when the AI service is unavailable.

#### 1.5.6 Post-Session Concept Synthesis
- Convert collaborative session notes into an executive concept summary.
- Highlight key formulas, definitions, and mentor recommendations.
- Generate a 3-day adaptive study plan for revision.
- Preserve raw notes if synthesis fails and offer regeneration.

#### 1.5.7 Practice Quiz and Flashcard Generator
- Generate 3-5 diagnostic self-assessment quiz questions from session content.
- Generate spaced-repetition flashcards with Hard, Good, and Easy ratings.
- Add generated items to the student's personal revision queue.
- Keep outputs grounded in mentor-approved notes and session content.

#### 1.5.8 Ratings, Reputation Badges, and Koban Rewards
- Collect multi-dimensional ratings for clarity, patience, and punctuality.
- Aggregate review data into mentor rating averages and public profiles.
- Award verified competence badges and Koban reputation points.
- Support admin review of suspicious or low-quality feedback.

#### 1.5.9 Course Resource Repository
- Allow mentors to upload course-grounded study sheets, cheat sheets, and past-exam walkthroughs.
- Tag resources by course code, week, and topic.
- Support bookmarking, preview, download, and download counters.
- Use direct-to-storage uploads and access control to keep storage costs and exposure low.

#### 1.5.10 Admin Verification and Content Moderation
- Verify mentor transcripts, certificates, and academic credentials.
- Manage the global course catalogue.
- Review reported content, profiles, and reviews.
- Enforce academic integrity and community standards within the 24-hour response target.

#### 1.5.11 Documentation, Quality Assurance, and Delivery
- Maintain project documentation for requirements, design, management, and testing.
- Define acceptance criteria for each sprint deliverable.
- Validate functionality through test cases, bug review, and user flow checks.
- Prepare final presentations, reports, deployment evidence, and versioned project artifacts.

This decomposition follows the 10 functional groups in the project proposal and keeps implementation aligned with user needs, product vision, and project milestones. The vision document's 9-group view is treated as a condensed representation and is mapped through the requirement traceability matrix.

### **1.6 Schedule and Build Plan**
The project follows five PA-aligned sprints. Dates below use the windows agreed in the team contract; exact submission times are confirmed at each Sprint Planning meeting.

```mermaid
gantt
    title Mentora PA Sprint Schedule
    dateFormat YYYY-MM-DD
    axisFormat %b %d
    section Sprint 1 PA1
    Proposal and survey :done, s1, 2026-10-01, 2026-10-16
    section Sprint 2 PA2
    Project plan and Spec Kit :active, s2, 2026-10-17, 2026-11-06
    section Sprint 3 PA3
    Use cases and Auth FG :s3, 2026-11-07, 2026-11-27
    section Sprint 4 PA4
    Architecture and core FGs :s4, 2026-11-28, 2026-12-18
    section Sprint 5 PA5
    Completion testing demo :s5, 2026-12-19, 2026-12-31
```

#### 1.6.1 Sprint Calendar

| Sprint | Assignment | Planned Window | Main Output |
|---|---|---|---|
| Sprint 1 | PA1 | 2026-10-01 to 2026-10-16 | Project proposal, existing-app survey, team contract, tool setup, initial architecture and vision |
| Sprint 2 | PA2 | 2026-10-17 to 2026-11-06 | Project plan v1.2, vision document v1.2, Spec Kit initialization, backlog baseline |
| Sprint 3 | PA3 | 2026-11-07 to 2026-11-27 | Revised plan and vision, full use-case model and specification with prototypes, Account Registration and Role Setup FG, PA3 package |
| Sprint 4 | PA4 | 2026-11-28 to 2026-12-18 | C4 architecture and deployment documentation, Discovery FG, Booking FG, generated tests, PA4 package |
| Sprint 5 | PA5 | 2026-12-19 to 2026-12-31 | Remaining seven FGs, at least 50 executed test cases, bug report, live deployment, final demo, reflective report, PA5 package |

Internal completion targets remain 24-48 hours before each course submission deadline, consistent with the team contract.

#### 1.6.2 Build Plan

| Build | Sprint | Target Date | Scope | Purpose |
|---|---|---|---|---|
| B0 | Sprint 2 | 2026-11-06 | Repository scaffold, Spec Kit initialization, database schema draft, UI prototype | Implementation baseline |
| B1 | Sprint 3 | 2026-11-22 | Authentication FG complete with seeded roles and onboarding | PA3 demo and internal verification |
| B2 | Sprint 4 | 2026-12-13 | Discovery and Booking FGs complete and integrated | PA4 demo and generated tests |
| B3 | Sprint 5 | 2026-12-25 | All 10 functional groups feature-complete | Test execution and defect fixing |
| B4 | Sprint 5 | 2026-12-29 | Release candidate deployed with demo data | Final demo and submission |

Each build must be reproducible from the `main` branch and pass the sprint's smoke test before it is used for a demo or test execution. The backlogs in Sections 1.7-1.9 are derived from `project_proposal.md`, `PAs/PA3-2026.md`, `PAs/PA4-2026.md`, `PAs/PA5-2026.md`, `use_cases.md`, `software_architecture_document.md`, and the test documents. The proposal's 10 functional groups are the product baseline.

The schedule is intentionally realistic for a five-person student team. Sprint 3 and Sprint 4 produce reviewable increments; Sprint 5 is protected by starting Sprint 5 enablers during Sprint 4 and freezing features on 2026-12-25. Each milestone is reviewed in Scrum meetings to identify blockers early and adjust priorities where necessary.

### **1.7 Sprint 3 Backlog — Use Cases, Specification, and Authentication (PA3)**
*Author: Nguyen Minh Duc | Review: Hao Lam | Edit: Duc Van*

Sprint 3 corresponds to PA3. The sprint completes the second submission of the project plan and vision document, produces the full use-case model and specification with prototype screenshots, and delivers the first functional group end-to-end: Account Registration and Role Setup. Tasks not tied to a PA3 section are included because they are required for the Sprint 3 demo, testing evidence, or Sprint 4 readiness.

#### 1.7.1 Sprint Goal and Dates

| Item | Detail |
|---|---|
| Sprint window | 2026-11-07 to 2026-11-27 |
| Sprint goal | Deliver a reviewed PA3 package and a working authentication FG with role onboarding, protected routes, and a narrated demo. |
| Internal freeze | 2026-11-25 |
| Submission target | 2026-11-27 |
| Definition of Done | Code implemented, tests pass, at least one peer approves the PR, and documentation plus Jira are updated (team contract Section 4). |

#### 1.7.2 Detailed Task Backlog

**Documents and specification**

| ID | Task | Owner | Reviewer | Target date | Deliverable / exit criterion |
|---|---|---|---|---|---|
| S3-01 | Create the PA3 Jira sprint, assign tasks, and record Sprint Planning minutes | Tri Le | Hao Lam | 2026-11-09 | Jira sprint with owners and planning minutes |
| S3-02 | Revise the project plan, WBS, schedule, risks, and Changes.md entry | Duc Van | Hao Lam | 2026-11-18 | `project_plan.md` v1.3 and Changes.md section |
| S3-03 | Revise the vision document against PA2 TA feedback and the proposal's 10 FGs | Tri Le | Hao Lam | 2026-11-18 | `vision_document.md` v1.3 and Changes.md section |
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

| Ceremony | Date | Facilitator | Purpose |
|---|---|---|---|
| Sprint Planning | 2026-11-09 | Tri Le | Confirm scope, Jira tasks, owners, and dependencies |
| Scrum 1 | 2026-11-16 | Tri Le | Review use-case and Auth progress; resolve blockers |
| Scrum 2 | 2026-11-23 | Tri Le | Verify integration, tests, demo video, and submission readiness |
| Sprint Review and Retrospective | 2026-11-25 | Hao Lam | Demo the Auth FG, review exit criteria, record improvements |

#### 1.7.4 Sprint 3 Exit Criteria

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

- The revised use-case specification and Changes.md are complete and internally reviewed.
- The tech-stack table, C4 Level 1-3 diagrams, and deployment diagram match the actual implementation.
- Discovery and Booking work end-to-end, including compatibility scoring, filters, slot locking, temporary holds, conflict handling, cancel, and reschedule.
- Spec Kit artifacts and generated tests are included, and the demo video is recorded.
- The Sprint 5 readiness tasks are merged or documented, and the Sprint 5 backlog is updated with actual progress.
- No open Critical or High defect remains in Discovery or Booking.

---

### **1.9 Sprint 5 Backlog — Completion, Testing, Deployment, and Demo (PA5)**
*Author: Nguyen Minh Duc | Review: Hao Lam | Edit: Duc Van*

Sprint 5 corresponds to PA5 and is the highest-risk sprint. It completes the remaining seven functional groups, executes at least 50 test cases across at least five use cases, fixes defects, deploys the product, and delivers the final demo and package. Owners and exact dates are assigned at Sprint 5 Planning; every task will have exactly one owner and one reviewer.

#### 1.9.1 Sprint Goal and Dates

| Item | Detail |
|---|---|
| Sprint window | 2026-12-19 to 2026-12-31 |
| Sprint goal | Complete all 10 functional groups, pass the test exit criteria, deploy a working release, and deliver the final demo and package. |
| Sprint Planning | 2026-12-21 |
| Scrum meetings | 2026-12-23 and 2026-12-28 |
| Feature-complete build B3 | 2026-12-25 |
| Sprint Review and release candidate B4 | 2026-12-29 |
| Submission target | 2026-12-31 |
| Definition of Done | Code implemented, tests pass, at least one peer approves the PR, and documentation plus Jira are updated (team contract Section 4). |

#### 1.9.2 Feature Completion Backlog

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
| S5-10 | Cross-feature integration: role navigation, permissions, and discoverability of all 10 FGs | Integrated product with complete navigation |

#### 1.9.3 Testing Backlog

| ID | Planned task | Expected output |
|---|---|---|
| S5-11 | Re-baseline and finalize the test plan against the 10-FG proposal and implemented routes | Updated `test_plan.md` |
| S5-12 | Review and refine all Spec Kit tests; select at least 5 use cases and write at least 10 cases per use case (50+ total) | Updated `test_cases.md` with reviewed cases |
| S5-13 | Add AI correctness and guardrail cases for intake, synthesis, quizzes, and flashcards | AI test coverage |
| S5-14 | Execute all test cases and record build, date, tester, status, and actual result | Execution log with evidence |
| S5-15 | Create the bug report with ID, description, reproduction steps, expected versus actual result, severity, and status | `test_reports.md` bug section |
| S5-16 | Fix, retest, and run regression; update the test summary, metrics, and release recommendation | Final test report |

#### 1.9.4 Deployment Backlog

| ID | Planned task | Expected output |
|---|---|---|
| S5-17 | Provision Cloudflare Pages/Workers, DigitalOcean, Supabase, R2, and Gemini services and secrets | Configured environments |
| S5-18 | Apply production RLS, TLS, CORS, rate limits, backups, and environment variables; deploy build B3 | Staging deployment |
| S5-19 | Seed demo data and run a deployment smoke test for all roles and key workflows | Smoke-test record |
| S5-20 | Deploy release candidate B4 and freeze the codebase for the demo | Live release URL and frozen commit |

#### 1.9.5 Demo, Reflective Report, and Final Submission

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

**Risks**

- **Seven FGs concentrated in Sprint 5:** Start the workspace, AI, storage, and admin enablers in Sprint 4; freeze features on 2026-12-25; run feature, testing, deployment, and demo workstreams in parallel.
- **Holiday availability:** Confirm ceremony dates early and use asynchronous check-ins between 2026-12-24 and 2026-12-27.
- **Live deployment or AI quota failure:** Deploy build B3 early, monitor quotas, and keep a local build plus recorded clips as the demo fallback.
- **Test scope drift:** Re-baseline `test_plan.md` and `test_cases.md` to the 10-FG proposal and the implemented routes before execution.
- **Realtime workspace complexity:** Use the Sprint 4 spike results; if CRDT slips, fall back to autosave/polling for notes and static snapshots for the whiteboard.

**Exit criteria**

- All 10 functional groups are implemented and discoverable through role-based navigation.
- At least 50 test cases across at least 5 use cases are executed with evidence, failed cases are linked to bug reports, and no Critical or High defect remains open.
- The live deployment is smoke-tested for all roles and at least 2-3 key workflows.
- The demo is rehearsed, every member presents at least one feature or section, and the reflective report and AI usage report are complete.
- PA1-PA5 documents are updated to their final versions, and `PA5-Group09.zip` is submitted before the deadline.

---

### **1.10 Risk Management Matrix**
The project involves several risks related to scheduling, technical complexity, and team coordination. The following risk matrix identifies the main issues and the mitigation strategies planned to reduce their impact.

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
| Test documents drift from the current feature baseline | High | High | Re-baseline `test_plan.md` and `test_cases.md` to the proposal's 10 FGs and implemented routes before execution |
| Time constraints from academic workload | High | Medium | Break work into small tasks and prioritize must-have features |
| Live deployment or AI quota failure during the demo | Medium | High | Deploy build B3 early, monitor quotas, and keep a local build plus recorded clips as fallback |
| Holiday availability during Sprint 5 | Medium | Medium | Confirm ceremony dates early and use asynchronous check-ins between 2026-12-24 and 2026-12-27 |
| Cost or deployment issues | Low | Medium | Use low-cost architecture and keep deployment choices simple |

### **1.11 Summary**
Mentora is designed as a practical, student-centered software project that balances usability, academic value, and manageable implementation complexity. The project plan organizes work through clear scope boundaries, team responsibilities, a work breakdown structure aligned with the proposal's 10 functional groups, a five-sprint schedule with a build plan, detailed Sprint 3-5 backlogs, and a risk management strategy. Sprint 3 focuses on use cases, prototypes, and authentication; Sprint 4 on architecture, discovery, and booking; Sprint 5 on completing the remaining functional groups, testing, deployment, and the final demo. This structure supports the delivery of a functional early version of the platform while maintaining strong documentation and project discipline throughout the development cycle.
