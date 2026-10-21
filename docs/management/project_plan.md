# Software Development Plan (Project Plan)
## Mentora - Peer Tutoring & Collaborative Study Platform

**Course:** CSC13002 - Introduction to Software Engineering (24C04)  
**Author:** Duc Van, Dat Nguyen  
**Review:** Hao Lam  
**Edit:** Tri Le, Duc Nguyen  
**Version:** 1.1  
**Date:** 2026-10-16

## **1. Scope and Project Planning**

### **1.1 Project Overview**
Mentora is a web-based peer tutoring and collaborative learning platform designed for university students. The system connects students with tutors based on course code, availability, and academic needs, while also supporting shared study materials, mentor-assigned homework with deadlines, reminders, schedule management, and AI-assisted learning guidance. The platform is designed to be lightweight, affordable, and easy to deploy using modern student-friendly technologies.

The project addresses a common challenge in university learning: students often need timely academic support, but access to reliable tutors and structured learning guidance is limited. Mentora provides a practical solution by allowing students to discover tutors, book sessions, receive and submit homework, get deadline reminders, share resources, and receive guided explanations without relying on a complex enterprise architecture.

### **1.2 Scope of the Project**
This project covers the design and implementation of the core features required to support a functioning tutoring ecosystem between students and tutors.

#### In Scope
- User authentication and role-based access for students, tutors, and administrators.
- Course-based tutor discovery with search and filter features.
- Tutor profile management and verification workflow.
- Session booking, scheduling, and rescheduling.
- Study material upload and sharing.
- Mentor-assigned homework with deadlines, student submission, and mentor feedback.
- Reminder notifications for sessions and deadlines.
- Schedule and time management for students and tutors, including weekly study planning.
- AI-powered study assistant that guides learning (Socratic hints, study briefs, session summaries, flashcards) and does not teach directly or solve homework and exams.
- Review and feedback management after sessions.
- Administrative features for platform monitoring and support.
- Documentation, testing, and Scrum-based project coordination.

#### Out of Scope
- Full mobile application development for iOS and Android in the initial phase.
- Real-time video conferencing infrastructure beyond lightweight integration support in the prototype.
- Payment processing or monetization systems for tutors.
- Large-scale enterprise analytics and advanced recommendation systems beyond basic matching logic.
- Highly complex AI model fine-tuning or large-scale generative features outside the academic scope of the project.

### **1.3 Project Objectives**
The main objectives of Mentora are as follows:

1. Provide a simple and reliable way for students to find academic support in courses they are struggling with.
2. Improve tutoring accessibility by matching students to verified tutors based on subject expertise and availability.
3. Support collaborative learning through shared notes, study resources, and structured support sessions.
4. Integrate an AI companion that encourages conceptual reasoning instead of directly giving answers, and never solves assignments or exams.
5. Help students stay on track through mentor-assigned homework, deadline reminders, and schedule management.
6. Build the platform using affordable and student-friendly technology so it remains practical for classroom deployment.
7. Maintain a clear development process through Scrum planning, task tracking, and documentation.

### **1.4 Team Allocation and Responsibilities**
The project is developed by a five-member team. Each member is assigned responsibilities based on technical strengths, delivery priorities, and project coordination needs.

| Member | Role | Main Responsibilities |
|---|---|---|
| Hao Lam | Team Lead / Architecture | Project direction, architecture design, Git workflow, documentation integration, system coordination |
| Dat Nguyen | Data Engineer & Tester | Requirement validation, survey analysis, Jira setup, testing, quality assurance |
| Duc Nguyen | Full Stack Engineer | Use case development, interface design support, feature implementation |
| Duc Van | Data Engineer & Tester | Risk management, governance, documentation quality, testing coordination |
| Tri Le | Full Stack Engineer | Frontend implementation, feature development, documentation review |

The team follows a cooperative workflow where design, implementation, testing, and documentation are developed in parallel to ensure each sprint produces a usable and reviewable product increment.

### **1.5 Functional Decomposition and Work Breakdown Structure (WBS)**
The project is decomposed into functional work packages that correspond to the main product capabilities and delivery phases. Each package is designed to produce a verifiable outcome and support the Scrum-based development workflow.

#### 1.5.1 Core User and Access Management
- Define user roles: Student, Tutor, Administrator.
- Implement authentication, account creation, and secure login flows.
- Enforce university domain validation and role-based access control.
- Manage profile data, account status, and basic user preferences.

#### 1.5.2 Tutor Discovery and Matching
- Support course-based tutor search by subject, course code, and availability.
- Display tutor profiles with expertise, rating, hourly rate, and review summary.
- Allow filtering based on time availability, reputation, and course compatibility.
- Support the matching process between student needs and tutor capability.

#### 1.5.3 Session Booking and Scheduling
- Allow students to view tutor availability and reserve session slots.
- Manage session duration, booking status, confirmation, and cancellation flows.
- Prevent duplicate or conflicting bookings for the same tutor.
- Send booking notifications and maintain session records for later review.

#### 1.5.3a Homework, Reminders, and Schedule Management
- Allow tutors to create, edit, and delete homework with a title, description, and deadline for their students.
- Allow students to view assigned tasks, submit work, and see status and mentor feedback.
- Send reminders before deadlines and upcoming sessions, and stop reminders for submitted or cancelled items.
- Provide a schedule view of sessions, deadlines, and personal study blocks for students and tutors.
- Restrict access so users only see their own assignments, reminders, and schedule.

#### 1.5.4 Study Materials and Shared Learning Resources
- Enable tutors and students to upload course-related documents and notes.
- Support storage, tagging, and preview of study materials.
- Organize resources by course and topic for easier retrieval.
- Provide access control to ensure materials are shared appropriately.

#### 1.5.5 AI Study Assistant and Guided Learning
- Create an AI study assistant that responds to conceptual questions using Socratic guidance.
- Prevent direct answer leakage and refuse to solve mentor-assigned homework or exam questions.
- Generate pre-session study briefs, post-session note summaries, and flashcards from session content.
- Treat user and profile text as data, protect private information, and fall back safely if the AI service fails.
- Keep the AI interaction aligned with learning goals and academic integrity.

#### 1.5.6 Review, Feedback, and Reputation Management
- Allow students to rate tutors after sessions.
- Capture feedback on clarity, punctuality, professionalism, and helpfulness.
- Aggregate review data to support reliability and trust in tutor profiles.
- Support admin review of suspicious or low-quality feedback.

#### 1.5.7 Administrative and Operational Management
- Provide admin features for verifying tutors and approving profiles.
- Manage course records, platform activity, and user queries.
- Monitor workload, bookings, and content quality.
- Support reporting and operational oversight for platform maintenance.

#### 1.5.8 Documentation, Quality Assurance, and Delivery
- Maintain project documentation for requirements, design, management, and testing.
- Define acceptance criteria for each sprint deliverable.
- Validate functionality through test cases, bug review, and user flow checks.
- Prepare final presentations, reports, and versioned project artifacts.

This decomposition allows the team to manage the project through smaller functional units while keeping implementation aligned with user needs, product vision, and project milestones.

### **1.6 Gantt Schedule Overview**
The project timeline is structured around weekly development cycles and milestone reviews. The plan ensures that critical activities such as requirements analysis, architecture design, implementation, and testing are completed in sequence while still allowing iterative improvement.

| Phase | Planned Time | Main Output |
|---|---|---|
| Project kickoff and setup | Week 1 | Team structure, repo, Jira board, project baseline |
| Requirement analysis and research | Week 1 - Week 2 | Vision, use cases, survey, project plan |
| Design and high-level architecture | Week 2 | Software architecture document and design rationale |
| Sprint 1 (PA1): proposal and baseline documents | 2026-10-01 - 2026-10-16 (reported) | Vision, use cases, survey, project plan, architecture, Scrum setup |
| Sprint 2 (PA2): plan, vision, and Spec Kit | 2026-10-20 - 2026-10-27 (Jira; UTC) | Project-plan updates, Vision Document updates, Spec Kit setup and training evidence, Scrum and submission records |
| Sprint 3 (PA3): use cases and architecture | Planned; dates TBD | Refined use cases and software architecture design |
| Sprint 4 (PA4): implementation and testing | Planned; dates TBD | Core implementation, integration, and test execution |
| Sprint 5 (PA5): demo and deployment | Planned; dates TBD | Final polish, deployment, documentation, and demo |

Sprint 1 dates are based on the team-reported PA1 schedule; Sprint 2 dates are the active Jira sprint dates. The Jira Sprint 2 window is one week, shorter than the course's approximate 2-3 week sprint cadence. Confirm the intended sprint duration with the team and update the Jira end date or plan before treating the remaining sprint dates as committed. Each sprint should be reviewed in Scrum meetings to identify blockers early and adjust priorities where necessary.

The detailed Sprint 2 issue-level backlog, including assignees, reviewers, dates, and completion criteria, is maintained in Section 2.4 to avoid duplicate schedules.

### **1.7 Risk Management Matrix**
The project involves several risks related to scheduling, technical complexity, and team coordination. The following risk matrix identifies the main issues and the mitigation strategies planned to reduce their impact.

| Risk | Probability | Impact | Mitigation |
|---|---|---|---|
| Scope creep during feature development | Medium | High | Keep a clear requirement baseline and review changes in sprint planning |
| Incomplete knowledge of chosen technologies | Medium | High | Use short learning tasks, document frameworks, and share implementation guidance |
| Delay in design or architecture decisions | Medium | High | Finalize architecture early and align team on interfaces before coding |
| Team coordination problems | Low | Medium | Use Jira tasks, weekly stand-ups, and shared documentation |
| Technical bugs in booking and AI workflows | Medium | High | Perform unit and functional testing before sprint completion |
| Reminder and schedule logic errors (time zones, duplicates, stale reminders) | Medium | Medium | Add dedicated test cases and a way to simulate time in the test environment |
| AI gives direct answers or solves homework | Medium | High | Enforce guardrails in prompts, add adversarial test cases, review AI outputs before release |
| Time constraints from academic workload | High | Medium | Break work into small tasks and prioritize must-have features |
| Cost or deployment issues | Low | Medium | Use low-cost architecture and keep deployment choices simple |

### **1.8 Summary**
Mentora is designed as a practical, student-centered software project that balances usability, academic value, and manageable implementation complexity. The project plan organizes work through clear scope boundaries, team responsibilities, a work breakdown structure, a milestone timeline, and a risk management strategy. This structure supports the delivery of a functional early version of the platform while maintaining strong documentation and project discipline throughout the development cycle.

---

## **2. PA2 Plan Additions (PLAN-01, PLAN-02, PLAN-06)**
*Author: Duc Van | Review: Hao Lam | Edit: Minh Duc, Anh Tri, Tuan Dat*

This section adds the PA2-2026 requirements without modifying the PA1 baseline above. Section 1.6 and Section 1.7 remain as historical PA1 records. For PA2 submission and later sprints, this section is authoritative.

### **2.1 Course Deliverables (PA1-PA5)**
*Author: Duc Van | Review: Hao Lam | Edit: Minh Duc, Anh Tri, Tuan Dat*

A deliverable is a verifiable output with an owner, a reviewer, a due date, a recipient, and an acceptance criterion. An increment is different: it is a deliverable that satisfies the sprint Definition of Done and can be used or demonstrated. A submitted document, a merged pull request, or a successful build is evidence of work, not automatically an increment.

| ID | Sprint | Deliverable | Owner | Reviewer | Due | Recipient | Acceptance criterion | Jira |
|---|---|---|---|---|---|---|---|---|
| D1.1 | PA1 | Project proposal and existing app survey | Tri Le, Dat Nguyen | Hao Lam | 2026-10-16 | TAs | Survey, positioning, and feature proposal reviewed | SCRUM-1, SCRUM-9 |
| D1.2 | PA1 | Vision Document draft | Tri Le | Hao Lam | 2026-10-16 | TAs | Problem statement, product position, features, and NFRs present | SCRUM-1 |
| D1.3 | PA1 | Use cases, architecture, and test documents | Duc Nguyen, Hao Lam, Duc Van | Hao Lam | 2026-10-16 | TAs | Documents reviewed and merged | SCRUM-6, SCRUM-8, SCRUM-10 |
| D1.4 | PA1 | Team contract, tool and Scrum setup, weekly reports, AI log | Duc Van, Dat Nguyen, Hao Lam | Hao Lam | 2026-10-16 | TAs | Team approval and review evidence recorded | SCRUM-3, SCRUM-7, SCRUM-8 |
| D2.1 | PA2 | Project Plan v2 | Duc Van, Dat Nguyen, Duc Nguyen, Hao Lam | Hao Lam | 2026-11-06 | TAs | All PA2 plan sections complete and consistent with Jira | SCRUM-17, SCRUM-18, SCRUM-19, SCRUM-20, SCRUM-21, SCRUM-22 |
| D2.2 | PA2 | Vision Document v2 | Tri Le, Duc Nguyen, Dat Nguyen, Hao Lam | Hao Lam | 2026-11-06 | TAs | Positioning, stakeholders, assumptions, features, NFRs, and Mermaid workflows complete | SCRUM-23, SCRUM-24, SCRUM-25, SCRUM-26, SCRUM-27, SCRUM-28 |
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

The project follows the PA2-2026 Scrum structure: five sprints, each mapped to one project assignment (Sprint 1 = PA1 through Sprint 5 = PA5) and lasting 2-3 weeks. Only the current sprint is fully detailed; later sprints list the planned scope and are detailed at their own Sprint Planning. The Jira board is the source of truth for task status and dates.

| Sprint | PA | Duration | Sprint goal | Main outcomes | Detail level | Jira sprint |
|---|---|---|---|---|---|---|
| Sprint 1 | PA1 | 2026-10-01 to 2026-10-16 (2 weeks) | Establish the requirements and planning baseline | Project proposal, existing app survey, vision draft, use cases, architecture, test documents, team contract, Scrum setup | Completed | PA1 - Docs and Submission |
| Sprint 2 | PA2 | 2026-10-17 to 2026-11-06 (3 weeks) | Produce the reviewed plan, vision, and Spec Kit baseline | Project Plan v2, Vision Document v2, Spec Kit artifacts in `/src`, AI usage report, weekly reports, Jira evidence | **Detailed backlog** | PA2 |
| Sprint 3 | PA3 | 2026-11-07 to 2026-11-27 (3 weeks) | Deliver the first core vertical slice | Revised plan and vision after TA feedback, authentication, tutor discovery, booking with slot locking, updated tests | Task list | PA3 |
| Sprint 4 | PA4 | 2026-11-28 to 2026-12-18 (3 weeks) | Complete the planned feature set | Homework, reminders, schedule management, AI guardrails, integration tests, release-candidate documentation | Task list | PA4 |
| Sprint 5 | PA5 | 2026-12-19 to 2026-12-31 (2 weeks) | Release and demonstrate the product | AI-assisted study features, defect fixes, final documentation, demo rehearsal, final submission | Task list | PA5 |

Sprint 2 is the active PA2 window. The Sprint 3-5 dates follow the team contract milestone windows and must be confirmed in Jira at each Sprint Planning. If the Jira board still shows the PA1 sprint ending on 2026-10-29, create the PA2 sprint before further work and align its dates with this table.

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

Each row is one Jira issue in the active **PA2 - Plan, Vision & SpecKit** sprint. Jira records all 18 issues as created on 2026-10-21 with their initial assignees. Owner names below use the team's agreed name mapping (Juanedas to Dat Nguyen; Van Phu Duc to Duc Van; Le Nguyen Anh Tri to Tri Le; Nguyen Minh Duc to Duc Nguyen). Reviewer, target due date, and Definition of Done are maintained here as the project plan; Jira does not currently record reviewer or due-date fields. Creation and assignment dates therefore reflect the Jira issue creation date. The sprint itself ends on 2026-10-27, so target dates after that day need explicit confirmation against the sprint boundary.

| Jira key | Plan task | Task | Owner | Reviewer | Created | Assigned | Target due date | Acceptance criteria / Definition of Done |
|---|---|---|---|---|---|---|---|---|
| SCRUM-15 | PLAN-04 | PA2: Integrate Spec Kit and initialize `constitution.md` in `/src` | Hao Lam | Dat Nguyen | 2026-10-21 | 2026-10-21 | 2026-10-30 | `constitution.md` and Spec Kit artifacts present under `/src` |
| SCRUM-16 | PLAN-05 | PA2: Compile Spec Kit tutorial training logs and evidence | Tri Le | Hao Lam | 2026-10-21 | 2026-10-21 | 2026-11-03 | Training log or summary submitted for every member |
| SCRUM-17 | PLAN-01 | PA2: Define project deliverables and assumptions in plan | Duc Van | Hao Lam | 2026-10-21 | 2026-10-21 | 2026-10-24 | PA1-PA5 deliverables and 6-8 testable assumptions documented |
| SCRUM-18 | PLAN-02 | PA2: Restructure project schedule into 5-Sprint Scrum rhythm | Duc Van | Dat Nguyen | 2026-10-21 | 2026-10-21 | 2026-10-27 | Five sprints with 2-3 week durations and Jira-aligned dates |
| SCRUM-19 | PLAN-02 | PA2: Detail Sprint 2 task breakdown and assignments in plan | Dat Nguyen | Duc Van | 2026-10-21 | 2026-10-21 | 2026-10-27 | Sprint 2 tasks have owner, reviewer, due date, and Definition of Done |
| SCRUM-20 | PLAN-02 | PA2: Define planned roadmap tasks for Sprints 3, 4 and 5 | Duc Nguyen | Dat Nguyen | 2026-10-21 | 2026-10-21 | 2026-10-27 | Sprint 3-5 roadmap task lists present |
| SCRUM-21 | PLAN-02 | PA2: Establish multi-sprint software build plan (Build 1.0-5.0) | Hao Lam | Dat Nguyen | 2026-10-21 | 2026-10-21 | 2026-10-27 | Build plan B0-B4 defined with exit criteria |
| SCRUM-22 | PLAN-06 | PA2: Update risk management matrix with Spec Kit and LLM entries | Duc Van | Hao Lam | 2026-10-21 | 2026-10-21 | 2026-10-29 | Existing risks retained; Spec Kit and LLM risks added with owners |
| SCRUM-23 | PLAN-03 | PA2: Add formal IEEE and syllabus references in Vision Document | Tri Le | Hao Lam | 2026-10-21 | 2026-10-21 | 2026-11-03 | IEEE and syllabus references added |
| SCRUM-24 | PLAN-03 | PA2: Add Stakeholder and User Summary tables | Tri Le | Hao Lam | 2026-10-21 | 2026-10-21 | 2026-11-03 | Stakeholder and user summary tables complete |
| SCRUM-25 | PLAN-03 | PA2: Create key stakeholder and user needs matrix | Duc Nguyen | Hao Lam | 2026-10-21 | 2026-10-21 | 2026-11-03 | Stakeholder and user needs matrix complete |
| SCRUM-26 | PLAN-03 | PA2: Write alternatives and competition section referencing PA1 | Dat Nguyen | Hao Lam | 2026-10-21 | 2026-10-21 | 2026-11-03 | Alternatives and competition section references the PA1 survey |
| SCRUM-27 | PLAN-03 | PA2: Define Product Overview, perspective, and assumptions | Hao Lam | Tri Le | 2026-10-21 | 2026-10-21 | 2026-11-03 | Product overview, perspective, and assumptions complete |
| SCRUM-28 | PLAN-03 | PA2: Draw 2 end-to-end Mermaid user workflow diagrams | Tri Le | Hao Lam | 2026-10-21 | 2026-10-21 | 2026-11-03 | Two end-to-end Mermaid user workflows complete |
| SCRUM-29 | PLAN-08 | PA2: Document Sprint 2 Planning and Scrum meeting minutes | Duc Nguyen | Tri Le | 2026-10-21 | 2026-10-21 | 2026-11-05 | Sprint Planning and Scrum meeting minutes recorded |
| SCRUM-30 | PLAN-08 | PA2: Manage Jira Sprint 2 board and capture progress evidence | Dat Nguyen | Tri Le | 2026-10-21 | 2026-10-21 | 2026-11-05 | Sprint 2 board status is visible and a dated progress screenshot is included below |
| SCRUM-31 | PLAN-07 | PA2: Maintain Sprint 2 AI usage log and prompt history | Hao Lam | Dat Nguyen | 2026-10-21 | 2026-10-21 | 2026-11-05 | AI usage log and prompt history maintained |
| SCRUM-32 | PLAN-09 | PA2: Recompile deliverable PDFs and package PA2 | Hao Lam | Team (All) | 2026-10-21 | 2026-10-21 | 2026-11-06 | Deliverable PDFs rebuilt and PA2 package verified |

Jira board: [SCRUM board](https://clc-team-eg19w8mh.atlassian.net/jira/software/projects/SCRUM/boards/1). Board access requires a team account.

**Sprint 2 Jira board evidence (captured 2026-10-21):**

![Jira Sprint 2 board showing issue status columns and assigned work](../assets/jira_sprint2.png)

Sprint 3-5 remain task lists only, as PA2-2026 permits. Their tasks will be detailed at each Sprint Planning.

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
        B2["Build 0.3 Alpha<br/>(Discovery, Match & Booking)"]
    end
    subgraph S4 ["Sprint 4 (PA4)"]
        B3["Build 0.4 Beta<br/>(Shared Workspace & AI Buffs)"]
    end
    subgraph S5 ["Sprint 5 (PA5)"]
        B4["Build 1.0 Demo RC<br/>(Hardened Release Candidate)"]
    end

    B0 -->|Spec Scaffolding| B1
    B1 -->|Vertical Slice Dev| B2
    B2 -->|Real-time Collab| B3
    B3 -->|QA & Hardening| B4
```

#### **2.5.1 Multi-Sprint Build Schedule Overview**

| Build | Sprint / Phase | Target Date | Milestone Focus | Primary Artifact Bundle | Deployment Target | Exit Gate Criterion |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Build 0.1 Proto** | Sprint 1 (PA1) | 2026-10-16 | Requirements & UI Prototype Baseline | Interactive HTML/Tailwind Prototype (`ui-prototype/`), Architecture Baseline (`software_architecture_document.md`), Vision Document v1.2 | Local static preview, GitHub Pages | All PA1 documentation merged; interactive UI screens navigable; zero critical UX blockers |
| **Build 0.2 Spec Baseline** | Sprint 2 (PA2) | 2026-11-06 | Specification-Driven Dev & Scaffolding | GitHub Spec Kit integration under `/src`, `constitution.md`, Project Plan v2, Vision Document v2, CI lint & test harness | GitHub Actions CI, Local Node.js 20 environment | `specify-cli` validated; constitution ratified; clean build with 0 TypeScript/ESLint errors |
| **Build 0.3 Alpha** | Sprint 3 (PA3) | 2026-11-27 | Core Vertical Slice (Discovery & Booking) | Next.js 16 App Router, Google SSO gate, Meowtor Compatibility ribbons (% match), 10-minute pessimistic calendar booking | Cloudflare Pages Preview + Supabase Staging | End-to-end user journey: Mentee logs in, finds mentor by course code, locks slot, invite generated |
| **Build 0.4 Beta** | Sprint 4 (PA4) | 2026-12-18 | Real-Time Collaboration & AI Study Buffs | Two-Person Shared Academic Workspace (WYSIWYG Markdown + Canvas Whiteboard), Gemini Flash Meowtor post-session summaries & quizzes | Vercel / Cloudflare Staging + Supabase Production | WebSocket note sync < 100ms; zero audio/video leaks; Meowtor generates valid JSON flashcard decks < 2.0s |
| **Build 1.0 Final Demo RC** | Sprint 5 (PA5) | 2026-12-31 | Feature-Complete Release Candidate | Hardened production app, complete reputation & review loops, resource repository, full test suite (>80% coverage) | Production Public Edge URL + Archived Demo Package | Zero P0/P1 defects; rehearsal walkthrough completed within 10 min demo limit; archive < 20MB |

---

#### **2.5.2 Detailed Build Specifications & Exit Criteria**

##### **1. Build 0.1 Proto (Sprint 1 / PA1 — Baseline)**
- **Scope & Objectives:** Establish architectural viability and validate user experience patterns across secondary, high school, and university student cohorts.
- **Artifacts:**
  - Complete PA1 documentation suite (Vision, SAD, Project Plan, UI Design, Test Plan, Team Contract).
  - High-fidelity interactive prototype screens covering Course Search, Mentor Match Cards, Slot Booking, and Distraction-Free Workspace.
- **Verification & DoD Exit Criteria:**
  - Design review sign-off by all 5 team members.
  - Verification that the text-and-whiteboard paradigm successfully replaces high-bandwidth video conferencing.

##### **2. Build 0.2 Spec Baseline (Sprint 2 / PA2 — Current Active Increment)**
- **Scope & Objectives:** Implement Specification-Driven Development (SDD) via official Spec Kit tooling under `/src`, ratify operational invariants, and formalize Scrum governance.
- **Artifacts:**
  - Ratified `src/constitution.md` defining the 5 foundational engineering principles (Vendor neutrality, Zero-cost edge, Student privacy, Human-led pedagogy, Sub-100ms real-time sync).
  - Official Spec Kit template registry (`src/.specify/templates/`) and workflow commands (`specify init`).
  - Sprint 2 Jira backlog synchronization and updated `project_plan.md` and `vision_document.md`.
- **Verification & DoD Exit Criteria:**
  - Spec Kit CLI runs cleanly without dependency warnings.
  - Automated PDF build pipeline (`scripts/md2pdf.py`) successfully builds all documentation without layout truncation.

##### **3. Build 0.3 Alpha (Sprint 3 / PA3 — Core Vertical Slice)**
- **Scope & Objectives:** Deliver the foundational user acquisition and matchmaking engine running live on cloud staging infrastructure.
- **Artifacts:**
  - Google SSO authentication with institutional domain detection (`@clc.fitus.edu.vn`, `@hcmus.edu.vn`).
  - Course-grounded mentor discovery engine supporting multi-facet filtering (course codes, syllabus tags, availability).
  - Meowtor Semantic Matching Ribbon displaying contextual compatibility match percentage (`% match`).
  - Conflict-free interactive calendar dispatcher utilizing PostgreSQL pessimistic row locks (`FOR UPDATE SKIP LOCKED`) with 10-minute auto-release holds.
- **Verification & DoD Exit Criteria:**
  - Multi-facet search latency $< 300\text{ ms}$ across 1,000 synthetic tutor listings.
  - Double-booking prevention tested under concurrent booking requests.
  - Automated unit test suite passing with $\ge 75\%$ code coverage on authentication and booking controllers.

##### **4. Build 0.4 Beta (Sprint 4 / PA4 — Collaboration & Retention Engine)**
- **Scope & Objectives:** Unify live mentoring collaboration with automated post-session retention reinforcement.
- **Artifacts:**
  - Real-time Two-Person Shared Academic Workspace with dual-cursor presence, LaTeX math formatting, and rich-text editing.
  - Integrated stylus-friendly Whiteboard canvas supporting freehand drawing, vector geometry, and formula sketching.
  - Meowtor AI copilot post-session active recall pipelines: Executive concept summaries, 3-day adaptive study plans, and diagnostic quizzes/flashcard generator.
  - Post-session review and Koban reputation coin allocation.
- **Verification & DoD Exit Criteria:**
  - Real-time character and stroke sync latency $< 100\text{ ms}$ over WebSocket connections.
  - Strict zero audio/video surveillance verification (no WebRTC media tracks opened).
  - AI prompt safety filters verified against prompt-injection and direct-answer leaks (OWASP LLM 2026).
  - Meowtor output conforms $100\%$ to structured Pydantic schemas.

##### **5. Build 1.0 Final Demo RC (Sprint 5 / PA5 — Final Release Candidate)**
- **Scope & Objectives:** Production hardening, final user acceptance testing (UAT), security compliance audit, and live demo packaging.
- **Artifacts:**
  - Feature-complete Mentora web application deployed on Cloudflare Pages and Supabase.
  - Curated course resource repository with Cloudflare R2 zero-egress PDF downloads.
  - Complete automated test suite covering unit, integration, and end-to-end Cypress/Playwright regression flows.
  - Rehearsed 10-minute presentation demo script and `PA5-Group09.zip` submission archive.
- **Verification & DoD Exit Criteria:**
  - $0$ unresolved Critical (P0) or High (P1) defects in Jira.
  - End-to-end automated regression suite achieves $100\%$ pass rate.
  - Lighthouse performance score $\ge 90$, Accessibility score $\ge 95$ (WCAG 2.2 AA compliant).
  - Final submission bundle strictly respects the 20 MB size constraint.

### **2.6 Risk Management Matrix Update with Spec Kit & LLM entries**
*Author: Duc Van | Review: Hao Lam | Edit: Dat Nguyen*

This matrix retains all PA1 risks from Section 1.7 and adds the risks introduced by the PA2 tooling and AI stack. Probability and impact are qualitative team estimates; they are reviewed every sprint and revised when new evidence appears.

| ID | Risk | Category | Probability | Impact | Response | Mitigation | Trigger | Contingency | Owner | Review |
|---|---|---|---|---|---|---|---|---|---|---|
| R1 | Scope creep during feature development | Process | Medium | High | Reduce | Keep a clear requirement baseline and review changes in sprint planning | New feature requested after sprint start | Defer to product backlog; Product Owner decides | Hao Lam | Each Sprint Planning |
| R2 | Incomplete knowledge of chosen technologies | Technology | Medium | High | Reduce | Use short learning tasks, document frameworks, and share implementation guidance | A task is blocked for more than 2 days | Pair with another member and reduce the task scope | Hao Lam | Each Daily Scrum |
| R3 | Delay in design or architecture decisions | Process | Medium | High | Reduce | Finalize architecture early and align team on interfaces before coding | An interface remains unresolved for more than 2 days | Record an architecture decision and let the lead decide | Hao Lam | Sprint 2-3 |
| R4 | Team coordination problems | People | Low | Medium | Reduce | Use Jira tasks, weekly stand-ups, and shared documentation | Two missed daily updates in a row | Escalate in Scrum and rebalance tasks | Tri Le | Each week |
| R5 | Technical bugs in booking and AI workflows | Technology | Medium | High | Reduce | Perform unit and functional testing before sprint completion | Failing build or failed test case | Fix before merge; roll back the change if needed | Nguyen Minh Duc | Each build |
| R6 | Reminder and schedule logic errors (time zones, duplicates, stale reminders) | Technology | Medium | Medium | Reduce | Add dedicated test cases and a way to simulate time in the test environment | Timezone or duplicate-reminder defect found | Disable the feature flag and patch | Dat Nguyen | Sprint 4 |
| R7 | AI gives direct answers or solves homework | AI | Medium | High | Reduce | Enforce guardrails in prompts, add adversarial test cases, review AI outputs before release | An adversarial prompt bypasses the guardrail | Disable the endpoint until the guardrail is fixed | Tri Le | Each AI release |
| R8 | Time constraints from academic workload | People | High | Medium | Reduce | Break work into small tasks and prioritize must-have features | Two missed due dates in one sprint | Descope nice-to-have work and ask the team for help | Hao Lam | Each Sprint Planning |
| R9 | Cost or deployment issues | Technology | Low | Medium | Reduce | Use low-cost architecture and keep deployment choices simple | Usage reaches 80% of a free-tier quota | Switch to a fallback free provider or manual mode | Hao Lam | Each sprint |
| R10 | Spec Kit setup and workflow friction | Tooling | High | Medium | Reduce | Train every member, assign one setup owner, and verify artifacts under `/src` | Setup is blocked for more than 1 day | Pair session and manual spec fallback | Hao Lam | Sprint 2 |
| R11 | Spec Kit artifacts or constitution drift from the implementation | Tooling | Medium | High | Reduce | Treat `constitution.md` as a review checklist and re-sync the spec each sprint | A pull request changes behaviour without a spec update | Block the merge and add a spec-sync task | Dat Nguyen | Each Sprint Review |
| R12 | LLM API cost or free-quota overrun | AI | Medium | High | Reduce | Set a token budget, cache repeated prompts, rate-limit requests, and monitor usage | Usage reaches 80% of the quota or unexpected billing appears | Disable non-critical AI features and use mock responses | Hao Lam | Each sprint |
| R13 | LLM latency and timeouts | AI | Medium | Medium | Reduce | Stream responses, set timeout thresholds, use async calls, and show a fallback message | p95 latency exceeds 5 seconds or requests time out | Disable the AI feature temporarily and serve a static fallback | Nguyen Minh Duc | Each build |
| R14 | LLM hallucination in explanations, code, or documentation | AI | Medium | High | Reduce | Require human review, add tests, and keep prompt guardrails; never merge unreviewed AI output | An incorrect AI output is found in review | Block the release, correct the output, and retest | Tri Le | Each AI release |
| R15 | LLM provider outage, rate limiting, or model deprecation | AI | Low | High | Accept | Monitor provider status and keep prompts model-agnostic | Provider returns 5xx or rate-limit errors for more than 1 day | Switch to a fallback model or manual mode | Hao Lam | Each sprint |
| R16 | Prompt data privacy or AI-policy violation | AI | Low | High | Avoid | Do not send personal data or secrets in prompts; redact inputs and follow the AI declaration policy | PII or a secret is detected in a prompt or log | Stop the use case, purge the log, and review the policy | Duc Van | Each AI release |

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
