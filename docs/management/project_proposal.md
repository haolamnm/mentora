# Mentora - Project Proposal
## Peer Tutoring and Study Management Web App

**Course:** CSC13002 - Introduction to Software Engineering (24C04)  
**Group:** Group 09 - Mentora  
**Author:** Tri Le, Hao Lam  
**Review:** Hao Lam  
**Edit:** Duc Nguyen, Dat Nguyen, Duc Van  
**Version:** 1.2  
**Date:** 2026-10-17  

---

## 1. Introduction
*Author: Tri Le | Review: Hao Lam | Edit: Duc Nguyen*

### 1.1 Project Idea and Value
Mentora is an academic peer mentorship and collaborative study web application connecting learners across all educational tiers — secondary school, high school, and university undergraduates across all faculties (Economics, Law, Medicine, Social Sciences, STEM) as well as standardized test prep (IELTS, TOEIC, SAT) — with verified peer mentors who have mastered the exact same courses.

Many students struggle with rigorous coursework, complex problem sets, and upcoming exam deadlines. Commercial tutoring services are often prohibitively expensive and lack course-specific grounding, while generic video calling tools create screen fatigue and coordination friction.

Mentora resolves these challenges through a three-pillar approach:
1. **Curriculum-Grounded Peer Matching:** Pairs learners with high-achieving peers who passed the exact same curriculum with top grades, providing affordable and contextual academic support.
2. **Meowtor AI Companion (Learning Booster, Non-Teaching):** Mentora's intelligent cat mascot copilot computes semantic compatibility matches, crafts pre-session diagnostic study briefs, and transforms collaborative notes into spaced-repetition flashcards and diagnostic quizzes. Meowtor strictly does not lecture or solve homework.
3. **Two-Person Shared Academic Workspace:** Replaces generic video calls with a lightweight, real-time shared workspace combining zero-barrier WYSIWYG note-taking and an interactive whiteboard for freehand diagramming, math proofs, and formula derivations.

### 1.2 User Flow
The learning workflow consists of four streamlined steps:

```mermaid
flowchart LR
    A["1. Match<br>Discover mentors via<br>Meowtor % compatibility"] --> B["2. Book<br>Pick time slot & answer<br>quick AI study brief"]
    B --> C["3. Study<br>Two-person shared workspace<br>& live whiteboard"]
    C --> D["4. Review<br>Practice AI flashcards &<br>track mentor deadlines"]
```

---

## 2. Target Users and Environments
*Author: Duc Nguyen | Review: Hao Lam | Edit: Dat Nguyen*

### 2.1 User Roles
Mentora supports three distinct user roles:

1. **Student (Learner):** Secondary, high school, or university students needing help with specific course topics. Students search for mentors via compatibility cards, complete quick diagnostic intake briefs, book sessions, collaborate in real-time note-taking and whiteboard sketching, and review spaced-repetition flashcards.
2. **Peer Mentor (Tutor):** High-achieving peers with verified academic credentials. Mentors maintain teaching availability, review diagnostic briefs prior to sessions, lead academic explanations, assign homework milestones, and manage the student's study timeline and deadlines.
3. **Administrator (Verifier):** Platform staff who verify mentor transcripts and certificates, curate approved course catalogs, review user reports, and maintain community safety.

### 2.2 Roles: Human Peer Mentor vs. Meowtor AI Companion
Following direct consultation and feedback from Teaching Assistant Mai Anh Tuan, Mentora establishes a strict separation of responsibilities between human mentors and AI capabilities:

| Role Area | Human Peer Mentor (Pedagogical Authority) | Meowtor AI Companion (Learning Booster) |
| :--- | :--- | :--- |
| **Main Purpose** | Guides, teaches, explains difficult concepts, and motivates | Computes match compatibility, drafts briefs, and creates practice cards |
| **Authority & Experience** | Has real experience mastering and passing the course | Processes text, structures summaries, and identifies topic gaps |
| **Time & Deadlines** | **Manages student deadlines, milestones, and study schedule** | Has no management role; cannot alter dates or track calendar deadlines |
| **Problem Solving** | Guides conceptual problem-solving step by step | Socratic hints only; **strictly never solves homework or exam questions** |
| **Curated Materials** | Selects, uploads, and explains past exams and cheat sheets | Formats notes and generates quizzes based strictly on tutor-approved notes |
| **Relationship** | Holds the student accountable and builds mentorship trust | An unobtrusive software booster supporting study retention |

The human mentor is the sole teacher and progress manager. The AI tool acts exclusively as a time-saving buffer for intake preparation and post-session retention.

### 2.3 Operating Environments
Mentora is engineered as a responsive web application operating on modern devices without installation:
- **Client Web Application:** Built with Next.js 16 (App Router), React 19, and Tailwind CSS 4. Optimized for responsive operation across laptops, desktops, tablets (iPad/stylus for whiteboard), and smartphones.
- **Backend & Database:** Powered by Python FastAPI 0.143 REST services and PostgreSQL 16 with Row-Level Security (RLS) ensuring strict isolation of private notes and user records.

---

## 3. Key Features (10 Functional Groups)
*Author: Hao Lam | Review: Tri Le | Edit: Duc Van*

Mentora contains 10 functional groups covering the full academic mentorship lifecycle:

### 3.1 Account Registration and Role Setup
Users register and authenticate via Google SSO or academic credentials. During onboarding, users select their role (Student or Mentor) and academic level (Secondary, High School, University). The platform provisions role-specific dashboards and navigation permissions.

### 3.2 Meowtor-Powered Mentor Discovery and Semantic Matching
Learners discover mentors through goal-driven compatibility cards (Tinder-style matching) alongside comprehensive academic profiles (LinkedIn-style showcase). Meowtor's semantic engine evaluates course syllabi, natural language learning goals, and schedule overlap to display a transparent compatibility percentage (e.g., 94% Compatibility) with contextual match rationale.

### 3.3 Session Booking and Smart Schedule Coordinator
Mentees view a mentor's open calendar and book 30-minute or 60-minute time slots with 1 click. Database row locks prevent double-booking with 10-minute temporary holds, automatically provisioning the dedicated Two-Person Shared Academic Workspace and synchronizing calendar schedules.

### 3.4 Two-Person Shared Academic Workspace (WYSIWYG Notes & Interactive Whiteboard)
During sessions, mentor and mentee collaborate within an in-browser workspace designed specifically for two users, eliminating video conferencing friction:
- **Zero-Barrier WYSIWYG Editor:** Real-time dual-cursor character co-authoring (<100ms sync latency) supporting rich formatting, checklists, LaTeX math equations (KaTeX), and code blocks.
- **Interactive Stylus Whiteboard:** An embedded infinite canvas supporting stylus and touch input (Apple Pencil, tablets, mouse) for sketching geometric proofs, chemical structures, circuit diagrams, and brainstorm mind-maps in real time.

### 3.5 Pre-Session Diagnostic Study Brief (Meowtor AI Feature 1)
When booking a session, Meowtor asks the mentee 2–3 targeted diagnostic questions about their specific topic pain points (e.g., distinguishing base cases vs. call stacks in recursion). This structures an instant Study Brief for the mentor, eliminating manual back-and-forth messaging.

### 3.6 Post-Session Concept Synthesis
Upon session conclusion, Meowtor converts raw collaborative notes into an executive concept summary highlighting key formulas, definitions, and mentor recommendations for fast exam revision.

### 3.7 Practice Quiz and Active-Recall Flashcard Generator (Meowtor AI Feature 2)
Meowtor transforms session takeaways into 3–5 diagnostic self-assessment quiz questions and spaced-repetition flashcards (Hard, Good, Easy ratings). These are automatically added to the student's personal revision queue for spaced exam prep.

### 3.8 Ratings, Reputation Badges & Koban Rewards
Mentees submit multi-dimensional ratings (clarity, patience, punctuality) following each session. Mentors earn verified competence badges (e.g., "Top 5% Mentor in Algorithms") and Koban reputation points recognizing peer contributions.

### 3.9 Course Resource Repository
Mentors curate and share course-grounded study sheets, cheat sheets, and past-exam walkthroughs tagged by course code and topic. Students can bookmark, preview, and download resources with zero egress fees.

### 3.10 Admin Verification and Content Moderation
Platform administrators verify mentor transcript submissions, manage course taxonomies, audit reported content, and enforce academic integrity standards within 24 hours.

---

## 4. AI Features and Ethical Boundaries
*Author: Hao Lam | Review: Tri Le | Edit: Dat Nguyen*

### 4.1 Meowtor AI Architecture (Google Gemini Flash)
Mentora integrates Google Gemini Flash to deliver practical Generative AI capabilities that enhance active recall without substituting for human mentorship:

```mermaid
flowchart TD
    subgraph Intake ["Pre-Session Matching & Intake"]
        I1["Student defines course & goal"] --> I2["Meowtor computes % compatibility"]
        I2 --> I3["Diagnostic brief generated for mentor"]
    end

    subgraph Review ["Post-Session Review & Retention"]
        R1["Shared workspace notes"] --> R2["Meowtor synthesizes key takeaways"]
        R2 --> R3["Generates diagnostic quizzes & flashcards"]
        R3 --> R4["Student practices for exams"]
    end
```

1. **Pre-Session Compatibility & Diagnostic Intake:** Evaluates syllabus overlap and asks 2–3 diagnostic questions to formulate an actionable brief for the tutor.
2. **Session Notes Distillation:** Parses rough dual-cursor notes into an organized, readable summary of core principles.
3. **Active-Recall Quiz & Flashcards:** Builds interactive self-test questions directly grounded in the mentor's session content for spaced self-testing.

### 4.2 Prohibited AI Scope and Rules
To safeguard academic integrity, privacy, and budget efficiency, Mentora strictly prohibits:
- **No Direct Answers to Homework or Exams:** Meowtor is barred from generating complete homework assignments, essays, or exam solutions. Only Socratic guiding hints are permitted.
- **Zero Audio/Video Surveillance:** Sessions operate via shared Markdown notes and whiteboard drawing without invasive speech recording, protecting student privacy and minimizing server overhead.
- **No Autonomous Student Scheduling:** Meowtor cannot unilaterally adjust deadlines, modify milestones, or override the mentor's pedagogical roadmap.

---

## 5. Legal and Ethical Standards
*Author: Duc Van | Review: Hao Lam | Edit: Tri Le*

### 5.1 Legal Compliance
Mentora adheres strictly to Vietnamese regulations, including Decree 13/2023/ND-CP on Personal Data Protection:
- All communications and data access are secured via TLS 1.3 and database-level Row-Level Security (RLS).
- Zero student data or session notes are provided to public third-party model training datasets.
- Prohibited content (gambling, piracy, harassment) is actively moderated with 24-hour response SLAs.

### 5.2 Academic Honesty
Mentora promotes genuine peer-assisted mastery. Mentors guide student understanding and are strictly forbidden from completing graded deliverables for mentees. Transcript verification guarantees that mentors possess verified competency in their teaching subjects.
