# Vision Document
## Mentora - Peer Tutoring & Collaborative Study Platform

**Course:** CSC13002 - Introduction to Software Engineering (24C04)  
**Author:** Tri Le, Hao Lam  
**Review:** Hao Lam, Dat Nguyen  
**Edit:** Duc Nguyen, Dat Nguyen, Duc Van  
**Version:** 2.0 (PA2 Standards-Harmonized Edition)  
**Date:** 2026-10-21  

---

## 1. Introduction
*Author: Tri Le | Review: Hao Lam | Edit: Duc Nguyen*

### 1.1 Purpose
*Author: Tri Le | Review: Hao Lam | Edit: Duc Nguyen*

The purpose of this Vision Document is to define the high-level capabilities, user personas, market positioning, architectural boundaries, and user workflows of **Mentora** — a next-generation academic mentorship and peer-learning social network. This document establishes a unified product vision for project stakeholders, the development team, and academic evaluators for Project Assignment 2 (PA2) and subsequent development sprints.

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

Mentora is executed as a 5-week Minimum Viable Product (MVP) across 5 Scrum sprints aimed at deployment prior to midterm examination periods.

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

The matrix below consolidates the recurring needs across learners, peer mentors, and platform administrators. Priority reflects MVP delivery scope: **High** means the need must be demonstrable in the five-week MVP; **Med** means it is important but may be narrowed or partially deferred; **Low** means it is a post-MVP enhancement.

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

| Platform | Target Audience | Matching Mechanism | In-Session Interaction | Pricing & Accessibility | Syllabus Alignment | Post-Session Retention |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **VietTutor** | Vietnamese K-12 & test-prep students | Static directory browsing by city & subject | Offline / external phone consultation | Local commercial rates (VND) | Broad national grade levels | None (external to platform) |
| **Gia sư Dân Trí** | Vietnamese parents & K-12 pupils | Manual agency coordinator assignment | Offline home tutoring / external phone | Traditional agency commission | Vietnamese national textbook standards | None (manual tutor notes) |
| **Superprof** | Global hobbyists & academic students | Keyword & category filters | Video calling or off-platform coordination | Free contact pass + tutor rate ($15–$50/hr) | General subject level only | None |
| **Preply** | Global language learners | Keyword, price, availability filters | Video calling & chat | Subscription model ($15–$60/hr) | General language frameworks (CEFR) | Basic vocabulary flashcards |
| **Wyzant** | US K-12 & college students | Multi-facet filter (reviews, hourly rate) | Proprietary video room & text chat | High commercial rates ($30–$80/hr) | US curriculum & AP/SAT prep | Manual tutor notes summary |
| **Mentora (Our Product)** | **Vietnamese K-12 & university students across all faculties** | **Meowtor Semantic Compatibility Ribbon (% match) & Mutual Unlock** | **Distraction-Free 2-Person Workspace (WYSIWYG Markdown + Stylus Whiteboard)** | **$0 / month zero-cost student tier; Koban peer coins** | **Specific university course codes & K-12 exam syllabi** | **Automated Gemini synthesis: Concept summaries, 3-day plans, diagnostic quizzes & flashcards** |

#### 3.5.3 Mentora's Competitive Edge (Core Differentiating Pillars)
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
*Author: Hao Lam | Review: Tri Le | Edit: Duc Nguyen*

### 4.1 Product Perspective
Mentora operates as an independent, cloud-native web application tailored to the academic lifecycle. It bridges the gap between informal student group chats (Discord, Zalo, Messenger) and formal institutional Learning Management Systems (Moodle, Canvas). While institutional LMS portals focus on grading and assignment distribution, Mentora provides the collaborative, peer-to-peer learning layer where students actively resolve coursework difficulties, co-author study notes, and master challenging concepts together.

### 4.2 Assumptions and Dependencies
1. **Google OAuth & Campus Domain Availability:** It is assumed that users possess a valid Google account or institutional email address to complete single sign-on authentication.
2. **Relational Database & Row-Level Security:** The platform depends on Supabase PostgreSQL for ACID transaction integrity, pessimistic row-level locking during slot reservation, and Row-Level Security (RLS) enforcement.
3. **AI Inference Availability:** Meowtor features depend on LLM model API availability via edge proxies, with structured JSON schema outputs ensuring deterministic response parsing.
4. **Network WebSocket Support:** Collaborative note-taking requires standard WebSocket protocol support on client networks. In the event of strict firewalls blocking WebSockets, the client gracefully falls back to HTTP Long Polling.

---

## 5. Product Features & User Workflows
*Author: Hao Lam, Tri Le | Review: Duc Nguyen | Edit: Dat Nguyen, Duc Van*

The 9 core functional features work together to guide students from finding a tutor to retaining concepts after every study session:

```mermaid
flowchart TD
    subgraph Discovery [Phase 1: Discovery and Roadmap Alignment]
        F1["1. Auth and Domain Gate<br/>Google SSO and Student ID"] --> F2["2. Course-Grounded Tutor Search<br/>Filter by course code, grades, reviews"]
        F2 --> F3["3. Interactive Slot Booking<br/>Weekly calendar and conflict-free lock"]
    end

    subgraph StudyRoom [Phase 2: Live Collaboration and Socratic Guidance]
        F3 --> F4["4. Shared Markdown Workspace<br/>Real-time 2-person notes and live LaTeX"]
        F4 --> F5["5. Meowtor AI Companion<br/>Non-teaching study buffer: briefs and quizzes"]
    end

    subgraph Retention [Phase 3: Synthesis, Review and Growth]
        F4 --> F6["6. Post-Session Synthesis<br/>Automated takeaways and active-recall quiz/flashcards"]
        F6 --> F7["7. Peer Rating and Reputation<br/>Verified badges and student feedback"]
        F6 --> F8["8. Study Progress Analytics<br/>Mastered topics and study hours"]
        F6 --> F9["9. Course Resource Repository<br/>Curated cheatsheets and zero-egress PDF downloads"]
    end
```

### 5.1 Authentication & Role-Based Access Control
*Author: Tri Le | Review: Hao Lam | Edit: Duc Nguyen*

Provides secure single sign-on (SSO) via Google alongside university domain verification (`@clc.fitus.edu.vn`, `@hcmus.edu.vn`). Users receive dedicated dashboard interfaces tailored to whether they interact as a Student (Mentee), a Peer Mentor (Tutor), or an Administrator, with robust role-based permission gating. This ensures students can safely book verified mentors while keeping administrative audit logs secure.

### 5.2 Meowtor-Powered Mentor Discovery & Mutual Compatibility Matching
*Author: Tri Le | Review: Hao Lam | Edit: Duc Nguyen*

Enables learners to discover peer mentors through dynamic compatibility cards (Tinder-style matching) and detailed academic profiles (LinkedIn-style showcase). Powered by Meowtor AI's semantic matching engine, it evaluates natural language learning objectives against mentor profiles across K-12 subjects, university faculties, and standardized exams (IELTS, SAT). The system computes a transparent compatibility score ribbon (e.g., 94% Match) with contextual rationale, eliminating sterile directory searches and benefiting struggling students by quickly connecting them with compatible peer guides.

### 5.3 Interactive Booking & Smart Calendar Dispatcher
*Author: Tri Le | Review: Hao Lam | Edit: Duc Nguyen*

Features an automated scheduling coordinator where mentors define available teaching windows, manage their weekly time commitment, and mentees request matching slots. It eliminates scheduling friction through 1-click booking, conflict-free slot locking via database row locks (`FOR UPDATE SKIP LOCKED`), automated Shared Markdown Workspace room provisioning, and cross-platform calendar synchronization. This feature prevents double-booking disputes, directly benefiting busy university mentors and anxious students needing guaranteed study appointments.

### 5.4 Two-Person Shared Academic Workspace (Collaborative Notes & Whiteboard)
*Author: Tri Le | Review: Hao Lam | Edit: Duc Nguyen*

Delivers a lightweight, distraction-free virtual workspace designed specifically for two-person academic mentoring, uniting WYSIWYG rich text with an integrated collaborative Whiteboard canvas. It features dual-cursor presence with distinct role colors (<100ms sync latency), live LaTeX math rendering, syntax-highlighted code blocks, and full stylus/touch handwriting support. This workspace eliminates the bandwidth overhead and awkward social friction of video calls, benefiting all learners from secondary school students sketching geometry to university peers deriving calculus equations.

### 5.5 Meowtor AI Cat Companion (Core AI: Semantic Matching & Full-Lifecycle Booster)
*Author: Hao Lam | Review: Tri Le | Edit: Dat Nguyen*

Operates as Mentora's intelligent academic cat mascot copilot powered by Google Gemini Flash. Meowtor strictly does not replace the human tutor or generate homework solutions; instead, it serves as an intelligent matching engine, calendar dispatcher, and active-learning buffer across the session lifecycle. In alignment with **NIST AI 600-1** and **OWASP LLM 2026 (LLM06: Excessive Agency)**, Meowtor is bounded to guiding pre-session Study Briefs, providing passive LaTeX/code formatting shortcuts within the workspace dock, and capturing `#quiz` and `#flashcard` tags to power post-session retention assets.

### 5.6 Post-Session Synthesis & Adaptive Quiz/Flashcard Generator
*Author: Hao Lam | Review: Tri Le | Edit: Dat Nguyen*

Immediately following session wrap-up in the Shared Markdown Workspace, Meowtor converts co-authored notes into permanent learning assets without human manual effort. It synthesizes an Executive Concept Summary distilling core takeaways, generates a 3-Day Adaptive Study Plan sequencing immediate review tasks, produces 3–5 diagnostic self-testing questions, and creates digital flashcards with spaced-repetition difficulty scoring (Hard, Good, Easy). This automated pipeline directly benefits mentees by locking in long-term memory retention before exams.

### 5.7 Peer Review, Rating & Reputation Management
*Author: Duc Nguyen | Review: Hao Lam | Edit: Tri Le*

Enables mentees to submit multi-dimensional feedback (pedagogical clarity, patience, punctuality) and qualitative reviews following each completed session. A transparent reputation engine calculates verified badges (e.g., "Top 5% Mentor in Algorithms") and awards Koban Coins to mentors. This feature incentivizes high-quality teaching, establishes meritocratic credibility, and protects learners from low-effort instruction.

### 5.8 Study Progress & Goal Analytics Dashboard
*Author: Duc Nguyen | Review: Hao Lam | Edit: Tri Le*

Provides personalized visualization dashboards for both students and mentors tracking study hours completed, topics mastered, upcoming sessions, and course confidence scores over time. Mentors track student retention, total teaching hours, and feedback trends, while mentees visualize their syllabus completion progress leading up to midterm and final examinations. By synthesizing continuous study engagement into actionable metrics, it prevents last-minute cramming and identifies knowledge gaps early before high-stakes exams. This analytical feedback loop directly benefits students by fostering self-regulated study habits, while academic advisors and mentors gain real-time visibility to offer timely remedial interventions.

### 5.9 Resource Repository & Syllabus Notes Management
*Author: Duc Nguyen | Review: Hao Lam | Edit: Tri Le*

Enables mentors to curate, tag, and publish course-grounded study sheets, past-exam walkthroughs, and curated cheat sheets organized by academic week and course topic. Mentees can search, preview, and download resources directly through high-speed edge distribution via Cloudflare R2 with zero egress fees, enriching the peer learning commons across all participating institutions. This centralized knowledge repository eliminates fragmented chat attachments, accelerates student revision efficiency, and rewards verified contributors through peer upvotes and Koban recognition.

---

### 5.10 End-to-End User Workflows
*Author: Tri Le, Hao Lam | Review: Duc Nguyen | Edit: Dat Nguyen*

To illustrate the concrete runtime behavior of Mentora, two end-to-end user workflows are diagrammed and detailed below.

#### Workflow 1: Discovery → Match Card → 10m Slot Hold → Booking Confirmation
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
- **Server Runtime & Execution Environment:** Node.js 20+ LTS runtime for Next.js 15 App Router frontend deployed on Cloudflare Pages / Vercel Edge; Python 3.12+ ASGI runtime for FastAPI microservices containerized via Docker on Ubuntu 24.04 LTS.
- **Database & Storage Compatibility:** PostgreSQL 16+ with pgvector extension hosted on Supabase; S3-compatible API specification for Cloudflare R2 object storage.

## PA3 delivered increment and environment clarification — 2026-11-14
Author: Codex assisting Hao Lam | Reviewer: pending team review | Editor: Codex

The nine functional groups remain the intended product scope. For PA3, the implemented group is **Session Booking and Availability**: a learner can hold a future mentor slot for ten minutes, confirm it with a study brief, return to persisted booking history, export an ICS calendar file and cancel a future session. A mentor can publish nonoverlapping future availability and view bookings for their sessions.

The demonstration environment is a local desktop browser connecting through Next.js to Python FastAPI and a dedicated PostgreSQL database. It uses synthetic, explicitly labeled learner and mentor accounts with HTTP-only demo-session cookies. Private booking records are protected by participant row-level policies. This is a development/testing user environment; the product's planned Google OAuth and Supabase deployment are not represented as completed. No real credentials, student transcripts or private study materials are required for this rehearsal.

The local increment does not create Google Meet links, email calendar invites, synchronize Google Calendar or use an LLM to generate study briefs. ICS export is a standalone calendar download. Other product groups are represented by UI prototypes and use-case specifications. These boundaries make the PA3 implementation and expected behavior reviewable without changing the full product target.

Quality verification for this increment covers validation, ownership, persistence, expired holds, cancellation, concurrent reservation handling, browser interaction and narrow-screen layout. Earlier numerical product NFRs remain targets; a passing local test run does not establish production latency, scale, uptime or complete WCAG conformance. Domain-eligibility and other contradictory historical product statements require an explicit team decision before production authentication work. The actual PA2 TA feedback is still needed to complete feedback-specific revisions.
