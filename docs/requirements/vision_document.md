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

<!-- Tri Le to complete Section 1 -->

---

## 2. Positioning & Problem Statement
*Author: Tri Le | Review: Hao Lam | Edit: Dat Nguyen*

<!-- Tri Le to complete Section 2 -->

---

## 3. Product Features (9 Functional Groups)
*Author: Hao Lam | Review: Tri Le | Edit: Duc Nguyen*

The 9 core functional features work together to guide students from finding a tutor to retaining concepts after every study session:

```mermaid
flowchart TD
    subgraph Discovery ["Phase 1: Discovery & Booking"]
        F1["1. Auth & Domain Gate<br>(@clc.fitus.edu.vn SSO)"] --> F2["2. Course-Grounded Tutor Search<br>(Filter by course code, grades, reviews)"]
        F2 --> F3["3. Interactive Slot Booking<br>(Weekly calendar & conflict-free lock)"]
    end

    subgraph StudyRoom ["Phase 2: Live Collaboration & AI Guidance"]
        F3 --> F4["4. Live Virtual Study Room<br>(Google Meet link & shared markdown notepad)"]
        F4 --> F5["5. Socratic AI Study Companion<br>(Prompt Guard: questions instead of direct answers)"]
    end

    subgraph Retention ["Phase 3: Synthesis, Review & Growth"]
        F4 --> F6["6. Post-Session Synthesis<br>(Automated notes & 3-5 flashcards)"]
        F6 --> F7["7. Peer Rating & Reputation<br>(Verified badges & student feedback)"]
        F6 --> F8["8. Study Progress Analytics<br>(Mastered topics & study hours)"]
        F6 --> F9["9. Course Resource Repository<br>(Curated cheatsheets & zero-egress PDF downloads)"]
    end
```

### 3.1 Authentication & Role-Based Access Control
Provides secure single sign-on (SSO) via university Google accounts (`@clc.fitus.edu.vn`) and standard credentials. Users receive dedicated dashboards depending on whether they are logged in as a Student, a Tutor, or an Administrator.

### 3.2 Tutor Discovery & Course-Grounded Filtering
Allows students to browse verified peer tutors filtered by university course codes (e.g. `CSC13002`, `CSC10003`), verified course letter grades, hourly rates, availability, and student ratings. Detailed tutor profiles highlight course transcripts, badges, bio, and student reviews.

### 3.3 Interactive Booking & Calendar Synchronization
Provides an interactive weekly calendar grid where students can book 30-minute or 60-minute tutoring slots directly against the tutor's real-time availability. Both parties receive automated calendar invites, notifications, and cancellation workflows with automated time-zone handling.

### 3.4 Live Virtual Study Room & Collaborative Workspace
A lightweight browser-based study room featuring integrated video/audio links (Google Meet), a synchronized markdown notepad, shared code snippet scratchpads, and a session timer. It eliminates the need to switch back and forth between external video calls and messy note apps.

### 3.5 Mentora Socratic AI Study Companion (Core AI Feature)
An intelligent interactive tutor assistant powered by Google Gemini that strictly adheres to the Socratic pedagogy method. Rather than spoon-feeding direct answers to coding or homework questions, the assistant breaks down problems into leading questions, checks conceptual understanding, and guides the student to arrive at the solution independently.

### 3.6 Post-Session Automated Synthesis & Flashcards
At the conclusion of a tutoring session, Mentora automatically parses the session notes and chat transcript to generate a bulleted summary, key takeaways, and 3-5 active-recall flashcards for long-term retention.

### 3.7 Peer Review, Rating & Reputation Management
Following each completed session, mentees submit multi-dimensional ratings (clarity, patience, punctuality) and written qualitative feedback. A transparent reputation engine calculates verified badges (e.g., "Top 5% Tutor in Algorithms") and prevents score manipulation.

### 3.8 Study Progress & Goal Analytics Dashboard
Provides personalized visualization for both students and tutors tracking study hours completed, topics mastered, upcoming sessions, and course confidence scores over time. Tutors track student retention, total teaching hours, and feedback trends.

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
        P3["AI token streaming begins in < 800ms"]
    end

    subgraph Sec ["3. Security & Student Privacy"]
        S1["TLS 1.3 encryption on all connections"]
        S2["University domain lock (@clc.fitus.edu.vn)"]
        S3["PostgreSQL Row-Level Security (RLS)"]
        S4["Zero student data fed to public AI training"]
    end

    subgraph Rel ["4. Reliability & Usability"]
        R1["99.5% uptime target across semester"]
        R2["Daily automated database backups"]
        R3["<= 3 clicks from search to confirmed booking"]
        R4["WCAG 2.1 AA accessibility contrast"]
    end

    NFR --> Cost
    NFR --> Perf
    NFR --> Sec
    NFR --> Rel
```

### 4.1 Usability
- Responsive web interface accessible on standard desktop viewports (1440x900, 1920x1080) and mobile devices (Chrome/Safari).
- Booking a tutor requires no more than 3 clicks from search results to booking confirmation.
- Adherence to WCAG 2.1 AA accessibility standards for color contrast and font readability.

### 4.2 Reliability & Availability
- Target uptime of 99.5% during academic semesters, particularly during midterm and final exam weeks.
- Automated database backups executed daily with point-in-time recovery on Supabase.

### 4.3 Performance
- Web pages and dashboard views achieve First Contentful Paint (FCP) under 1.5 seconds.
- Tutor search and multi-facet filtering queries return results within 300ms for catalogs of up to 5,000 active listings.
- Socratic AI responses begin streaming within 800ms of user submission.

### 4.4 Security & Privacy
- All traffic encrypted in transit via TLS 1.3; sensitive credentials and tokens encrypted at rest with AES-256.
- Strict PostgreSQL Row-Level Security (RLS) ensuring students cannot access other students' private session notes or booking records.
- Zero personal student data or session transcripts shared with public third-party model training datasets.
