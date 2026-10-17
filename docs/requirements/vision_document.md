# Vision Document
## Mentora - Match Minds. Make Progress.

**Course:** CSC13002 - Introduction to Software Engineering (24C04)  
**Author:** Tri Le, Hao Lam  
**Review:** Hao Lam  
**Edit:** Duc Nguyen, Dat Nguyen, Duc Van  
**Version:** 1.2
**Date:** 2026-10-16

---

## 1. Introduction
*Author: Tri Le | Review: Hao Lam | Edit: Duc Nguyen*

### 1.1 Purpose
The purpose of this Vision Document is to define the high-level capabilities, user personas, market positioning, and structural boundaries of **Mentora** — a next-generation academic mentorship and peer-learning social network. This document establishes a unified product vision for project stakeholders, the development team, and academic evaluators.

### 1.2 Project Scope & Vision
Mentora reconceptualizes academic tutoring by merging the professional credibility of a talent platform (like LinkedIn) with the intuitive, interest-aligned discovery of a modern matching network (like Tinder):
- **Academic Social Network:** Mentors showcase verified subject mastery, accredited certificates, academic portfolios, and explicit "Mentee Scopes" for grades 10-12 or university courses. Mentees publish learning goals, syllabus pain points, and preferred study paces.
- **Mutual Compatibility Matching:** Instead of navigating sterile, one-way tutor directories, students and mentors discover each other through compatibility cards based on school level, subject or university course, mutual schedule availability, and learning styles. Matching unlocks direct communication channels.
- **Privacy-First Human Sessions & Meowtor AI:** Mentora adopts a human-centric, privacy-first architecture that strictly avoids invasive and costly in-meeting speech-to-text audio monitoring. Mentors and mentees interact freely in private 1-on-1 virtual sessions (via integrated Google Meet or Zoom). Meanwhile, **Meowtor** — Mentora's intelligent academic cat mascot copilot powered by Google Gemini — works seamlessly before and after sessions: performing semantic profile matching, automated conflict-free calendar dispatching, drafting pre-session study briefs, and synthesizing post-session notes into personalized study plans and active-recall flashcards.
- **Open Learning Ecosystem:** Mentora serves upper-secondary students in grades 10-12 and university students across schools and institutions, supporting both school subjects and university course syllabi.

Mentora is executed as a 5-week Minimum Viable Product (MVP) aimed at a pilot with grades 10-12 and university students before examination periods.

### 1.3 Target Users & Operating Environment
Mentora accommodates three primary user roles within its social-learning ecosystem:
1. **Student / Mentee:** Students in grades 10-12 and university students seeking personalized peer guidance, exam preparation, and study materials matched to their subject or course.
2. **Peer Mentor / Tutor:** High-achieving upper-secondary or university students and other qualified peer educators who showcase credentials, define the school levels and subjects they teach, and build a mentorship portfolio.
3. **Platform Administrator:** System managers responsible for verifying academic credentials and certificates, supervising community standards, managing global course catalogues, and reviewing platform metrics.

**Operating Environment:**
- **Client Application:** Highly responsive web application engineered with Next.js 16, Tailwind CSS 4, and TypeScript 7, optimized for both desktop viewports (laptop study setups) and mobile viewports (on-the-go browsing and scheduling) across modern browsers (Chrome, Safari, Firefox, Edge).
- **Backend & Cloud Architecture:** Decoupled FastAPI REST service with edge distribution (Cloudflare CDN & Workers), Supabase PostgreSQL with Row-Level Security, and Cloudflare R2 zero-egress asset storage.

### 1.4 Definitions, Acronyms, and Abbreviations
| Term / Acronym | Definition |
| :--- | :--- |
| **MVP** | Minimum Viable Product — initial functional release delivering core matching and session workflows. |
| **Academic Social Network** | A collaborative platform where grades 10-12 and university learners build scholarly profiles, showcase academic credentials, and form peer learning connections. |
| **Meowtor AI Companion** | An intelligent academic cat mascot copilot powered by Google Gemini that manages pre-session compatibility matching, automated scheduling, and post-session study plan synthesis without intrusive in-meeting audio interception. |
| **Mutual Matching** | Two-way discovery mechanism where connection and direct communication are unlocked when learning goals align with mentor availability and scope. |
| **Active Recall / Flashcards** | Pedagogical method of strengthening memory retention through self-testing, automatically generated from session notes. |
| **RLS** | Row-Level Security — database policies enforcing privacy across user notes, booking records, and direct messages. |

---

## 2. Positioning & Problem Statement
*Author: Tri Le | Review: Hao Lam | Edit: Dat Nguyen*

### 2.1 Business Opportunity & Context
Students in grades 10-12 and at university encounter steep learning curves in school subjects and university coursework. Existing options can leave them choosing between expensive generic tutoring and AI tools that give complete answers without building understanding. Students who excel in these subjects also need a way to show their credentials, build mentorship portfolios, and connect with learners who match their teaching styles. Mentora addresses these needs through an accessible peer-learning network with inquiry-focused AI assistance.

### 2.2 Problem Statement
The core challenges addressed by Mentora are synthesized in the formal problem statement below:

| Element | Description |
| :--- | :--- |
| **The problem of** | Students in grades 10-12 and at university lack an accessible way to find verified peer mentors who understand their school subject or course syllabus, while existing tools can encourage passive reliance on finished AI answers. |
| **Affects** | Upper-secondary and university learners needing relevant guidance, peer mentors seeking to showcase credentials, and educators concerned about learning outcomes. |
| **The impact of which is** | Heightened academic stress, increased drop and failure rates, superficial "copy-paste" study habits, and missed opportunities for peer-to-peer scholarly collaboration. |
| **A successful solution would be** | Mentora — an open academic mentorship social network pairing mentors and mentees through mutual compatibility matching, featuring LinkedIn-style credential profiles, private collaborative study spaces, and Meowtor — an intelligent cat mascot copilot managing pre-session matching, smart scheduling, and post-session synthesis. |

### 2.3 Product Position Statement
Mentora differentiates itself by blending peer social networking, intelligent compatibility matching, and active Socratic pedagogy:

| Element | Statement |
| :--- | :--- |
| **For** | Students in grades 10-12 and university students across schools and institutions |
| **Who** | Need relatable peer mentorship, subject or course guidance, and a way to showcase academic competencies |
| **The Mentora** | Is an academic mentorship social network and collaborative study platform |
| **That** | Enables mentors to showcase credentials and define mentee scopes, pairs learners via mutual compatibility matching, provides integrated chat and study rooms, and embeds the Meowtor AI companion for pre-session coordination and post-session study synthesis |
| **Unlike** | **Knack Tutoring** (institution-locked B2B contracts restricted to partnered US campuses with no open social networking or integrated AI),<br>**Wyzant** (expensive commercial freelance marketplace disconnected from university course syllabi and peer culture), and<br>**Quizlet** (unidirectional flashcard repository focused on static rote memorization without live peer mentorship) |
| **Our product** | Combines the professional credibility of an academic portfolio with the intuitive discovery of mutual peer matching and the Meowtor AI cat companion for seamless scheduling and post-session study planning, accessible at student-friendly or zero-cost tiers. |

---

## 3. Product Features (9 Functional Groups)
*Author: Hao Lam | Review: Tri Le | Edit: Duc Nguyen*

The 9 core functional features work together to guide students from finding a tutor to retaining concepts after every study session:

```mermaid
flowchart TD
    subgraph Discovery ["Phase 1: Discovery & Booking"]
        F1["1. Auth & Role Access<br>(Google SSO & school level)"] --> F2["2. Subject & Course Tutor Search<br>(Filter by level, subject, reviews)"]
        F2 --> F3["3. Interactive Slot Booking<br>(Weekly calendar & conflict-free lock)"]
    end

    subgraph StudyRoom ["Phase 2: Live Collaboration & AI Guidance"]
        F3 --> F4["4. Live Virtual Study Room<br>(Google Meet link & shared markdown notepad)"]
        F4 --> F5["5. Meowtor AI Cat Companion<br>(Pre-session match & post-session study plan)"]
    end

    subgraph Retention ["Phase 3: Synthesis, Review & Growth"]
        F4 --> F6["6. Post-Session Synthesis<br>(Automated notes & 3-5 flashcards)"]
        F6 --> F7["7. Peer Rating & Reputation<br>(Verified badges & student feedback)"]
        F6 --> F8["8. Study Progress Analytics<br>(Mastered topics & study hours)"]
        F6 --> F9["9. Course Resource Repository<br>(Curated cheatsheets & zero-egress PDF downloads)"]
    end
```

### 3.1 Authentication & Role-Based Access Control
Provides secure sign-in via personal or school-issued Google accounts without a university email restriction. Users select their role and school level during onboarding and receive dashboards for Student (Mentee), Peer Mentor (Tutor), or Administrator, with role-based permissions.

### 3.2 Mentor Discovery & Mutual Compatibility Matching
Enables students to discover peer mentors through dynamic compatibility cards (Tinder-style matching) and detailed academic profiles (LinkedIn-style showcase). Students filter mentors by school level, grades 10-12 subjects (e.g., Grade 12 Math or Grade 10 Physics) or university course codes (e.g., Data Structures), verified credentials, mentor teaching scope, and peer endorsements. Meowtor calculates a match percentage based on syllabus needs, schedule overlap, and learning style.

### 3.3 Interactive Booking & Smart Calendar Dispatcher
Features an automated scheduling coordinator where Meowtor reconciles mentor availability with mentee requests to eliminate scheduling friction. Mentees can book 30-minute or 60-minute sessions with 1-click confirmation, conflict-free locking, automated Google Meet link creation, and cross-platform calendar synchronization.

### 3.4 Private Study Room & Collaborative Workspace
A lightweight, privacy-first virtual study workspace integrating direct 1-on-1 video interaction (Google Meet or Zoom) alongside a shared markdown notepad and code scratchpad. Mentora deliberately avoids intrusive in-meeting audio listening or speech-to-text recording, ensuring complete conversational privacy for participants while keeping operating costs at zero.

### 3.5 Meowtor AI Cat Companion (Core AI Feature)
Mentora's intelligent academic cat mascot copilot powered by Google Gemini. Meowtor drives value before and after sessions without intrusive in-call surveillance:
- **Pre-Session:** Evaluates semantic profile compatibility, assists mentees in drafting structured "Study Briefs" to send to mentors, and resolves scheduling conflicts.
- **Post-Session:** Processes wrap-up session notes and code snippets to generate structured executive summaries, active-recall flashcard decks, and personalized multi-day adaptive study plans for the mentee.

### 3.6 Post-Session Synthesis & Adaptive Study Planner
Immediately following session wrap-up, Meowtor transforms the collaborative notes into a permanent learning asset. The platform automatically generates: (1) core concept takeaways, (2) a personalized 3-day action study schedule with target milestones, and (3) 3–5 spaced-repetition flashcards for active recall.

### 3.7 Peer Review, Rating & Reputation Management
Following each completed session, mentees submit multi-dimensional ratings (clarity, patience, punctuality) and qualitative feedback. A transparent reputation engine calculates verified badges (e.g., "Top 5% Mentor in Algorithms") and updates the mentor's public profile portfolio.

### 3.8 Study Progress & Goal Analytics Dashboard
Provides personalized visualization for both students and mentors tracking study hours completed, topics mastered, upcoming sessions, and course confidence scores over time. Tutors track student retention, total teaching hours, and feedback trends.

### 3.9 Resource Repository & Syllabus Notes Management
Enables tutors to upload curated study sheets, cheat sheets, and past-exam walkthroughs tagged by grade and subject or university course and topic. Students can bookmark, rate, and preview resources directly inside the platform.

---

## 4. Non-Functional Requirements
*Author: Hao Lam | Review: Tri Le | Edit: Dat Nguyen*

```mermaid
flowchart TD
    NFR["Mentora Quality & Architecture Pillars"]

    subgraph Cost ["1. Zero-Cost Student Operation"]
        direction TB
        C1["$0 / month total cost to maintain"]
        C2["Cloudflare Pages + Workers Free Tier"]
        C3["DigitalOcean GitHub Student Pack ($200 credit)"]
        C4["Cloudflare R2 ($0 egress fees on downloads)"]
    end

    subgraph Perf ["2. Speed & Low Latency"]
        direction TB
        P1["Page Load FCP < 1.5s globally via edge CDN"]
        P2["Tutor multi-facet search < 300ms"]
        P3["Meowtor AI response streaming < 800ms"]
    end

    subgraph Sec ["3. Security & Student Privacy"]
        direction TB
        S1["TLS 1.3 encryption on all connections"]
        S2["Zero in-meeting audio or video surveillance"]
        S3["PostgreSQL Row-Level Security (RLS)"]
        S4["Zero student data fed to public AI training"]
    end

    subgraph Rel ["4. Reliability & Usability"]
        direction TB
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
- Meowtor AI responses and generated study plans begin streaming within 800ms of user submission.

### 4.4 Security & Privacy
- Zero in-meeting audio or video surveillance: 1-on-1 virtual sessions remain private between mentor and mentee without speech-to-text recording.
- All network traffic encrypted in transit via TLS 1.3; sensitive credentials and tokens encrypted at rest with AES-256.
- Strict PostgreSQL Row-Level Security (RLS) ensuring students cannot access other students' private session notes, study briefs, or booking records.
- Zero personal student data or session transcripts shared with public third-party model training datasets.
