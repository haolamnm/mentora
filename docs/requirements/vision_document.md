# Vision Document
## Mentora - Peer Tutoring & Collaborative Study Platform

**Course:** CSC13002 - Introduction to Software Engineering (24C04)  
**Author:** Tri Le, Hao Lam  
**Review:** Hao Lam, Dat Nguyen  
**Edit:** Duc Nguyen, Dat Nguyen, Duc Van  
**Version:** 1.3 (PA3 Revised Edition)  
**Date:** 2026-11-06  

---

## 1. Introduction
*Author: Tri Le | Review: Hao Lam | Edit: Duc Nguyen*

### 1.1 Purpose
*Author: Tri Le | Review: Hao Lam | Edit: Duc Nguyen*

The purpose of this Vision Document is to define the high-level capabilities, user personas, market positioning, architectural boundaries, and user workflows of **Mentora** — a next-generation academic mentorship and peer-learning social network. This document establishes a unified product vision for project stakeholders, the development team, and academic evaluators for Project Assignment 2 (PA2), and it is revised for Project Assignment 3 (PA3) so that the functional requirements, non-functional requirements, alternatives, and user environments are complete enough to drive the use-case model and the first implementation slice.

### 1.2 Project Scope & Vision
*Author: Tri Le | Review: Hao Lam | Edit: Duc Nguyen*

Mentora reconceptualizes academic tutoring by merging the professional credibility of a talent platform (like LinkedIn) with the intuitive, interest-aligned discovery of a modern matching network (like Tinder):
- **Academic Social Network:** Mentors showcase verified subject mastery, accredited certificates, academic portfolios, and explicit "Mentee Scopes" (e.g., target course levels, specific exam prep, or struggling freshman guidance). Mentees publish learning goals, syllabus pain points, and preferred study paces.
- **Meowtor-Powered Mutual Compatibility Matching:** Instead of navigating sterile, one-way tutor directories, learners and mentors discover each other through compatibility cards driven by Meowtor AI. Meowtor performs semantic matching across course syllabi, natural language learning goals, mutual schedule availability, and teaching styles to calculate an instant compatibility score (e.g., 94% Match), unlocking direct communication channels.
- **Clear Delineation of Roles (Peer Mentor vs. Meowtor AI Companion):**
  To maintain academic integrity and eliminate ambiguity regarding AI's role in the platform:
  - **Peer Mentor (Gia sư - Pedagogical Authority & Guide):** The human tutor is the sole instructor and educational authority. Mentors exclusively **manage their teaching schedules and availability**, **curate and supply course-grounded study materials** (past exam archives, curated cheat sheets, problem sets), and **architect personalized learning roadmaps** with tailored academic milestones.
  - **Meowtor AI Copilot (Matching Engine, Study Booster & Logistics Assistant):** Powered by Google Gemini Flash, Meowtor **strictly does not replace the human tutor or teach coursework**. It operates as an intelligent platform coordinator and academic "buffer" that supercharges productivity and retention across the entire session lifecycle: **evaluating semantic compatibility match scores (%)**, coordinating conflict-free calendar booking, assisting the student with pre-session Study Briefs, providing a passive in-session formatting dock, and synthesizing post-session notes into **executive summaries, 3-day adaptive study plans, active-recall flashcard decks, and diagnostic review quizzes**.

| Dimension / Responsibility | Peer Mentor (Gia sư - Human Lead) | Meowtor AI Copilot (Matching & Study Buffer) |
| :--- | :--- | :--- |
| **Core Identity** | Verified student tutor, empathetic instructor, and subject expert | Intelligent mascot copilot powered by Google Gemini Flash |
| **Teaching & Pedagogy** | **Directly teaches**, explains difficult concepts, guides problem-solving step-by-step | **Does NOT teach or lecture**; avoids generating direct homework solutions |
| **Discovery & Matching** | Defines explicit Mentee Scope (Can Support vs. Out of Scope) & subjects | **Powers Semantic Compatibility Engine**: Analyzes mentee goals, computes match % (e.g., 94%), highlights schedule/subject overlap on Match Cards |
| **Schedule & Time** | Manages personal availability, sets tutoring hours and limits | Automates conflict-free slot booking, calculates schedule overlap, sends reminders |
| **Curriculum & Materials** | Curates authoritative materials: past exam archives, curated cheat sheets, syllabi | Formats, organizes, and structures materials provided by users into clear notes |
| **Learning Roadmap** | Designs personalized semester roadmaps, identifies student knowledge gaps | Generates a 3-Day Adaptive Study Schedule based on co-authored session notes |
| **Session Workspace** | Co-authors notes, demonstrates proofs, reviews code on Shared Markdown | Operates passively at bottom dock; formats LaTeX/code and tracks milestone tags |
| **Retention & Review** | Evaluates student comprehension, gives qualitative academic feedback | Automatically synthesizes executive summaries, active-recall flashcards, and quizzes |

- **Real-Time Shared Academic Workspace (Collaborative Notes & Interactive Whiteboard):** In place of bandwidth-heavy, invasive video conferencing, Mentora delivers a distraction-free, two-person real-time collaborative workspace uniting intuitive rich-text notes (an academic "Google Docs for 2") with an **integrated collaborative Whiteboard canvas**. Engineered with zero technical barriers, it serves learners of all ages: from secondary and high school students hand-drawing geometric figures, chemistry molecules, and literature mind-maps via stylus/touch, to university mentors sketching architectural diagrams and solving calculus equations live. Both typed text and freehand pen strokes synchronize with sub-100ms latency.
- **Open Universal Learning Ecosystem:** Mentora is designed as an open, inclusive platform welcoming learners across all educational levels—including middle school (THCS), high school (THPT), and university students across all academic faculties (Economics, Humanities, Social Sciences, Law, Medicine, Foreign Languages, and STEM)—as well as independent certificate seekers (IELTS, SAT, national entrance exams).

Mentora is executed as a Minimum Viable Product (MVP) across five PA-aligned Scrum sprints from 2026-10-01 to 2026-12-31, with the release candidate scheduled for 2026-12-29 and final submission on 2026-12-31.

### 1.3 Target Users Overview
*Author: Tri Le | Review: Hao Lam | Edit: Duc Nguyen*

Mentora accommodates three primary user roles within its inclusive learning ecosystem:
1. **Learner / Mentee (Broad Multi-Level Spectrum):**
   - *Secondary & High School Students (Cấp 2 & Cấp 3):* Preparing for Grade 10 entrance exams, National High School Graduation (THPT Quốc Gia), university admissions, or standardized language tests (IELTS/TOEIC).
   - *University & College Students (Mọi khối ngành):* Navigating demanding foundational or specialized coursework across Economics, Social Sciences, Law, Medicine, Natural Sciences, and Engineering.
   - *Lifelong & Self-Paced Learners:* Seeking structured peer guidance for career transitions, certifications, or academic upskilling.
2. **Peer Mentor / Tutor (Senior Peers & Subject Achievers):**
   - High-achieving senior students, top-scoring exam alumni, certified language achievers, or passionate peer educators across any academic discipline who wish to build a verified mentorship portfolio, manage their teaching availability, guide mentees through structured roadmaps, and earn peer-tutoring rewards.
3. **Platform Administrator:** System managers responsible for verifying academic credentials, transcripts, and certificates, supervising community standards, managing universal subject and course catalogues, and reviewing platform metrics.

### 1.4 References & Standards Alignment
*Author: Tri Le | Review: Hao Lam | Edit: Duc Nguyen*

The development of Mentora conforms to recognized international software engineering standards and academic course specifications:
1. **IEEE Standard 830-1998 / ISO/IEC/IEEE 29148:2018:** Recommended Practice for Software Requirements Specifications and Systems and Software Engineering — Life cycle processes — Requirements engineering.
2. **ISO/IEC 25010:2023:** Systems and software engineering — Systems and software Quality Requirements and Evaluation (SQRE) — Product quality model (Safety, Security, Performance Efficiency, Usability).
3. **W3C Web Content Accessibility Guidelines (WCAG) 2.2:** Level AA accessibility standards, focusing on Success Criterion 2.5.8 (Target Size minimum 24x24 CSS px) and Criterion 3.3.8 (Accessible Authentication).
4. **Scrum Guide (2020 Edition):** Ken Schwaber and Jeff Sutherland, definition of empirical process control, sprint cycles, and Definition of Done.
5. **NIST AI Risk Management Framework (AI RMF 1.0 / NIST AI 600-1) & OWASP Top 10 for LLM Applications (2025/2026 Edition):** Standards governing prompt injection prevention, data privacy, and mitigation of excessive agency in generative AI agents.
6. **CSC13002 Course Specification:** Syllabus, project instructions (PA1-2026 through PA5-2026), and guidelines provided by the Department of Software Engineering, FIT-HCMUS.
7. **Mentora PA1 Deliverables Baseline (2026-10-16):** Project Proposal, Existing Application Survey, Software Architecture Document v1.0, UI Prototype, and Test Plan v1.0.
8. **Mentora PA2 Deliverables Baseline (2026-11-06):** Project Plan v1.2, Vision Document v1.2, Spec Kit artifacts, and PA2 package. PA3 revision evidence is recorded in `Changes.md` at the repository root.

### 1.5 Definitions, Acronyms, and Abbreviations
*Author: Tri Le | Review: Hao Lam | Edit: Duc Nguyen*

| Term / Acronym | Definition |
| :--- | :--- |
| **MVP** | Minimum Viable Product — initial functional release delivering core matching and session workflows. |
| **Academic Social Network** | A collaborative platform where users build scholarly profiles, showcase academic credentials, and form peer learning connections. |
| **Peer Mentor (Gia sư)** | A verified human student tutor responsible for managing scheduling, providing authoritative study materials, and guiding the mentee's personalized learning roadmap. |
| **Meowtor AI Companion** | An intelligent academic cat mascot copilot powered by the LLM model that does not teach, but manages semantic compatibility matching, automated scheduling, and post-session study buffs (diagnostic quizzes, flashcards, and study plans). |
| **Mutual Compatibility Matching** | Two-way discovery mechanism powered by Meowtor's semantic algorithm where direct communication is unlocked when learning goals align with mentor availability and scope. |
| **Shared Academic Workspace** | A real-time, two-person collaborative text and whiteboard environment (analogous to Google Docs + Whiteboard for 2) supporting live LaTeX math, code highlighting, and stylus handwriting without video distractions. |
| **10-Minute Slot Hold** | A pessimistic database reservation lock that temporarily holds an open calendar time slot for 10 minutes while a mentee completes the study brief, preventing double-booking race conditions. |
| **Functional Group (FG)** | One of the 11 planned capability areas used for planning, use-case coverage, and traceability: 10 product groups (FG1-FG10) plus 1 documentation, quality-assurance, and delivery group (FG11). |
| **FR / NFR** | Functional Requirement / Non-Functional Requirement. Every requirement carries a unique identifier so it can be traced to a use case, a prototype screen, and a test case. |
| **Active Recall / Flashcards** | Pedagogical method of strengthening memory retention through self-testing, automatically generated by Meowtor from session notes. |
| **RLS** | Row-Level Security — database policies enforcing privacy across user notes, booking records, and direct messages. |
| **WYSIWYG** | What You See Is What You Get — user interface editor allowing intuitive rich-text formatting without requiring manual markdown or LaTeX knowledge. |
| **SDD** | Spec-Driven Development — engineering methodology enforcing persistent specifications before code generation. |
| **AIMS** | Artificial Intelligence Management System — governance framework under ISO/IEC 42001:2023. |

---

## 2. Positioning & Problem Statement
*Author: Tri Le | Review: Hao Lam | Edit: Dat Nguyen*

### 2.1 Business Opportunity & Context
*Author: Tri Le | Review: Hao Lam | Edit: Dat Nguyen*

Learners at all academic stages—from secondary (cấp 2) and high-school (cấp 3) students preparing for pivotal entrance examinations, to university students navigating demanding departmental coursework across any discipline (Economics, Law, Humanities, Medicine, Social Sciences, Languages, and STEM)—routinely encounter steep learning curves and academic roadblocks. However, existing options leave learners with polarized choices: either paying exorbitant hourly rates for generic private tutors on commercial marketplaces, or relying passively on generative AI models that output full answers—short-circuiting critical thinking and leading to exam failure. Furthermore, high-achieving students who excel in subjects lack a modern, social medium to showcase their academic credentials, build mentorship portfolios, and connect with learners who match their exact teaching styles across any field of study.

Crucially, existing platforms blur the boundary between human pedagogy and artificial intelligence. Mentora firmly establishes that **human peer mentors own the educational relationship**—guiding roadmaps, managing session schedules, and curating course-specific materials—while **AI functions strictly as an active-learning booster**, generating quizzes and flashcards from co-authored notes to reinforce memory retention without supplanting human instruction. Mentora bridges this divide through an accessible, peer-driven social matching network centered around a focused, real-time shared workspace accessible to learners of any age or background.

### 2.2 Problem Statement
*Author: Tri Le | Review: Hao Lam | Edit: Dat Nguyen*

The core challenges addressed by Mentora are synthesized in the formal problem statement below:

| Element | Description |
| :--- | :--- |
| **The problem of** | Learners across diverse academic stages (secondary school, high school, and university across any field of study) struggling with coursework or exam preparation lack an accessible, relatable network to find verified peer mentors who understand their exact curriculum, while existing tools isolate students, enforce bloated video calls, or foster passive reliance on raw AI-generated answers. |
| **Affects** | Secondary, high school, and undergraduate students across all academic disciplines needing empathetic guidance; talented peer mentors seeking to showcase credentials and structure their tutoring; and educators observing high student anxiety and course failure. |
| **The impact of which is** | Heightened academic stress, increased drop and failure rates, superficial "copy-paste" study habits, and missed opportunities for peer-to-peer scholarly collaboration. |
| **A successful solution would be** | Mentora — an open peer-mentorship social network for all educational levels pairing mentors and mentees through mutual compatibility matching, featuring credential portfolios, an intuitive two-person real-time shared Markdown workspace (Google Docs style for any subject), and Meowtor — an AI companion that does not replace teaching but buffs learner retention through automated quizzes and active-recall flashcards. |

### 2.3 Product Position Statement
*Author: Tri Le | Review: Hao Lam | Edit: Dat Nguyen*

Mentora differentiates itself by blending peer social networking, intelligent compatibility matching, and active Socratic pedagogy:

| Element | Statement |
| :--- | :--- |
| **For** | Learners of all educational stages (secondary school, high school, and university students across all academic disciplines) |
| **Who** | Need relatable peer mentorship, curriculum guidance, or exam preparation across any subject without expensive commercial fees |
| **The Mentora** | Is an academic mentorship social network and collaborative study platform |
| **That** | Enables mentors to manage availability, curate materials, and direct learning roadmaps; pairs learners via mutual compatibility matching; provides an intuitive two-person real-time Shared Markdown Workspace; and embeds Meowtor AI as a study booster for pre-session briefs and post-session quizzes/flashcards |
| **Unlike** | **Knack Tutoring** (institution-locked B2B contracts restricted to partnered US campuses with no open social networking or integrated AI),<br>**Wyzant** (expensive commercial freelance marketplace disconnected from school curricula and peer culture), and<br>**Quizlet** (unidirectional flashcard repository focused on static rote memorization without live peer mentorship or collaborative workspaces) |
| **Our product** | Combines the professional credibility of an academic portfolio with the intuitive discovery of mutual peer matching, an easy-to-use two-person collaborative Markdown workspace (Google Docs style), and the Meowtor AI companion for automated quiz/flashcard synthesis, accessible at student-friendly or zero-cost tiers. |

---

## 3. Stakeholder and User Descriptions
*Author: Tri Le, Duc Nguyen | Review: Hao Lam | Edit: Dat Nguyen, Duc Van*

To ensure Mentora addresses the genuine needs of its diverse academic community, user descriptions and stakeholder roles are structured into standardized reference tables, operating narratives, and a synthesis of market alternatives below.

### 3.1 Stakeholder Summary
*Author: Tri Le, Duc Nguyen | Review: Hao Lam | Edit: Dat Nguyen*

The primary stakeholders who influence or are affected by the design, delivery, and governance of Mentora are summarized in the table below:

| Stakeholder Name | Represents | Role / Primary Responsibility |
| :--- | :--- | :--- |
| **Academic Faculty & Teaching Assistants (CSC13002 Course Staff)** | University Academic Evaluators | Establish academic rubrics, oversee sprint milestones, verify compliance with IEEE 830 / ISO 29148 / Scrum standards, and evaluate overall software engineering rigor. |
| **Peer Mentors (Gia sư / Senior Students)** | High-Achieving Student Mentors | Exercise direct instructional authority; curate course materials; define availability; architect personalized study roadmaps; lead real-time co-authoring sessions. |
| **Learners / Mentees** | Multi-Tier Student Learners (Cấp 2, Cấp 3, University) | Articulate learning goals and pain points; discover compatible tutors via Meowtor Match Cards; engage in collaborative note-taking and whiteboard exercises; test retention via quizzes. |
| **Platform Administrators & Community Officers** | Mentora Operations & Safety Team | Verify tutor identity, transcripts, and credentials; supervise community standards; manage universal course taxonomies; review dispute logs and platform metrics under ISO 42001. |
| **Software Engineering Team (Group 09 Developers)** | Development, QA & Architecture Staff | Design architecture, implement frontend and backend services, integrate LLM model prompts, manage database migrations, and maintain $0 operational infrastructure under Spec Kit. |

### 3.2 User Summary
*Author: Tri Le, Duc Nguyen | Review: Hao Lam | Edit: Dat Nguyen*

Mentora supports diverse user personas characterized by differing levels of technical fluency, pedagogical expectations, and device platforms:

| User Persona | Technical Literacy | Primary Platform & Device Environment |
| :--- | :--- | :--- |
| **Secondary & High-School Mentee**<br>*(e.g., Le Bao Linh - 11th Grader preparing for National High School Exams & IELTS)* | **Moderate Literacy:** Digital native comfortable with mobile chat and video streaming apps, but zero knowledge of Markdown, LaTeX, or developer tooling. | **Mobile & Tablet-First:** Apple iPad / Android Tablet with active stylus, mid-range laptop, or smartphone via mobile Safari / Chrome. Relies on visual drawing and handwriting. Compliant with WCAG 2.2 touch targets. |
| **University Undergraduate Mentee**<br>*(e.g., Tran Minh Duc - 2nd Year Computer Science / Economics Student)* | **High Literacy:** Proficient with web applications, cloud file drives, collaborative documents, and basic syntax highlighting; values speed and keyboard shortcuts. | **Laptop / Desktop:** Windows 11 / macOS running Google Chrome or Mozilla Firefox; frequently operates on university Wi-Fi or student dorm connections. |
| **High-Achieving Peer Mentor**<br>*(e.g., Nguyen Chi Huy - 4th Year Honor Student & Course Teaching Assistant)* | **High to Advanced Literacy:** Highly adept with academic notation, Markdown, LaTeX equations, C++/Python snippets, and digital whiteboard tooling. | **Dual-Monitor Desktop / Workstation or Laptop with Stylus Tablet:** Google Chrome / Edge on desktop for typing notes while using an external stylus tablet for live proofs. |
| **Platform System Administrator**<br>*(e.g., Mentora Operations Lead & Verifier)* | **Expert Literacy:** Software engineering level; proficient with relational databases, administrative web portals, API monitoring, and dispute resolution dashboards. | **Desktop Web Workstation:** Modern evergreen desktop browser (Chrome, Safari, Firefox) with administrative access controls and role-based permissions. |

### 3.3 User Environment Narrative
*Author: Tri Le, Duc Nguyen | Review: Hao Lam | Edit: Dat Nguyen*

Mentora operates across a broad spectrum of real-world physical and digital environments, each presenting unique usability and technological constraints:

- **Hardware & Device Spectrum:** Users interact with Mentora across laptops, desktop workstations, tablets, and mobile smartphones. Because academic disciplines vary widely—from humanities essays to organic chemistry formulas and calculus proofs—Mentora avoids forcing typed text for all interactions. The Two-Person Shared Academic Workspace provides an integrated stylus-friendly whiteboard canvas, enabling secondary and university students to draw freehand diagrams, sketch circuits, or plot geometric proofs using Apple Pencils or Android styluses alongside typed notes.
- **Mobile Touch Usability (WCAG 2.2 Alignment):** In strict adherence to **WCAG 2.2 Success Criterion 2.5.8 (Target Size)**, all interactive touch elements, swipe gestures on Tinder-style Match Cards, and calendar slot selectors enforce a minimum target size of 24x24 CSS pixels, ensuring effortless one-hand thumb or stylus interaction without misclicks. Furthermore, under Criterion 3.3.8 (Accessible Authentication), users authenticate via frictionless Google SSO without facing cognitive puzzle tests.
- **Network Constraints & Low-Bandwidth Resilience:** Academic users frequently connect from congested university campus Wi-Fi networks, noisy coffee shops, or mobile 4G/5G connections with fluctuating latency and packet loss. Traditional tutoring platforms fail in these environments due to heavy, high-bandwidth video streams. Mentora intentionally eliminates video conferencing overhead by focusing on a lightweight, text-and-vector workspace. WebSocket and CRDT synchronization consumes less than 15 KB/s, guaranteeing responsive sub-100ms real-time co-authoring even under constrained 1 Mbps mobile hotspots.
- **Operating System & Browser Ecosystem:** Mentora is delivered as a universal, zero-install Progressive Web Application (PWA) compatible with all modern evergreen web browsers (Google Chrome 120+, Apple Safari 17+, Mozilla Firefox 120+, and Microsoft Edge 120+). No local software installation, browser plugins, or elevated administrator rights are required, allowing students to access the platform seamlessly from shared library computers or personal devices.
- **Physical & Social Study Contexts:** Tutoring sessions commonly occur during late-night exam prep hours, inside quiet university libraries where speaking aloud is strictly prohibited, or within shared student dorms. The text-driven collaborative workspace and unobtrusive Meowtor AI dock allow students to conduct highly productive mentoring sessions in complete silence without disturbing roommates or library peers.
- **Interoperability & Cloud Services:** Mentora seamlessly interfaces with Google OAuth for single-click domain-gated authentication, Google Calendar / iCal for automated session scheduling and reminders, and Cloudflare R2 for zero-egress PDF cheat sheet downloads.

### 3.4 Summary of Key Stakeholder and User Needs
*Author: Duc Nguyen | Review: Hao Lam | Edit: Tri Le*

The matrix below consolidates the recurring needs across learners, peer mentors, and platform administrators. Priority reflects MVP delivery scope: **High** means the need must be demonstrable in the five-sprint MVP release; **Med** means it is important but may be narrowed or partially deferred; **Low** means it is a post-MVP enhancement.

| Need | Priority | Concerns | Current Workarounds | Mentora Solution |
| :--- | :--- | :--- | :--- | :--- |
| **Find a trustworthy peer mentor for a specific course, level, or exam** | High | Discovery is fragmented across social posts and commercial directories; credentials, teaching scope, and local curriculum fit are hard to verify. | Facebook and Zalo study groups, friend referrals, university forums, and paid marketplaces such as Wyzant or Preply. | Verified academic profiles with course and level tags, explicit mentor scopes, peer reviews, and Meowtor compatibility cards. |
| **Judge mutual fit before committing to a session** | High | Keyword bios and generic filters miss learning goals, teaching style, and schedule overlap, leading to mismatched or wasted sessions. | Manual profile reading, direct messages, trial sessions, and personal recommendations. | Semantic compatibility score with transparent rationale across goals, syllabus, teaching style, and availability. |
| **Find a mentor who understands the local curriculum and exam format** | High | Global marketplaces and generic AI tools lack Vietnamese K-12 and university course context, exam structures, and grading expectations. | School referrals, local tutoring centers, subject-specific Facebook groups, and self-directed search. | Course-grounded mentor scopes, syllabus and exam tags, and local academic profiles. |
| **Book a session without lengthy back-and-forth** | High | Scheduling happens across chat threads; timezone, availability, and double-booking conflicts cause friction and no-shows. | Messenger or Zalo threads, Google Calendar, spreadsheets, and manual reminders. | Mentor availability windows, one-click conflict-free booking, short pessimistic holds, automated room provisioning, and calendar sync. |
| **Collaborate in a focused academic space without heavy video calls** | High | Video calls create fatigue, demand stable bandwidth, and raise privacy and recording concerns; notes often live in a separate app. | Zoom or Google Meet with screen sharing, Google Docs, chat, and whiteboard photos. | Two-person real-time Markdown workspace with an integrated whiteboard, no audio or video capture, and sub-100ms sync. |
| **Keep notes, formulas, and diagrams organized in one place** | High | Notes are scattered across paper, documents, screenshots, and chat; math and code formatting is inconsistent. | Google Docs, Notion, paper notebooks, and photographed whiteboards. | Shared workspace with LaTeX and code formatting, checklists, topic tags, and pinned whiteboard snapshots. |
| **Turn session notes into effective revision materials** | High | Rereading is passive; manually writing summaries, flashcards, and practice questions is time-consuming and often skipped. | ChatGPT summaries, manually built Quizlet decks, and handwritten review notes. | Executive summary, three-day adaptive study plan, active-recall flashcards, and diagnostic quiz generated from co-authored notes. |
| **Ensure mentors are verified, content is moderated, and student data stays private** | High | Fake credentials, spam or unsafe content, session recordings, and AI training on transcripts can erode trust and discourage candid participation. | Manual admin checks, report buttons, deleting chat history, and avoiding sensitive sharing. | Admin verification and moderation, verified badges, Row-Level Security, TLS 1.3, no audio or video recording, and no public AI training on student data. |
| **Build a credible tutoring portfolio and reputation** | Med | Informal testimonials and social profiles do not prove teaching quality; reviews can be gamed, and talented peers lack a professional academic portfolio. | LinkedIn, Facebook recommendations, tutoring-center profiles, and word-of-mouth. | Verified badges, multidimensional ratings, Koban reputation, and a public mentor portfolio with credentials and teaching scope. |
| **Access affordable academic support** | Med | Commercial tutor rates and marketplace fees exclude many students; free alternatives lack accountability and personalization. | Paid tutors and centers, free YouTube lessons, self-study, and general-purpose AI chatbots. | Peer-to-peer mentoring with student-friendly or zero-cost access. |
| **Access course-grounded resources and past papers** | Med | Resources are scattered, outdated, or paywalled; quality and copyright status vary across sources. | Facebook file dumps, Google Drive links, university LMS, and paid marketplaces. | Course-tagged repository with mentor-curated resources, previews, bookmarks, ratings, and zero-egress downloads. |
| **Follow a long-term personalized learning roadmap** | Low | Sessions can feel disconnected; students may not see how topics build toward exam or course goals, and progress is hard to verify. | Self-made study plans, tutor advice, and generic online syllabi. | Mentor-designed roadmap with milestones, mastery checkpoints, progress tracking, and session alignment. |

### 3.5 Alternatives and Competition
*Author: Dat Nguyen | Review: Hao Lam | Edit: Tri Le*

To establish a defensible market position, Mentora synthesizes the empirical findings from the PA1 *Existing Application Survey* ([`existing_app_survey.md`](../management/existing_app_survey.md)), which surveyed 5 leading domestic and international tutoring solutions: **Wyzant, Preply, Superprof, Gia sư Dân Trí, and VietTutor**.

#### 3.5.1 Evaluation of the 5 Surveyed Applications
*Author: Dat Nguyen | Review: Hao Lam | Edit: Tri Le (inherits Section 3.5 attribution)*
1. **Wyzant (US Commercial Marketplace):**
   - *Strengths:* Exceptional search filtering by subject, hourly budget, and verified student reviews; polished profile showcase and dispute mediation.
   - *Weaknesses for Mentora Target Audience:* Premium pricing ($30–$80/hour) completely unaffordable for Vietnamese K-12 and university students; relies heavily on high-bandwidth video conferencing; disconnected from Vietnamese university course syllabi; lacks automated post-session active recall tooling.
2. **Preply (Global Language & Academic Marketplace):**
   - *Strengths:* Best-in-class conversion UX, streamlined mobile scheduling, and transparent trial lesson booking.
   - *Weaknesses for Mentora Target Audience:* Strongly oriented toward language instruction rather than STEM, economics, or general coursework; enforces video calling that induces camera fatigue; locks users into recurring subscription plans; lacks collaborative rich-text notes and whiteboard capabilities.
3. **Superprof (Global Freelance Directory):**
   - *Strengths:* Extensive global tutor directory across diverse disciplines with transparent hourly rates.
   - *Weaknesses for Mentora Target Audience:* Booking relies on slow, inquiry-based messaging rather than real-time slot locking; tutor quality varies wildly due to weak academic verification; lacks an integrated academic study room or automated retention synthesis.
4. **Gia sư Dân Trí (Traditional Vietnamese Tutoring Agency):**
   - *Strengths:* Strong local brand trust among Vietnamese parents and secondary school families; familiar grade-level categorizations.
   - *Weaknesses for Mentora Target Audience:* Traditional agency model relying on manual phone calls and coordinator intermediaries; zero real-time calendar slot reservation; no digital collaboration tools, interactive whiteboards, or AI study support.
5. **VietTutor (Localized Vietnamese Course & Tutor Portal):**
   - *Strengths:* Localized search by academic subjects and metropolitan regions (Ho Chi Minh City, Hanoi); accessible introductory packages.
   - *Weaknesses for Mentora Target Audience:* Functions primarily as a static directory and contact lead-generation form; lacks algorithmic mutual compatibility matching; provides no real-time in-session collaborative workspace or post-session revision aids.

#### 3.5.2 Multi-Dimensional Comparative Analysis Matrix
*Author: Dat Nguyen | Review: Hao Lam | Edit: Tri Le (inherits Section 3.5 attribution)*

| Platform | Target Audience | Matching Mechanism | In-Session Interaction | Pricing & Accessibility | Syllabus Alignment | Post-Session Retention |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **VietTutor** | Vietnamese K-12 & test-prep students | Static directory browsing by city & subject | Offline / external phone consultation | Local commercial rates (VND) | Broad national grade levels | None (external to platform) |
| **Gia sư Dân Trí** | Vietnamese parents & K-12 pupils | Manual agency coordinator assignment | Offline home tutoring / external phone | Traditional agency commission | Vietnamese national textbook standards | None (manual tutor notes) |
| **Superprof** | Global hobbyists & academic students | Keyword & category filters | Video calling or off-platform coordination | Free contact pass + tutor rate ($15–$50/hr) | General subject level only | None |
| **Preply** | Global language learners | Keyword, price, availability filters | Video calling & chat | Subscription model ($15–$60/hr) | General language frameworks (CEFR) | Basic vocabulary flashcards |
| **Wyzant** | US K-12 & college students | Multi-facet filter (reviews, hourly rate) | Proprietary video room & text chat | High commercial rates ($30–$80/hr) | US curriculum & AP/SAT prep | Manual tutor notes summary |
| **Mentora (Our Product)** | **Vietnamese K-12 & university students across all faculties** | **Meowtor Semantic Compatibility Ribbon (% match) & Mutual Unlock** | **Distraction-Free 2-Person Workspace (WYSIWYG Markdown + Stylus Whiteboard)** | **$0 / month zero-cost student tier; Koban peer coins** | **Specific university course codes & K-12 exam syllabi** | **Automated Gemini synthesis: Concept summaries, 3-day plans, diagnostic quizzes & flashcards** |

#### 3.5.3 Mentora's Competitive Edge (Core Differentiating Pillars)
*Author: Dat Nguyen | Review: Hao Lam | Edit: Tri Le (inherits Section 3.5 attribution)*
1. **Course-Grounded Semantic Compatibility Matching:** Rather than forcing learners to scroll through sterile directory cards or negotiate via chat, Meowtor computes a transparent compatibility score (e.g., 94% Match) based on natural language study blockers, syllabus overlap, and mutual calendar availability.
2. **Distraction-Free Two-Person Shared Academic Workspace:** Mentora completely replaces awkward, high-bandwidth video conferencing with a zero-barrier WYSIWYG note editor and an integrated stylus whiteboard canvas. Keystrokes and pen strokes synchronize over WebSockets under 100ms with negligible data bandwidth (<15 KB/s).
3. **Strict Pedagogical Separation (Human Authority vs. AI Study Buffer):** Mentora upholds academic integrity by ensuring the human peer mentor retains sole teaching authority, while Meowtor acts strictly as an active-learning buffer—generating diagnostic quizzes, spaced-repetition flashcards, and 3-day study schedules without solving homework or hallucinating lectures.
4. **Zero-Cost Edge Infrastructure:** Mentora is architected to operate at zero server maintenance cost using modern edge services (Cloudflare Pages/Workers, Supabase free tier, Cloudflare R2 zero-egress storage), making high-quality mentorship freely accessible to every student.

---

## 4. Product Overview
*Author: Hao Lam | Review: Tri Le | Edit: Dat Nguyen*

### 4.1 Product Perspective
*Author: Hao Lam | Review: Tri Le | Edit: Dat Nguyen*

Mentora operates as an independent, cloud-native academic social network and collaborative mentoring environment. It occupies a critical operational niche between informal, unorganized student communication channels (Zalo, Messenger, Discord) and formal institutional Learning Management Systems (Moodle, Canvas, Blackboard). 

While institutional LMS platforms focus on administrative tasks—such as grade books, syllabus hosting, and one-way assignment submissions—they provide zero real-time peer matching or collaborative study spaces. Conversely, informal chat groups cause fragmented discussions, unverified advice, and scheduling chaos. Mentora serves as the dedicated peer-learning collaboration layer that connects verified senior student mentors with struggling mentees through structured roadmaps, conflict-free scheduling, and distraction-free academic co-authoring.

The system context diagram below illustrates the operational boundary of Mentora and its interfaces with external entities:

```mermaid
flowchart TD
    subgraph Actors [Primary System Actors]
        Mentee[Learner / Mentee]
        Mentor[Peer Mentor / Tutor]
        Admin[Platform Administrator]
    end

    subgraph ClientApp [Mentora Client Application Next.js 16]
        UI[Responsive Web Interface Tailwind CSS 4]
        MatchCards[Tinder-Style Match Cards and Catalog]
        CalendarBook[Interactive Weekly Calendar Dispatcher]
        Workspace[Two-Person Shared Academic Workspace]
        SyncEngine[Real-time Sync Client WebSocket]
    end

    subgraph EdgeServices [Cloudflare Edge and CDN Infrastructure]
        EdgeCDN[Cloudflare CDN and TLS 1.3]
        EdgeWorkers[Cloudflare Workers Proxy]
        R2Storage[Cloudflare R2 Object Storage]
    end

    subgraph BackendTier [Mentora Backend Services Tier]
        FastAPI[FastAPI Gateway]
        SupabaseAuth[Supabase Auth and JWT]
        RealtimeServer[Supabase Realtime Engine]
    end

    subgraph DataTier [Data and Persistence Layer]
        Postgres[(Supabase PostgreSQL 16)]
    end

    subgraph ExternalCloud [External Cloud and AI Integrations]
        GoogleAuth[Google Identity Provider OAuth 2.0]
        GoogleCal[Google Calendar Sync Service]
        GeminiAPI[Google Gemini Flash API]
    end

    Mentee --> UI
    Mentor --> UI
    Admin --> UI

    UI --> MatchCards
    UI --> CalendarBook
    UI --> Workspace
    Workspace --> SyncEngine

    UI --> EdgeCDN
    SyncEngine --> EdgeCDN
    EdgeCDN --> EdgeWorkers

    EdgeWorkers --> FastAPI
    EdgeWorkers --> SupabaseAuth
    EdgeWorkers --> RealtimeServer
    EdgeWorkers --> R2Storage

    FastAPI --> Postgres
    SupabaseAuth --> Postgres
    RealtimeServer --> Postgres

    SupabaseAuth -.-> GoogleAuth
    FastAPI -.-> GoogleCal
    FastAPI -.-> GeminiAPI
```

### 4.2 Project & System Assumptions
*Author: Hao Lam | Review: Tri Le | Edit: Dat Nguyen*

Assumptions are current operational premises treated as true throughout the product lifecycle. Each assumption is accompanied by an empirical basis, validation mechanism, and impact if invalidated:

| ID | Assumption Statement | Rationale / Basis | Validation Mechanism | Impact if Invalidated |
| :--- | :--- | :--- | :--- | :--- |
| **A-VIS-01** | **Single Sign-On Availability:** All students and mentors possess an accessible Google account or university email domain (`@clc.fitus.edu.vn`, `@hcmus.edu.vn`). | Ubiquitous adoption of Google Workspace across Vietnamese universities and high schools. | Validated during sprint user onboarding and login telemetry. | Fall back to standard email/password authentication with magic-link verification. |
| **A-VIS-02** | **Relational ACID & Pessimistic Slot Locking:** The PostgreSQL database engine reliably executes `FOR UPDATE SKIP LOCKED` transactions to enforce 10-minute slot holds without collision. | Supabase PostgreSQL 16 transaction isolation semantics. | Automated concurrency load tests simulating 50 concurrent booking attempts on a single slot. | Revert to Redis distributed locking or serialized queue-based scheduling. |
| **A-VIS-03** | **Stylus & Pointer Event Compatibility:** Modern touchscreen tablets (Apple iPad/Pencil, Android tablets, touchscreen laptops) correctly dispatch W3C Pointer Events (Level 3) for whiteboard drawing. | Broad modern browser compliance with standard Pointer Events API. | Verified across physical device test matrix (iPad Air, Samsung Galaxy Tab, Windows Touch). | Fall back to standard touch/mouse coordinates with software stroke smoothing. |
| **A-VIS-04** | **Campus Network WebSocket Permissiveness:** University Wi-Fi and mobile 4G/5G carriers allow persistent WebSocket connections (RFC 6455) over standard HTTPS port 443. | Campus network infrastructure tests at FIT-HCMUS. | Network probe executed on initial client connection; automated fallback to HTTP long-polling if blocked. | Co-authoring latency increases from sub-100ms to 300–500ms under HTTP long polling. |
| **A-VIS-05** | **Course Code & Syllabus Taxonomy:** Mentors and mentees can categorize academic needs using recognized course identifiers (e.g., `CSC13002`, `CALC101`, `THPT-Toan12`). | University registration handbooks and national high school examination curriculums. | Catalog reviewed against official university course registries during admin setup. | Rely on freeform natural language semantic matching with Meowtor embedding vectors. |
| **A-VIS-06** | **AI Free-Tier Quota Adequacy:** The Google Gemini Flash API free developer quota (15 requests/minute, 1,000,000 tokens/minute) is sufficient for MVP testing. | Estimated MVP traffic: 5–10 active concurrent sessions generating post-session retention buffs. | Token usage and rate-limit monitoring recorded in daily AI telemetry logs. | Implement client-side request queuing, prompt caching, and static flashcard templates. |
| **A-VIS-07** | **Zero Public AI Training on Student Data:** Session notes and student briefs sent to the LLM API edge proxy are processed ephemerally and never ingested into public model training datasets. | Google Cloud API terms of service for developer/enterprise API endpoints and ISO/IEC 42001. | Verify API configuration parameters (`enable_training=false`) in backend proxy headers. | Student trust compromised; must transition to an air-gapped open-source model (e.g., Llama 3 via local Ollama). |
| **A-VIS-08** | **Zero-Cost Edge Infrastructure Feasibility:** Free tiers of Cloudflare Pages/Workers, Supabase 500 MB database, and Cloudflare R2 10 GB storage sustain operations across all 5 sprints. | Low architectural overhead: text-and-vector co-authoring consumes negligible compute and bandwidth (<15 KB/s). | Weekly database quota checks and bandwidth monitoring during sprint reviews. | Utilize GitHub Student Developer Pack credits ($200 DigitalOcean) as a financial backstop. |

### 4.3 Technical Dependencies
*Author: Hao Lam | Review: Tri Le | Edit: Dat Nguyen*

The implementation of Mentora relies upon specific technological components across the application stack:

1. **Frontend Application Framework:**
   - **Next.js 16 (App Router):** Server-side rendering (SSR), static site generation, and optimized client hydration.
   - **React 19 & TypeScript:** Component architecture, hooks, and static type safety.
   - **Tailwind CSS 4:** Modern CSS engine for responsive utility styling and dark/light academic themes.
   - **Lucide React:** Lightweight, accessible SVG icon library.
2. **Real-Time Academic Workspace Tier:**
   - **Tiptap / ProseMirror:** Extensible headless rich-text WYSIWYG editor supporting dual-cursor awareness, task checklists, and in-line `#quiz` tagging.
   - **KaTeX / LaTeX Rendering Engine:** High-performance client-side mathematical equation and chemical formula typesetting.
   - **HTML5 Canvas & W3C Pointer Events:** Vector whiteboard supporting active stylus pressure, pen colors, and geometric shape rendering.
   - **WebSocket Protocol (RFC 6455):** Bi-directional, sub-100ms character and vector stroke synchronization engine.
3. **Backend & Cloud Persistence Infrastructure:**
   - **Supabase (PostgreSQL 16):** Relational data management, Row-Level Security (RLS) enforcement, and Realtime WebSocket replication.
   - **FastAPI 0.143 (Python):** Decoupled microservice layer executing business logic, calendar invite generation, and token management.
   - **Pydantic v2:** Rigorous runtime schema validation for LLM structured outputs.
4. **Artificial Intelligence Engine:**
   - **Google Gemini Flash API:** Low-latency generative AI model powering Meowtor's semantic goal matching, study brief formulation, and post-session flashcard/quiz synthesis.
   - **OWASP LLM 2026 Guardrail Filter:** Prompt-boundary validation layer preventing direct homework solving, cheating, and prompt injection attacks.
5. **Edge Hosting & Content Distribution:**
   - **Cloudflare Pages & Workers:** Global edge CDN hosting and reverse proxy dispatch with TLS 1.3 termination.
   - **Cloudflare R2 Storage:** S3-compatible, zero-egress asset storage for verified tutor transcript PDFs and student study sheets.

---

## 5. Product Features & User Workflows
*Author: Hao Lam, Tri Le | Review: Duc Nguyen | Edit: Dat Nguyen, Duc Van*

The 11 functional groups (10 product + 1 delivery) work together to guide students from finding a tutor to retaining concepts after every study session. Each group is identified by its WBS reference so that the plan, this document, the use cases, and the tests share one traceability key.

```mermaid
flowchart TD
    subgraph Discovery [Phase 1: Discovery and Roadmap Alignment]
        F1["FG1 Authentication and RBAC<br/>Google SSO, roles, onboarding"] --> F2["FG2 Mentor Discovery and Matching<br/>Course filters and compatibility score"]
        F2 --> F3["FG3 Booking and Smart Schedule<br/>Calendar and 10-minute slot hold"]
    end

    subgraph StudyRoom [Phase 2: Live Collaboration and AI Support]
        F3 --> F4["FG4 Two-Person Shared Workspace<br/>WYSIWYG notes and whiteboard"]
        F4 --> F5["FG5 AI Diagnostic Intake<br/>Pre-session study brief"]
        F4 --> F6["FG6 Post-Session Synthesis<br/>Concept summary and 3-day plan"]
        F6 --> F7["FG7 Practice Quiz and Flashcards<br/>Active-recall revision deck"]
    end

    subgraph Growth [Phase 3: Trust, Resources and Continuous Delivery]
        F6 --> F8["FG8 Ratings, Reputation and Koban<br/>Reviews, badges and rewards"]
        F6 --> F9["FG9 Course Resource Repository<br/>Tagged study materials"]
        F8 --> F10["FG10 Admin Verification and Moderation<br/>Credentials, reports and catalogue"]
        F9 --> F10
        F10 --> F11["FG11 Documentation, QA and Delivery<br/>Specs, tests and release"]
    end
```

### 5.1 Authentication and Role-Based Access Control (FG1)
*Author: Tri Le | Review: Hao Lam | Edit: Duc Nguyen*

Provides secure single sign-on (SSO) via Google alongside university domain verification (`@clc.fitus.edu.vn`, `@hcmus.edu.vn`). Users receive dedicated dashboard interfaces tailored to whether they interact as a Student (Mentee), a Peer Mentor (Tutor), or an Administrator, with robust role-based permission gating. Onboarding collects the role and academic level, and suspended accounts are denied access with a clear message. This ensures students can safely book verified mentors while keeping administrative audit logs secure.

### 5.2 Meowtor-Powered Mentor Discovery and Mutual Compatibility Matching (FG2)
*Author: Tri Le | Review: Hao Lam | Edit: Duc Nguyen*

Enables learners to discover peer mentors through dynamic compatibility cards (Tinder-style matching) and detailed academic profiles (LinkedIn-style showcase). Powered by Meowtor AI's semantic matching engine, it evaluates natural language learning objectives against mentor profiles across K-12 subjects, university faculties, and standardized exams (IELTS, SAT). The system computes a transparent compatibility score ribbon (e.g., 94% Match) with contextual rationale, eliminating sterile directory searches and benefiting struggling students by quickly connecting them with compatible peer guides.

### 5.3 Interactive Booking and Smart Calendar Dispatcher (FG3)
*Author: Tri Le | Review: Hao Lam | Edit: Duc Nguyen*

Features an automated scheduling coordinator where mentors define available teaching windows, manage their weekly time commitment, and mentees request matching slots. It eliminates scheduling friction through 1-click booking, conflict-free slot locking via database row locks (`FOR UPDATE SKIP LOCKED`), automated Shared Academic Workspace room provisioning, and cross-platform calendar synchronization. This feature prevents double-booking disputes, directly benefiting busy university mentors and anxious students needing guaranteed study appointments.

### 5.4 Two-Person Shared Academic Workspace (FG4)
*Author: Tri Le | Review: Hao Lam | Edit: Duc Nguyen*

Delivers a lightweight, distraction-free virtual workspace designed specifically for two-person academic mentoring, uniting WYSIWYG rich text with an integrated collaborative Whiteboard canvas. It features dual-cursor presence with distinct role colors (<100ms sync latency), live LaTeX math rendering, syntax-highlighted code blocks, and full stylus/touch handwriting support. This workspace eliminates the bandwidth overhead and awkward social friction of video calls, benefiting all learners from secondary school students sketching geometry to university peers deriving calculus equations.

### 5.5 AI Diagnostic Intake (FG5)
*Author: Hao Lam | Review: Tri Le | Edit: Dat Nguyen*

Operates as Mentora's intelligent academic cat mascot copilot powered by Google Gemini Flash during the booking step. Meowtor asks the mentee 2-3 targeted diagnostic questions and converts the answers into a concise pre-session Study Brief grounded in the selected course, topic, and learning goal. In alignment with **NIST AI 600-1** and **OWASP LLM 2026 (LLM06: Excessive Agency)**, Meowtor never teaches course content, never solves homework, and never replaces the human mentor. If the AI service is unavailable, the intake falls back to a structured form so booking can still complete.

### 5.6 Post-Session Synthesis and Study Progress (FG6)
*Author: Hao Lam | Review: Tri Le | Edit: Dat Nguyen*

Immediately following session wrap-up in the Shared Academic Workspace, Meowtor converts co-authored notes into permanent learning assets without human manual effort. It synthesizes an Executive Concept Summary distilling core takeaways, generates a 3-Day Adaptive Study Plan sequencing immediate review tasks, and preserves the raw notes if synthesis fails so the mentee can regenerate. The same section provides the study-progress analytics view (UC-09) that summarizes study hours, topics mastered, upcoming sessions, and course confidence over time; analytics is a supporting view inside FG6, not a separate functional group.

### 5.7 Practice Quiz and Flashcard Generator (FG7)
*Author: Hao Lam | Review: Tri Le | Edit: Dat Nguyen*

Generates 3-5 diagnostic self-assessment questions and a spaced-repetition flashcard deck from mentor-approved session content. Cards carry Hard, Good, and Easy difficulty ratings and are added to the student's personal revision queue. Outputs must remain grounded in the co-authored notes, must not reveal direct homework answers, and must be rejectable or regenerable by the mentee.

### 5.8 Peer Review, Rating and Reputation Management (FG8)
*Author: Duc Nguyen | Review: Hao Lam | Edit: Tri Le*

Enables mentees to submit multi-dimensional feedback (pedagogical clarity, patience, punctuality) and qualitative reviews following each completed session. A transparent reputation engine calculates verified badges (e.g., "Top 5% Mentor in Algorithms") and awards Koban Coins to mentors. This feature incentivizes high-quality teaching, establishes meritocratic credibility, and protects learners from low-effort instruction.

### 5.9 Course Resource Repository (FG9)
*Author: Duc Nguyen | Review: Hao Lam | Edit: Tri Le*

Enables mentors to curate, tag, and publish course-grounded study sheets, past-exam walkthroughs, and curated cheat sheets organized by academic week and course topic. Mentees can search, preview, bookmark, and download resources directly through high-speed edge distribution via Cloudflare R2 with zero egress fees, enriching the peer learning commons across all participating institutions. This centralized knowledge repository eliminates fragmented chat attachments, accelerates student revision efficiency, and rewards verified contributors through peer upvotes and Koban recognition.

### 5.10 Admin Verification and Content Moderation (FG10)
*Author: Duc Nguyen | Review: Hao Lam | Edit: Tri Le*

Provides the administrator console for verifying mentor transcripts, certificates, and academic credentials; managing the global course catalogue; and reviewing reported profiles, resources, and reviews. Moderation decisions carry a reason and an audit record, and the team targets a 24-hour response to reports. This group protects trust in the marketplace and enforces academic-integrity and community standards.

### 5.11 Documentation, Quality Assurance and Delivery (FG11)
*Author: Duc Van | Review: Hao Lam | Edit: Tri Le*

Maintains the requirements, design, management, and test documentation; defines sprint acceptance criteria; validates functionality through test cases, bug review, and user-flow checks; and prepares the final presentation, deployment evidence, versioned artifacts, and submission package. This delivery group is planned and tracked like the ten product groups and is part of the 11-group traceability baseline.

### 5.12 Functional Requirements
*Author: Tri Le, Duc Van | Review: Hao Lam | Edit: Duc Nguyen*

Every functional requirement below has a unique identifier, a single testable behaviour, and a functional-group owner. The use-case specification maps each requirement to at least one use case, and the test plan maps it to at least one executed test case.

| ID | Functional Group | Requirement |
| :--- | :--- | :--- |
| **FR-001** | FG1 | The system MUST authenticate users through Google SSO and verify an academic or personal email domain during sign-in. |
| **FR-002** | FG1 | The system MUST collect role (Student or Mentor) and academic level (Secondary, High School, University) during onboarding. |
| **FR-003** | FG1 | The system MUST provision role-specific dashboards and block routes that the signed-in role is not permitted to access. |
| **FR-004** | FG1 | The system MUST deny access to suspended accounts and display a clear account-status message. |
| **FR-005** | FG2 | The system MUST let a mentee search mentors by course code, subject, academic level, availability, rating, and fee. |
| **FR-006** | FG2 | The system MUST display a compatibility score with a short contextual rationale for each recommended mentor. |
| **FR-007** | FG2 | The system MUST display a mentor profile with credentials, teaching scope, availability, and reviews. |
| **FR-008** | FG3 | The system MUST let mentors publish 30-minute and 60-minute availability windows. |
| **FR-009** | FG3 | The system MUST prevent double-booking by acquiring an atomic slot lock and releasing an unconfirmed hold after 10 minutes. |
| **FR-010** | FG3 | The system MUST support booking confirmation, cancellation, rescheduling, and calendar synchronization. |
| **FR-011** | FG3 | The system MUST provision a private workspace automatically when a booking is confirmed. |
| **FR-012** | FG4 | The system MUST provide real-time dual-cursor WYSIWYG note editing for the two session participants. |
| **FR-013** | FG4 | The system MUST provide a whiteboard with stylus, touch, and mouse input plus snapshot capture. |
| **FR-014** | FG4 | The system MUST restrict workspace access to the two booked participants. |
| **FR-015** | FG5 | The system MUST ask the mentee 2-3 diagnostic questions during booking. |
| **FR-016** | FG5 | The system MUST convert intake answers into a structured pre-session Study Brief for the mentor. |
| **FR-017** | FG5 | The system MUST provide a non-AI fallback form when the AI service is unavailable. |
| **FR-018** | FG6 | The system MUST generate an executive concept summary from the co-authored session notes. |
| **FR-019** | FG6 | The system MUST generate a 3-day adaptive study plan after the session. |
| **FR-020** | FG6 | The system MUST show study hours, topics, sessions, and confidence trends in the progress view (UC-09). |
| **FR-021** | FG6 | The system MUST preserve raw notes and offer regeneration when synthesis fails. |
| **FR-022** | FG7 | The system MUST generate 3-5 diagnostic multiple-choice questions from session content. |
| **FR-023** | FG7 | The system MUST generate flashcards with Hard, Good, and Easy spaced-repetition ratings. |
| **FR-024** | FG7 | The system MUST add generated quiz and flashcard items to the mentee's personal revision queue. |
| **FR-025** | FG7 | The system MUST ground generated items in mentor-approved notes and MUST NOT output direct homework answers. |
| **FR-026** | FG8 | The system MUST collect clarity, patience, and punctuality ratings after a completed session. |
| **FR-027** | FG8 | The system MUST aggregate reviews into rating averages, competence badges, and Koban rewards. |
| **FR-028** | FG8 | The system MUST let an administrator review suspicious or low-quality feedback. |
| **FR-029** | FG9 | The system MUST let mentors upload, tag, preview, and publish course-grounded resources. |
| **FR-030** | FG9 | The system MUST let mentees bookmark and download resources through zero-egress storage with access control. |
| **FR-031** | FG10 | The system MUST let administrators verify transcripts, certificates, and academic credentials. |
| **FR-032** | FG10 | The system MUST let administrators review reported content and record a moderation decision within 24 hours. |
| **FR-033** | FG10 | The system MUST let administrators manage the global course catalogue. |
| **FR-034** | FG11 | The team MUST maintain requirements, design, management, and test documentation for every sprint. |
| **FR-035** | FG11 | The team MUST execute at least 50 test cases across at least 5 use cases and record the evidence. |
| **FR-036** | FG11 | The team MUST deploy a working release and submit the demo, reflective report, and versioned package. |

**Traceability rule:** each functional requirement maps to exactly one functional group, at least one use case in the use-case specification, at least one prototype screen, and at least one test case in `test_plan.md`. Requirements that cannot be traced to all four artefacts are considered incomplete.

### 5.13 End-to-End User Workflows
*Author: Tri Le, Hao Lam | Review: Duc Nguyen | Edit: Dat Nguyen*

To illustrate the concrete runtime behavior of Mentora, two end-to-end user workflows are diagrammed and detailed below.

#### Workflow 1: Discovery → Match Card → 10m Slot Hold → Booking Confirmation
*Author: Tri Le, Hao Lam | Review: Duc Nguyen | Edit: Dat Nguyen (inherits Section 5.13 attribution)*
This workflow guides the student from initial learning goal formulation to confirmed appointment reservation:

```mermaid
flowchart TD
    subgraph S1 ["1. Discovery & Search"]
        A["Mentee Enters Learning Goal<br>(Subject, syllabus, or exam prep)"] --> B["Meowtor Evaluates Alignment<br>(Goal matching & schedule overlap)"]
    end

    subgraph S2 ["2. Match Card Presentation"]
        B --> C["Meowtor Calculates Compatibility<br>(e.g. 94% Compatibility Ribbon)"]
        C --> D["Mentee Reviews Match Cards<br>(Credentials, Mentee Scope & Ratings)"]
    end

    subgraph S3 ["3. 10m Slot Hold & Lock"]
        D --> E["Mentee Selects Desired Slot<br>(Weekly interactive calendar)"]
        E --> F["Pessimistic DB Row Lock<br>(10-Minute Hold with Countdown Timer)"]
        F --> G{"10-Minute Lock<br>Status"}
        G -- "Timer Expires" --> H["Lock Released Automatically<br>(Slot restored for others)"]
        G -- "Proceeds" --> I["Mentee Attaches Study Brief<br>(Coursework pain points & topics)"]
    end

    subgraph S4 ["4. Booking Confirmation"]
        I --> J["Confirm Booking<br>(Koban Coins or Free Credit)"]
        J --> K["Slot Status: Confirmed<br>(Calendar sync & room URL generated)"]
        K --> L["Notifications Dispatched<br>(Discord & Email to Mentor & Mentee)"]
    end
```

**Step-by-Step Technical Walkthrough:**
1. **Discovery & Goal Input:** The mentee navigates to the Discovery screen and inputs their academic target—either by selecting structured course codes (e.g., `CSC13002`, `CALC101`, `IELTS Writing`) or typing natural language objectives (e.g., *"Struggling with binary tree traversal before midterm"*).
2. **Semantic Compatibility Evaluation:** The Meowtor AI matching engine evaluates candidate mentors against syllabus expertise, mentor scope (Can Support vs. Out of Scope), and calendar overlap, computing a compatibility percentage (e.g., 94% Compatibility).
3. **Match Card Inspection:** The mentee reviews Tinder-style compatibility cards displaying mentor credentials, verified GPA/grades, student rating badges, and contextual compatibility reasons.
4. **Interactive Slot Selection & 10-Minute Lock:** The mentee clicks an open 1-hour slot on the mentor's interactive weekly calendar. The backend immediately acquires a **10-minute pessimistic database row lock** on the slot and activates a live countdown timer on the client interface, preventing concurrent booking collisions.
5. **Study Brief Submission & Expiration Handling:** If the 10-minute timer expires before confirmation, the database lock is released automatically and the slot returns to open availability. When the mentee proceeds, they attach a concise Pre-Session Study Brief specifying their exact syllabus pain points.
6. **Booking Finalization:** The mentee confirms the booking using Koban Coins or free-tier credits. The slot transitions to `Confirmed`, generating a private Study Room URL, syncing with Google Calendar, and notifying both parties via Discord and email.

---

#### Workflow 2: Study Room → Co-Authoring Notes & Whiteboard → Meowtor AI Quiz/Flashcards
*Author: Tri Le, Hao Lam | Review: Duc Nguyen | Edit: Dat Nguyen (inherits Section 5.13 attribution)*
This workflow details the live learning session through post-session retention asset generation:

```mermaid
flowchart TD
    subgraph P1 ["1. Join Session"]
        A["Mentor & Mentee Join<br>(Private Study Room URL)"] --> B["Distraction-Free Environment<br>(Zero audio/video surveillance)"]
    end

    subgraph P2 ["2. Live Co-Authoring & Whiteboard"]
        B --> C["Dual-Cursor Note-Taking<br>(WYSIWYG Markdown & live LaTeX)"]
        B --> D["Collaborative Whiteboard<br>(Stylus handwriting & diagrams)"]
        C --> E["Realtime WebSocket Sync<br>(Sub-100ms sync latency)"]
        D --> E
        E --> F["In-Line Marker Tagging<br>(Tags: quiz, flashcard, takeaway)"]
    end

    subgraph P3 ["3. Meowtor Post-Session AI Buffs"]
        F --> G["Wrap Up Session<br>(Co-authored notes dispatched to AI)"]
        G --> H["Meowtor AI Synthesis<br>(Google Gemini Flash Engine)"]
        H --> I["Executive Concept Summary<br>(Key takeaways & formulas)"]
        H --> J["3-Day Adaptive Study Plan<br>(Follow-up revision schedule)"]
        H --> K["Diagnostic Quiz & Flashcards<br>(3-5 MCQs & spaced repetition)"]
    end

    subgraph P4 ["4. Review & Reputation"]
        I --> L["Learner Tests Knowledge<br>(Self-diagnostic quiz & cards)"]
        J --> L
        K --> L
        L --> M["Multi-Dimensional Feedback<br>(Clarity, patience, punctuality)"]
        M --> N["Update Mentor Badges & Coins<br>(Verified portfolio growth)"]
    end
```

**Step-by-Step Technical Walkthrough:**
1. **Secure Session Entry:** Mentor and mentee join the private Two-Person Study Room via their authenticated booking link. The environment is completely distraction-free with zero server-side audio or video surveillance.
2. **Live Co-Authoring & Integrated Whiteboard:** Both participants collaborate simultaneously. The human peer mentor explains key concepts, demonstrates proofs, and writes mathematical formulas via live LaTeX, while the mentee asks questions and sketches geometric figures or mind-maps on the integrated stylus whiteboard canvas.
3. **Sub-100ms WebSocket Synchronization:** Character keystrokes, block updates, and whiteboard vector strokes synchronize across both clients with sub-100ms latency. The mentor tags pivotal takeaways and definitions with inline markers (`#quiz`, `#flashcard`, `#takeaway`).
4. **Session Wrap-Up & Notes Dispatch:** Upon concluding the session, the mentee clicks "Wrap Up Session." The finalized co-authored rich-text notes and whiteboard snapshots are securely dispatched to the Meowtor AI processing pipeline.
5. **Meowtor AI Active Retention Synthesis:** Powered by Google Gemini Flash, Meowtor analyzes the co-authored notes without generating direct lecture hallucinations. It synthesizes:
   - An **Executive Concept Summary** distilling core formulas and mentor recommendations.
   - A **3-Day Adaptive Study Schedule** prioritizing immediate review actions.
   - A **Diagnostic Review Quiz** (3–5 multiple-choice questions) for instant learner self-assessment.
   - An **Active-Recall Flashcard Deck** with spaced-repetition difficulty scoring (Hard, Good, Easy).
6. **Self-Testing & Peer Rating:** The mentee tests their comprehension on the post-session dashboard, rates the flashcard difficulty to schedule future spaced repetition, and submits multi-dimensional peer feedback for the mentor (clarity, patience, punctuality), updating the mentor's Koban coins and reputation badges.

---

## 6. Non-Functional Requirements & Quality Engineering
*Author: Hao Lam | Review: Tri Le | Edit: Dat Nguyen*

Mentora's non-functional attributes are mapped directly to the **ISO/IEC 25010:2023** product quality model (including Safety, Security, Interaction Capability, and Performance Efficiency) and **WCAG 2.2 AA**:

```mermaid
flowchart TD
    NFR["Mentora Quality & Architecture Pillars<br>(ISO/IEC 25010:2023 & WCAG 2.2 AA)"]

    subgraph Cost ["1. Zero-Cost Student Operation"]
        C1["$0 / month total cost to maintain"]
        C2["Cloudflare Pages + Workers Free Tier"]
        C3["DigitalOcean GitHub Student Pack ($200 credit)"]
        C4["Cloudflare R2 ($0 egress fees on downloads)"]
    end

    subgraph Perf ["2. Speed & Low Latency"]
        P1["Page Load FCP under 1.5s globally via edge CDN"]
        P2["Tutor multi-facet search sub-300ms"]
        P3["Real-time markdown sync latency sub-100ms"]
        P4["Meowtor AI quiz/flashcard generation under 1.5s"]
    end

    subgraph Sec ["3. Security, AI Safety & Privacy"]
        S1["TLS 1.3 encryption on all connections"]
        S2["Zero audio/video surveillance (Text-Driven Workspace)"]
        S3["PostgreSQL Row-Level Security (RLS)"]
        S4["Zero student data fed to public AI training (ISO 42001)"]
    end

    subgraph Rel ["4. Reliability & Usability"]
        R1["99.5% uptime target across semester"]
        R2["Daily automated database backups"]
        R3["3 or fewer clicks from match card to booking"]
        R4["WCAG 2.2 AA touch targets (24px or larger)"]
    end

    NFR --> Cost
    NFR --> Perf
    NFR --> Sec
    NFR --> Rel
```

### 6.0 Non-Functional Requirement Register
*Author: Hao Lam | Review: Tri Le | Edit: Dat Nguyen*

| ID | Quality Area | Measurable Requirement | Verification Method |
| :--- | :--- | :--- | :--- |
| **NFR-001** | Usability | A mentee can reach booking confirmation from a match card in 3 or fewer clicks. | Moderated task walkthrough and click count |
| **NFR-002** | Accessibility | All interactive targets are at least 24x24 CSS pixels, and sign-in requires no cognitive puzzle. | WCAG 2.2 AA audit for SC 2.5.8 and 3.3.8 |
| **NFR-003** | Reliability | The service targets 99.5% uptime during the semester, including exam weeks. | Monthly uptime report and incident log |
| **NFR-004** | Reliability | Core matching, booking, and note co-authoring remain usable when the AI provider is unavailable. | AI outage simulation |
| **NFR-005** | Performance | First Contentful Paint is under 1.5 seconds on a standard campus connection. | Lighthouse or equivalent lab measurement |
| **NFR-006** | Performance | Multi-facet search returns results within 300 ms for 5,000 active listings. | Load test with seeded catalogue |
| **NFR-007** | Performance | Character and whiteboard-stroke synchronization completes in under 100 ms. | Two-client latency measurement |
| **NFR-008** | Performance | Quiz and flashcard generation streams within 1.5 seconds of session wrap-up. | Timed generation test |
| **NFR-009** | Security | All traffic uses TLS 1.3 and tokens are encrypted at rest with AES-256. | Configuration audit and header scan |
| **NFR-010** | Privacy | Row-Level Security prevents any user from reading another user's notes, briefs, or bookings. | RLS policy tests with two accounts |
| **NFR-011** | AI safety | AI never produces direct homework solutions and rejects prompt-injection attempts in adversarial tests. | Adversarial prompt test suite |
| **NFR-012** | Cost | Monthly infrastructure cost remains $0 on free or student tiers. | Billing and quota review each sprint |
| **NFR-013** | Compatibility | The application runs on Chrome 120+, Safari 17+, Firefox 120+, and Edge 120+ without plugins. | Cross-browser regression matrix |

### 6.1 Usability & Interaction Capability (WCAG 2.2 AA)
*Author: Hao Lam | Review: Tri Le | Edit: Dat Nguyen*

- Responsive web interface accessible on standard desktop viewports (1440x900, 1920x1080) and mobile devices (Chrome/Safari).
- Booking a mentor requires 3 or fewer clicks from discovery match card to booking confirmation.
- Adherence to **WCAG 2.2 AA** accessibility standards: minimum interactive target sizes $\ge 24\times24$ CSS pixels (Criterion 2.5.8), single-pointer alternatives for canvas dragging (Criterion 2.5.7), and accessible single-sign-on without cognitive login puzzles (Criterion 3.3.8).

### 6.2 Reliability & Availability
*Author: Hao Lam | Review: Tri Le | Edit: Dat Nguyen*

- Target uptime of 99.5% during academic semesters, particularly during midterm and final exam weeks.
- Automated database backups executed daily with point-in-time recovery on Supabase.
- Graceful degradation: in the event of an external AI outage, core matching, calendar booking, and note co-authoring remain fully operational.

### 6.3 Performance Efficiency
*Author: Hao Lam | Review: Tri Le | Edit: Dat Nguyen*

- Web pages and dashboard views achieve First Contentful Paint (FCP) under 1.5 seconds globally via edge CDN.
- Multi-facet search and compatibility queries return results within 300ms for catalogs of up to 5,000 active listings.
- Real-time collaborative workspace synchronizes characters and whiteboard strokes between participants with sub-100ms latency.
- Meowtor AI quiz and flashcard generation streams results within 1.5 seconds of session conclusion.

### 6.4 Security, AI Safety & Student Privacy (ISO 42001 & OWASP LLM 2026)
*Author: Hao Lam | Review: Tri Le | Edit: Dat Nguyen*

- **AI Safety & Anti-Cheating (ISO 25010:2023 Safety & NIST AI 600-1):** The platform actively mitigates academic dishonesty by forbidding AI from solving homework problems or generating entire essays.
- **Zero Surveillance Guarantee:** Sessions operate within a protected collaborative Markdown workspace with zero audio or video surveillance, keeping student interactions private, focused, and free from intrusive recording.
- **Information Protection:** All network traffic encrypted in transit via TLS 1.3; sensitive credentials and tokens encrypted at rest with AES-256. Strict PostgreSQL Row-Level Security (RLS) ensures students cannot access other students' private session notes, study briefs, or booking records.
- **Model Privacy (ISO/IEC 42001):** Zero personal student data or session transcripts shared with public third-party model training datasets.

### 6.5 Zero-Cost Student Operation
*Author: Hao Lam | Review: Tri Le | Edit: Dat Nguyen*

- Architecture engineered for $0/month total maintenance cost, utilizing Cloudflare Pages and Workers free tiers, DigitalOcean GitHub Student Developer Pack credits ($200), and Cloudflare R2 zero-egress asset storage.

### 6.6 Platform & Compatibility Requirements
*Author: Hao Lam | Review: Tri Le | Edit: Dat Nguyen*

- **Web Browser Support:** Full cross-browser compatibility across Google Chrome (>= 118), Apple Safari (>= 17), Mozilla Firefox (>= 120), and Microsoft Edge (>= 118) without requiring proprietary browser extensions or plugins.
- **Client Form Factors & Viewports:** Responsive user interface designed and validated across desktop viewports (1440x900, 1920x1080), laptop/tablet viewports (1024x768), and mobile handheld viewports (390x844) with touch-friendly interaction targets (>= 24x24 px).
- **Server Runtime & Execution Environment:** Node.js 20+ LTS runtime for Next.js 16 App Router frontend deployed on Cloudflare Pages / Vercel Edge; Python 3.12+ ASGI runtime for FastAPI microservices containerized via Docker on Ubuntu 24.04 LTS.
- **Database & Storage Compatibility:** PostgreSQL 16+ with pgvector extension hosted on Supabase; S3-compatible API specification for Cloudflare R2 object storage.
