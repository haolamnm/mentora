# Vision Document
## Mentora - Peer Tutoring & Collaborative Study Platform

**Course:** CSC13002 - Introduction to Software Engineering (24C04)  
**Author:** Tri Le, Hao Lam  
**Review:** Hao Lam  
**Edit:** Duc Nguyen, Dat Nguyen, Duc Van  
**Version:** 1.1  
**Date:** 2026-10-14  

---

## 1. Introduction
*Author: Tri Le | Review: Hao Lam | Edit: Duc Nguyen*

### 1.1 Purpose
The purpose of this Vision Document is to define the high-level capabilities, user personas, market positioning, and structural boundaries of **Mentora** — a next-generation academic mentorship and peer-learning social network. This document establishes a unified product vision for project stakeholders, the development team, and academic evaluators.

### 1.2 Project Scope & Vision
Mentora reconceptualizes academic tutoring by merging the professional credibility of a talent platform (like LinkedIn) with the intuitive, interest-aligned discovery of a modern matching network (like Tinder):
- **Academic Social Network:** Mentors showcase verified subject mastery, accredited certificates, academic portfolios, and explicit "Mentee Scopes" (e.g., target course levels, specific exam prep, or struggling freshman guidance). Mentees publish learning goals, syllabus pain points, and preferred study paces.
- **Mutual Compatibility Matching:** Instead of navigating sterile, one-way tutor directories, students and mentors discover each other through compatibility cards based on course codes, subject goals, mutual schedule availability, and learning styles. Matching unlocks direct communication channels.
- **Privacy-First Human Sessions & Meowtor AI:** Mentora adopts a human-centric, privacy-first architecture that strictly avoids invasive and costly in-meeting speech-to-text audio monitoring. Mentors and mentees interact freely in private 1-on-1 virtual sessions (via integrated Google Meet or Zoom). Meanwhile, **Meowtor** — Mentora's intelligent academic cat mascot copilot powered by Google Gemini — works seamlessly before and after sessions: performing semantic profile matching, automated conflict-free calendar dispatching, drafting pre-session study briefs, and synthesizing post-session notes into personalized study plans and active-recall flashcards.
- **Open Campus Ecosystem:** Mentora is designed as an open platform accessible to university students and collegiate learners broadly across diverse institutions, supporting decentralized course syllabi and subject areas.

Mentora is executed as a 5-week Minimum Viable Product (MVP) aimed at campus deployment prior to midterm examination periods.

### 1.3 Target Users & Operating Environment
Mentora accommodates three primary user roles within its social-learning ecosystem:
1. **Student / Mentee:** Undergraduate students across disciplines seeking personalized, empathetic peer guidance, targeted exam preparation, and customized study materials.
2. **Peer Mentor / Tutor:** High-achieving senior students, verified high-scorers, or passionate peer educators wishing to build an accredited academic portfolio, showcase credentials, define their mentorship scope, and earn peer-tutoring rewards.
3. **Platform Administrator:** System managers responsible for verifying academic credentials and certificates, supervising community standards, managing global course catalogues, and reviewing platform metrics.

**Operating Environment:**
- **Client Application:** Highly responsive web application engineered with Next.js 16, Tailwind CSS 4, and TypeScript 7, optimized for both desktop viewports (laptop study setups) and mobile viewports (on-the-go browsing and scheduling) across modern browsers (Chrome, Safari, Firefox, Edge).
- **Backend & Cloud Architecture:** Decoupled FastAPI REST service with edge distribution (Cloudflare CDN & Workers), Supabase PostgreSQL with Row-Level Security, and Cloudflare R2 zero-egress asset storage.

### 1.4 Definitions, Acronyms, and Abbreviations
| Term / Acronym | Definition |
| :--- | :--- |
| **MVP** | Minimum Viable Product — initial functional release delivering core matching and session workflows. |
| **Academic Social Network** | A collaborative platform where users build scholarly profiles, showcase academic credentials, and form peer learning connections. |
| **Meowtor AI Companion** | An intelligent academic cat mascot copilot powered by Google Gemini that manages pre-session compatibility matching, automated scheduling, and post-session study plan synthesis without intrusive in-meeting audio interception. |
| **Mutual Matching** | Two-way discovery mechanism where connection and direct communication are unlocked when learning goals align with mentor availability and scope. |
| **Active Recall / Flashcards** | Pedagogical method of strengthening memory retention through self-testing, automatically generated from session notes. |
| **RLS** | Row-Level Security — database policies enforcing privacy across user notes, booking records, and direct messages. |

---

## 2. Positioning & Problem Statement
*Author: Tri Le | Review: Hao Lam | Edit: Dat Nguyen*

### 2.1 Business Opportunity & Context
Higher education students routinely encounter steep learning curves in technical and quantitative coursework. However, existing options leave students with polarized choices: either paying exorbitant hourly rates for generic private tutors on commercial sites, or relying passively on generative AI models that output full answers—short-circuiting critical thinking and leading to exam failure. Furthermore, university students who excel in courses lack a modern, social medium to showcase their academic credentials, build mentorship portfolios, and connect with peers who match their exact teaching styles. Mentora bridges this divide by delivering an accessible, peer-driven social matching network elevated by inquiry-focused AI assistance.

### 2.2 Problem Statement
The core challenges addressed by Mentora are synthesized in the formal problem statement below:

| Element | Description |
| :--- | :--- |
| **The problem of** | University students struggling with demanding coursework lack an accessible, relatable network to find verified peer mentors who understand their exact syllabus, while existing learning tools isolate students or foster passive reliance on raw AI-generated answers. |
| **Affects** | Undergraduate students needing empathetic course guidance, talented peer mentors seeking to showcase credentials and monetize expertise, and educators observing high course attrition. |
| **The impact of which is** | Heightened academic stress, increased drop and failure rates, superficial "copy-paste" study habits, and missed opportunities for peer-to-peer scholarly collaboration. |
| **A successful solution would be** | Mentora — an open academic mentorship social network pairing mentors and mentees through mutual compatibility matching, featuring LinkedIn-style credential profiles, private collaborative study spaces, and Meowtor — an intelligent cat mascot copilot managing pre-session matching, smart scheduling, and post-session synthesis. |

### 2.3 Product Position Statement
Mentora differentiates itself by blending peer social networking, intelligent compatibility matching, and active Socratic pedagogy:

| Element | Statement |
| :--- | :--- |
| **For** | University students and collegiate learners across diverse institutions |
| **Who** | Need relatable peer mentorship, targeted course guidance, and an engaging platform to showcase academic competencies |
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
        F1["1. Auth & Domain Gate<br>(Google SSO & Student ID)"] --> F2["2. Course-Grounded Tutor Search<br>(Filter by course code, grades, reviews)"]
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
Provides secure single sign-on (SSO) via Google and educational accounts alongside standard credentials. Users receive dedicated dashboards tailored to whether they are interacting as a Student (Mentee), a Peer Mentor (Tutor), or an Administrator, with robust role-based permission gating.

### 3.2 Mentor Discovery & Mutual Compatibility Matching
Enables students to discover peer mentors through dynamic compatibility cards (Tinder-style matching) and detailed academic profiles (LinkedIn-style showcase). Students filter mentors by subject and course codes across institutions (e.g., Data Structures, Calculus, Software Architecture), verified certificates, letter grades, mentor teaching scope, and peer endorsements. Meowtor calculates a match percentage based on syllabus needs, schedule overlap, and learning style.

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
Enables tutors to upload curated study sheets, cheat sheets, and past-exam walkthroughs tagged by university course week and topic. Students can bookmark, rate, and preview resources directly inside the platform.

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
        P3["Meowtor AI response streaming < 800ms"]
    end

    subgraph Sec ["3. Security & Student Privacy"]
        S1["TLS 1.3 encryption on all connections"]
        S2["Zero in-meeting audio or video surveillance"]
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
- Meowtor AI responses and generated study plans begin streaming within 800ms of user submission.

### 4.4 Security & Privacy
- Zero in-meeting audio or video surveillance: 1-on-1 virtual sessions remain private between mentor and mentee without speech-to-text recording.
- All network traffic encrypted in transit via TLS 1.3; sensitive credentials and tokens encrypted at rest with AES-256.
- Strict PostgreSQL Row-Level Security (RLS) ensuring students cannot access other students' private session notes, study briefs, or booking records.
- Zero personal student data or session transcripts shared with public third-party model training datasets.
