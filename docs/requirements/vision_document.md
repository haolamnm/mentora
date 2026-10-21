# Vision Document
## Mentora - Peer Tutoring & Collaborative Study Platform

**Course:** CSC13002 - Introduction to Software Engineering (24C04)  
**Author:** Tri Le, Hao Lam  
**Review:** Hao Lam  
**Edit:** Duc Nguyen, Dat Nguyen, Duc Van  
**Version:** 1.3  
**Date:** 2026-10-21  

---

## 1. Introduction
*Author: Tri Le | Review: Hao Lam | Edit: Duc Nguyen*

### 1.1 Purpose
The purpose of this Vision Document is to define the high-level capabilities, user personas, market positioning, and structural boundaries of **Mentora** — a next-generation academic mentorship and peer-learning social network. This document establishes a unified product vision for project stakeholders, the development team, and academic evaluators.

### 1.2 Project Scope & Vision
Mentora reconceptualizes academic tutoring by merging the professional credibility of a talent platform (like LinkedIn) with the intuitive, interest-aligned discovery of a modern matching network (like Tinder):
- **Academic Social Network:** Mentors showcase verified subject mastery, accredited certificates, academic portfolios, and explicit "Mentee Scopes" (e.g., target course levels, specific exam prep, or struggling freshman guidance). Mentees publish learning goals, syllabus pain points, and preferred study paces.
- **Meowtor-Powered Mutual Compatibility Matching:** Instead of navigating sterile, one-way tutor directories, learners and mentors discover each other through compatibility cards driven by Meowtor AI. Meowtor performs semantic matching across course syllabi, natural language learning goals, mutual schedule availability, and teaching styles to calculate an instant compatibility score (e.g., 94% Match), unlocking direct communication channels.
- **Clear Delineation of Roles (Peer Mentor vs. Meowtor AI Companion):**
  To maintain academic integrity and eliminate ambiguity regarding AI's role in the platform:
  - **Peer Mentor (Gia sư - Pedagogical Authority & Guide):** The human tutor is the sole instructor and educational authority. Mentors exclusively **manage their teaching schedules and availability**, **curate and supply course-grounded study materials** (past exam archives, curated cheat sheets, problem sets), and **architect personalized learning roadmaps** with tailored academic milestones.
  - **Meowtor AI Copilot (Matching Engine, Study Booster & Logistics Assistant):** Powered by Google Gemini, Meowtor **strictly does not replace the human tutor or teach coursework**. It operates as an intelligent platform coordinator and academic "buffer" that supercharges productivity and retention across the entire session lifecycle: **evaluating semantic compatibility match scores (%)**, coordinating conflict-free calendar booking, assisting the student with pre-session Study Briefs, providing a passive in-session formatting dock, and synthesizing post-session notes into **executive summaries, 3-day adaptive study plans, active-recall flashcard decks, and diagnostic review quizzes**.

| Dimension / Responsibility | Peer Mentor (Gia sư - Human Lead) | Meowtor AI Copilot (Matching & Study Buffer) |
| :--- | :--- | :--- |
| **Core Identity** | Verified student tutor, empathetic instructor, and subject expert | Intelligent mascot copilot powered by Google Gemini |
| **Teaching & Pedagogy** | **Directly teaches**, explains difficult concepts, guides problem-solving step-by-step | **Does NOT teach or lecture**; avoids generating direct homework solutions |
| **Discovery & Matching** | Defines explicit Mentee Scope (Can Support vs. Out of Scope) & subjects | **Powers Semantic Compatibility Engine**: Analyzes mentee goals, computes match % (e.g., 94%), highlights schedule/subject overlap on Match Cards |
| **Schedule & Time** | Manages personal availability, sets tutoring hours and limits | Automates conflict-free slot booking, calculates schedule overlap, sends reminders |
| **Curriculum & Materials** | Curates authoritative materials: past exam archives, curated cheat sheets, syllabi | Formats, organizes, and structures materials provided by users into clear notes |
| **Learning Roadmap** | Designs personalized semester roadmaps, identifies student knowledge gaps | Generates a 3-Day Adaptive Study Schedule based on co-authored session notes |
| **Session Workspace** | Co-authors notes, demonstrates proofs, reviews code on Shared Markdown | Operates passively at bottom dock; formats LaTeX/code and tracks milestone tags |
| **Retention & Review** | Evaluates student comprehension, gives qualitative academic feedback | Automatically synthesizes executive summaries, active-recall flashcards, and quizzes |

- **Real-Time Shared Academic Workspace (Collaborative Notes & Interactive Whiteboard):** In place of bandwidth-heavy, invasive video conferencing, Mentora delivers a distraction-free, two-person real-time collaborative workspace uniting intuitive rich-text notes (an academic "Google Docs for 2") with an **integrated collaborative Whiteboard canvas**. Engineered with zero technical barriers, it serves learners of all ages: from secondary and high school students hand-drawing geometric figures, chemistry molecules, and literature mind-maps via stylus/touch, to university mentors sketching architectural diagrams and solving calculus equations live. Both typed text and freehand pen strokes synchronize with sub-100ms latency.
- **Open Universal Learning Ecosystem:** Mentora is designed as an open, inclusive platform welcoming learners across all educational levels—including middle school (THCS), high school (THPT), and university students across all academic faculties (Economics, Humanities, Social Sciences, Law, Medicine, Foreign Languages, and STEM)—as well as independent certificate seekers (IELTS, SAT, national entrance exams).

Mentora is executed as a 5-week Minimum Viable Product (MVP) aimed at deployment prior to midterm examination periods.

### 1.3 Target Users & Operating Environment
Mentora accommodates three primary user roles within its inclusive learning ecosystem:
1. **Learner / Mentee (Broad Multi-Level Spectrum):**
   - *Secondary & High School Students (Cấp 2 & Cấp 3):* Preparing for Grade 10 entrance exams, National High School Graduation (THPT Quốc Gia), university admissions, or standardized language tests (IELTS/TOEIC).
   - *University & College Students (Mọi khối ngành):* Navigating demanding foundational or specialized coursework across Economics, Social Sciences, Law, Medicine, Natural Sciences, and Engineering.
   - *Lifelong & Self-Paced Learners:* Seeking structured peer guidance for career transitions, certifications, or academic upskilling.
2. **Peer Mentor / Tutor (Senior Peers & Subject Achievers):**
   - High-achieving senior students, top-scoring exam alumni, certified language achievers, or passionate peer educators across any academic discipline who wish to build a verified mentorship portfolio, manage their teaching availability, guide mentees through structured roadmaps, and earn peer-tutoring rewards.
3. **Platform Administrator:** System managers responsible for verifying academic credentials, transcripts, and certificates, supervising community standards, managing universal subject and course catalogues, and reviewing platform metrics.

**Operating Environment:**
- **Client Application:** Highly responsive web application engineered with Next.js 16, Tailwind CSS 4, and TypeScript 7, optimized for both desktop viewports (dual-pane note-taking setups) and mobile viewports (browsing, scheduling, and flashcard review) across modern browsers (Chrome, Safari, Firefox, Edge). Designed with an intuitive, friendly WYSIWYG editor requiring zero technical markdown training. Real-time text collaboration is powered by lightweight WebSocket / CRDT synchronization (<100ms sync latency).
- **Backend & Cloud Architecture:** Decoupled FastAPI REST service with edge distribution (Cloudflare CDN & Workers), Supabase PostgreSQL with Row-Level Security, and Cloudflare R2 zero-egress asset storage.

### 1.4 Definitions, Acronyms, and Abbreviations
| Term / Acronym | Definition |
| :--- | :--- |
| **MVP** | Minimum Viable Product — initial functional release delivering core matching and session workflows. |
| **Academic Social Network** | A collaborative platform where users build scholarly profiles, showcase academic credentials, and form peer learning connections. |
| **Peer Mentor (Gia sư)** | A verified human student tutor responsible for managing scheduling, providing authoritative study materials, and guiding the mentee's personalized learning roadmap. |
| **Meowtor AI Companion** | An intelligent academic cat mascot copilot powered by Google Gemini that does not teach, but manages semantic compatibility matching, automated scheduling, and post-session study buffs (diagnostic quizzes, flashcards, and study plans). |
| **Mutual Compatibility Matching** | Two-way discovery mechanism powered by Meowtor's semantic algorithm where direct communication is unlocked when learning goals align with mentor availability and scope. |
| **Shared Markdown Workspace** | A real-time, two-person collaborative text and markdown editing environment (analogous to Google Docs) supporting live LaTeX math, code highlighting, and co-authoring without video distractions. |
| **Active Recall / Flashcards** | Pedagogical method of strengthening memory retention through self-testing, automatically generated by Meowtor from session notes. |
| **RLS** | Row-Level Security — database policies enforcing privacy across user notes, booking records, and direct messages. |

---

## 2. Positioning & Problem Statement
*Author: Tri Le | Review: Hao Lam | Edit: Dat Nguyen*

### 2.1 Business Opportunity & Context
Learners at all academic stages—from secondary (cấp 2) and high-school (cấp 3) students preparing for pivotal entrance examinations, to university students navigating demanding departmental coursework across any discipline (Economics, Law, Humanities, Medicine, Social Sciences, Languages, and STEM)—routinely encounter steep learning curves and academic roadblocks. However, existing options leave learners with polarized choices: either paying exorbitant hourly rates for generic private tutors on commercial marketplaces, or relying passively on generative AI models that output full answers—short-circuiting critical thinking and leading to exam failure. Furthermore, high-achieving students who excel in subjects lack a modern, social medium to showcase their academic credentials, build mentorship portfolios, and connect with learners who match their exact teaching styles across any field of study.

Crucially, existing platforms blur the boundary between human pedagogy and artificial intelligence. Mentora firmly establishes that **human peer mentors own the educational relationship**—guiding roadmaps, managing session schedules, and curating course-specific materials—while **AI functions strictly as an active-learning booster**, generating quizzes and flashcards from co-authored notes to reinforce memory retention without supplanting human instruction. Mentora bridges this divide through an accessible, peer-driven social matching network centered around a focused, real-time shared workspace accessible to learners of any age or background.

### 2.2 Problem Statement
The core challenges addressed by Mentora are synthesized in the formal problem statement below:

| Element | Description |
| :--- | :--- |
| **The problem of** | Learners across diverse academic stages (secondary school, high school, and university across any field of study) struggling with coursework or exam preparation lack an accessible, relatable network to find verified peer mentors who understand their exact curriculum, while existing tools isolate students, enforce bloated video calls, or foster passive reliance on raw AI-generated answers. |
| **Affects** | Secondary, high school, and undergraduate students across all academic disciplines needing empathetic guidance; talented peer mentors seeking to showcase credentials and structure their tutoring; and educators observing high student anxiety and course failure. |
| **The impact of which is** | Heightened academic stress, increased drop and failure rates, superficial "copy-paste" study habits, and missed opportunities for peer-to-peer scholarly collaboration. |
| **A successful solution would be** | Mentora — an open peer-mentorship social network for all educational levels pairing mentors and mentees through mutual compatibility matching, featuring credential portfolios, an intuitive two-person real-time shared Markdown workspace (Google Docs style for any subject), and Meowtor — an AI companion that does not replace teaching but buffs learner retention through automated quizzes and active-recall flashcards. |

### 2.3 Product Position Statement
Mentora differentiates itself by blending peer social networking, intelligent compatibility matching, and active Socratic pedagogy:

| Element | Statement |
| :--- | :--- |
| **For** | Learners of all educational stages (secondary school, high school, and university students across all academic disciplines) |
| **Who** | Need relatable peer mentorship, curriculum guidance, or exam preparation across any subject without expensive commercial fees |
| **The Mentora** | Is an academic mentorship social network and collaborative study platform |
| **That** | Enables mentors to manage availability, curate materials, and direct learning roadmaps; pairs learners via mutual compatibility matching; provides an intuitive two-person real-time Shared Markdown Workspace; and embeds Meowtor AI as a study booster for pre-session briefs and post-session quizzes/flashcards |
| **Unlike** | **Knack Tutoring** (institution-locked B2B contracts restricted to partnered US campuses with no open social networking or integrated AI),<br>**Wyzant** (expensive commercial freelance marketplace disconnected from school curricula and peer culture), and<br>**Quizlet** (unidirectional flashcard repository focused on static rote memorization without live peer mentorship or collaborative workspaces) |
| **Our product** | Combines the professional credibility of an academic portfolio with the intuitive discovery of mutual peer matching, an easy-to-use two-person collaborative Markdown workspace (Google Docs style), and the Meowtor AI companion for automated quiz/flashcard synthesis, accessible at student-friendly or zero-cost tiers. |

### 2.4 Needs & Solutions Matrix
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

---

## 3. Product Features (9 Functional Groups)
*Author: Hao Lam | Review: Tri Le | Edit: Duc Nguyen*

The 9 core functional features work together to guide students from finding a tutor to retaining concepts after every study session:

```mermaid
flowchart TD
    subgraph Discovery ["Phase 1: Discovery & Roadmap Alignment"]
        F1["1. Auth & Domain Gate<br>(Google SSO & Student ID)"] --> F2["2. Course-Grounded Tutor Search<br>(Filter by course code, grades, reviews)"]
        F2 --> F3["3. Interactive Slot Booking<br>(Weekly calendar & conflict-free lock)"]
    end

    subgraph StudyRoom ["Phase 2: Live Collaboration & Socratic Guidance"]
        F3 --> F4["4. Shared Markdown Workspace<br>(Real-time 2-person notes & live LaTeX)"]
        F4 --> F5["5. Meowtor AI Companion<br>(Non-teaching study buffer: briefs & quizzes)"]
    end

    subgraph Retention ["Phase 3: Synthesis, Review & Growth"]
        F4 --> F6["6. Post-Session Synthesis<br>(Automated takeaways & active-recall quiz/flashcards)"]
        F6 --> F7["7. Peer Rating & Reputation<br>(Verified badges & student feedback)"]
        F6 --> F8["8. Study Progress Analytics<br>(Mastered topics & study hours)"]
        F6 --> F9["9. Course Resource Repository<br>(Curated cheatsheets & zero-egress PDF downloads)"]
    end
```

### 3.1 Authentication & Role-Based Access Control
Provides secure single sign-on (SSO) via Google and educational accounts alongside standard credentials. Users receive dedicated dashboards tailored to whether they are interacting as a Student (Mentee), a Peer Mentor (Tutor), or an Administrator, with robust role-based permission gating.

### 3.2 Meowtor-Powered Mentor Discovery & Mutual Compatibility Matching
Enables learners to discover peer mentors through dynamic compatibility cards (Tinder-style matching) and detailed academic profiles (LinkedIn-style showcase). Powered by Meowtor AI's semantic matching engine:
- **Semantic Goal Alignment:** Rather than relying on rigid keyword search, Meowtor analyzes natural language learning objectives (e.g., "struggling with geometric proofs for Grade 10 entrance", "need IELTS Writing Task 2 feedback", "calculus limit theorems") and cross-references them against mentors' explicit Mentoring Focus scopes.
- **Universal Syllabus Filtering:** Learners filter mentors across all academic tiers:
  - *K-12 & High School Subjects:* Toán, Ngữ Văn, Tiếng Anh, Vật Lý, Hóa Học, Sinh Học, Lịch Sử, Địa Lý; specialized prep for Grade 10 entrance exams and National High School Graduation (THPT Quốc Gia).
  - *University Disciplines across All Faculties:* Economics, Business, Law, Medicine, Social Sciences, Humanities, Languages, and Natural Sciences / STEM (e.g., Microeconomics, Calculus, Statistics, General Law, Data Structures).
  - *Standardized Certificates:* IELTS, TOEIC, SAT, HSK, GMAT, and academic writing.
- **Dynamic Compatibility Score Ribbon:** Meowtor computes a transparent percentage match (e.g., 94% Compatibility) based on syllabus needs, schedule overlap, and learning style, providing personalized contextual rationale on each card.
- **Mutual Unlocking:** Mentors showcase verified certificates, letter grades, and peer endorsements; matching unlocks direct communication channels.

### 3.3 Interactive Booking & Smart Calendar Dispatcher
Features an automated scheduling coordinator where mentors define available teaching windows, manage their weekly time commitment, and mentees request matching slots. Eliminates scheduling friction with 1-click booking, conflict-free slot locking via database row locks, automated Shared Markdown Workspace room provisioning, and cross-platform calendar synchronization.

### 3.4 Two-Person Shared Academic Workspace (Collaborative Notes & Whiteboard)
A lightweight, privacy-preserving, and distraction-free virtual workspace designed specifically for two-person academic mentoring (functioning as an intuitive academic "Google Docs + Whiteboard for 2"). Built with zero technical friction so that an 8th-grade student, a high schooler sketching geometry, or a university peer can collaborate effortlessly:
- **Zero-Barrier WYSIWYG & Live Dual-Cursor Co-Authoring:** Real-time character and block synchronization (<100ms sync latency) featuring visible dual-cursor presence with distinct role colors (Mentor vs. Mentee). Formats text naturally with headings, bullet lists, vocabulary tables, and checklists.
- **Integrated Collaborative Whiteboard & Freehand Handwriting:** Provides an embedded infinite canvas supporting stylus and touch input (Apple Pencil, iPad, tablets, or mouse). Allows mentors and mentees to hand-draw geometric figures, plot mathematical functions, sketch electrical circuits, draw organic chemistry molecules, and brainstorm mind-maps in real time. Visual drawing snapshots can be pinned directly into session notes for subsequent review.
- **Universal Academic Expressiveness:** Live rendering tailored for any field of study—from essay brainstorming outlines and foreign language vocabulary pairs, to mathematical notation via LaTeX/KaTeX, scientific chemical equations, and highlighted code snippets when tutoring programming.
- **Roadmap Milestones & Checklists:** Mentors structure session agendas into verifiable milestones, checking off mastered topics dynamically as the mentee progresses.
- **In-line Tagging & Action Prompts:** Participants can tag key definitions, vocabulary items, or tricky formulas with markers (e.g., `#quiz`, `#flashcard`, `#takeaway`) to guide Meowtor's post-session processing without invasive meeting recordings.

### 3.5 Meowtor AI Cat Companion (Core AI: Semantic Matching & Full-Lifecycle Booster)
Mentora's intelligent academic cat mascot copilot powered by Google Gemini. **Meowtor strictly does not teach or lecture**; all pedagogical guidance, syllabus curriculum, and explanations remain solely in the hands of the human peer mentor. Meowtor serves as an intelligent matching engine, productivity coordinator, and active-learning buffer across the full session lifecycle:
- **Pre-Session Semantic Matching & Smart Scheduling:**
  - **Goal-Driven Mutual Compatibility Engine:** Evaluates semantic profile alignment, course syllabi, learning styles, and schedule overlap to calculate a transparent match percentage (e.g., 94% Compatibility) and provide friendly natural-language match reasons.
  - **Automated Conflict-Free Dispatcher:** Reconciles tutor availability with mentee requests, preventing double-booking via 10-minute pessimistic holds and generating calendar invites.
  - **Pre-Session Study Brief Assistant:** Guides mentees in structuring their specific coursework pain points, past-exam problem numbers, and syllabus blockers into an actionable Study Brief for the mentor.
- **In-Session Passive Workspace Dock:**
  - Operates unobtrusively in a bottom dock within the Shared Markdown Workspace, avoiding intrusive audio/video listening.
  - Provides quick-formatting shortcuts for complex LaTeX mathematical formulas and syntax-highlighted code blocks.
  - Captures in-line marker tags placed by users (e.g., `#quiz`, `#flashcard`, `#takeaway`) to seamlessly feed the post-session retention engine.
- **Post-Session Active Recall & Retention:**
  - Converts co-authored notes into an **Executive Concept Summary** distilling key takeaways and mentor remarks.
  - Synthesizes a **3-Day Adaptive Study Plan** that sequences immediate review tasks leading up to course exams.
  - Automatically generates **Active-Recall Flashcards** with spaced-repetition difficulty scoring (Hard, Good, Easy).
  - Produces **Diagnostic Review Quizzes** (3–5 multiple-choice questions) for instant learner self-assessment.
  - Powers the **Koban Coin & Reputation Badges** system, recognizing academic achievement and peer contributions.

### 3.6 Post-Session Synthesis & Adaptive Quiz/Flashcard Generator
Immediately following session wrap-up in the Shared Markdown Workspace, Meowtor converts the collaborative notes into permanent learning assets:
1. **Executive Concept Summary:** Distills raw notes into core concept takeaways, formulas, and tutor recommendations for rapid revision.
2. **3-Day Adaptive Action Plan:** Sequences follow-up review steps (Day 1: Re-derive core formulas; Day 2: Solve practice problem set; Day 3: Self-quiz).
3. **Diagnostic Self-Testing Quiz:** Generates a targeted 3–5 question quiz (multiple-choice or short conceptual diagnostic checks) to assess understanding immediately after study.
4. **Active-Recall Flashcards:** Produces 3–5 digital flashcards with spaced-repetition self-assessment ratings (Hard, Good, Easy) directly scheduled into the learner's personal review queue.

### 3.7 Peer Review, Rating & Reputation Management
Following each completed session, mentees submit multi-dimensional ratings (clarity, patience, punctuality) and qualitative feedback. A transparent reputation engine calculates verified badges (e.g., "Top 5% Mentor in Algorithms") and updates the mentor's public profile portfolio.

### 3.8 Study Progress & Goal Analytics Dashboard
Provides personalized visualization for both students and mentors tracking study hours completed, topics mastered, upcoming sessions, and course confidence scores over time. Tutors track student retention, total teaching hours, and feedback trends.

### 3.9 Resource Repository & Syllabus Notes Management
Enables tutors to curate and upload course-grounded study sheets, cheat sheets, and past-exam walkthroughs tagged by university course week and topic. Students can bookmark, rate, and preview resources directly inside the platform.

---

## 4. Non-Functional Requirements
*Author: Hao Lam | Review: Tri Le | Edit: Dat Nguyen*

```mermaid
flowchart TD
    NFR["Mentora Quality & Architecture Pillars"]

    subgraph Cost ["1. Zero-Cost Student Operation"]
        C1["$0 / month total cost to maintain"]
        C2["Cloudflare Pages + Workers Free Tier"]
        C3["DigitalOcean GitHub Student Pack ($200 credit)"]
        C4["Cloudflare R2 ($0 egress fees on downloads)"]
    end

    subgraph Perf ["2. Speed & Low Latency"]
        P1["Page Load FCP < 1.5s globally via edge CDN"]
        P2["Tutor multi-facet search < 300ms"]
        P3["Real-time markdown sync latency < 100ms"]
        P4["Meowtor AI quiz/flashcard generation < 1.5s"]
    end

    subgraph Sec ["3. Security & Student Privacy"]
        S1["TLS 1.3 encryption on all connections"]
        S2["Zero audio/video surveillance (Text-Driven Workspace)"]
        S3["PostgreSQL Row-Level Security (RLS)"]
        S4["Zero student data fed to public AI training"]
    end

    subgraph Rel ["4. Reliability & Usability"]
        R1["99.5% uptime target across semester"]
        R2["Daily automated database backups"]
        R3["<= 3 clicks from match card to booking"]
        R4["WCAG 2.1 AA accessibility contrast"]
    end

    NFR --> Cost
    NFR --> Perf
    NFR --> Sec
    NFR --> Rel
```

### 4.1 Usability
- Responsive web interface accessible on standard desktop viewports (1440x900, 1920x1080) and mobile devices (Chrome/Safari).
- Booking a mentor requires no more than 3 clicks from discovery match card to booking confirmation.
- Adherence to WCAG 2.1 AA accessibility standards for color contrast, typography readability, and keyboard navigation.

### 4.2 Reliability & Availability
- Target uptime of 99.5% during academic semesters, particularly during midterm and final exam weeks.
- Automated database backups executed daily with point-in-time recovery on Supabase.

### 4.3 Performance
- Web pages and dashboard views achieve First Contentful Paint (FCP) under 1.5 seconds.
- Multi-facet search and compatibility queries return results within 300ms for catalogs of up to 5,000 active listings.
- Real-time Markdown workspace synchronizes characters and cursors between the two users with sub-100ms latency.
- Meowtor AI quiz and flashcard generation streams results within 1.5 seconds of session conclusion.

### 4.4 Security & Privacy
- Text-driven privacy assurance: Sessions operate within a protected collaborative Markdown workspace with zero audio or video surveillance, keeping student interactions private, focused, and free from intrusive recording.
- All network traffic encrypted in transit via TLS 1.3; sensitive credentials and tokens encrypted at rest with AES-256.
- Strict PostgreSQL Row-Level Security (RLS) ensuring students cannot access other students' private session notes, study briefs, or booking records.
- Zero personal student data or session transcripts shared with public third-party model training datasets.

