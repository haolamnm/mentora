# Software Development Plan (Project Plan)
## Mentora - Peer Tutoring & Collaborative Study Platform

**Course:** CSC13002 - Introduction to Software Engineering (24C04)  
**Author:** Duc Van, Dat Nguyen  
**Review:** Hao Lam  
**Edit:** Le Nguyen Anh Tri, Nguyen Minh Duc  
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
| Nguyen Minh Duc | Full Stack Engineer | Use case development, interface design support, feature implementation |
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
| Sprint 1: documentation | Week 1 - Week 2 | Vision, use cases, survey, project plan, architecture, Scrum setup |
| Sprint 2: core implementation and testing | Week 3 - Week 4 | Auth, tutor discovery, booking with slot locking, homework, reminders, schedule; test execution |
| Sprint 3: AI, polish, and demo | Week 5 | AI guardrails and features, defect fixes, final documentation, demo rehearsal |

The schedule is intentionally realistic for a five-person student team, balancing document delivery with technical implementation. Each milestone is reviewed in Scrum meetings to identify blockers early and adjust priorities where necessary.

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