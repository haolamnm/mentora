# Mentora - Project Proposal
## Peer Tutoring and Study Management Web App

**Course:** CSC13002 - Introduction to Software Engineering (24C04)  
**Group:** Group 09  
**Author:** Tri Le, Hao Lam  
**Review:** Hao Lam  
**Edit:** Duc Nguyen, Dat Nguyen, Duc Van  
**Version:** 1.1  
**Date:** 2026-10-17  

---

## 1. Introduction
*Author: Tri Le | Review: Hao Lam | Edit: Duc Nguyen*

### 1.1 Project Idea and Value
Mentora is a web application that connects high school students (grades 10–12) and university undergraduates with verified peer mentors. Many students find it hard to keep up with difficult coursework and exam deadlines. Commercial tutoring services are often expensive and do not match specific school or university syllabi.

Mentora solves this problem by pairing students with peer mentors who took the exact same course and earned high grades. Students receive affordable, course-specific help. Peer mentors gain teaching experience and help students stay on track. Built-in Large Language Model (LLM) tools assist with intake questions and post-session flashcards, while human mentors handle all guidance and schedule management.

### 1.2 User Flow
The learning workflow consists of four simple steps:

```mermaid
flowchart LR
    A["1. Search<br>Find mentors by<br>course code"] --> B["2. Book<br>Pick time slot & answer<br>quick AI questions"]
    B --> C["3. Study<br>Join external call & write<br>shared session notes"]
    C --> D["4. Review<br>Practice AI flashcards &<br>track mentor deadlines"]
```

---

## 2. Target Users and Environments
*Author: Duc Nguyen | Review: Hao Lam | Edit: Dat Nguyen*

### 2.1 User Roles
Mentora supports three user roles:

1. **Student (Learner):** Needs help with specific course topics. Students search for mentors, answer quick intake questions, book sessions, write notes, and review practice flashcards.
2. **Peer Mentor (Tutor):** High-achieving students with verified high grades in their subjects. Mentors publish open hours, review student questions before sessions, teach during meetings, give feedback, and manage the student's study timeline and deadlines.
3. **Administrator (Verifier):** Platform staff who check mentor transcripts, manage the list of approved courses, review user reports, and ban abusive accounts.

### 2.2 Roles: Peer Mentor vs. AI Tool
Following direct consultation and feedback from Teaching Assistant Mai Anh Tuan, Mentora establishes a strict separation of responsibilities between what the human mentor does and what the AI tool does:

| Role Area | Human Peer Mentor | AI Assistant (LLM) |
| :--- | :--- | :--- |
| **Main Purpose** | Guides, teaches, and keeps the student motivated | Generates intake questions and practice materials |
| **Experience** | Has real experience taking and passing the course | Processes text and creates study cards |
| **Time & Deadlines** | **Manages student deadlines, milestones, and study schedule** | Has no management role; cannot set dates or track deadlines |
| **Problem Solving** | Explains concepts and helps student think through problems | Socratic hints only; **never gives direct homework or exam answers** |
| **Relationship** | Holds the student accountable and supports progress | A software tool used for study tasks |

The human mentor is the guide and manager of the student's study progress. The AI is only a helper tool that saves time by generating diagnostic questions and review decks.

### 2.3 Operating Environments
Mentora is built as a responsive web app that works on any modern device without extra installation:
- **Client Web App:** Built with Next.js and Tailwind CSS. Runs smoothly on all modern web browsers (Chrome, Safari, Firefox, Edge) across laptops, desktop computers, tablets, and smartphones.
- **Backend and Database:** Built with Python FastAPI and a PostgreSQL database hosted in the cloud with secure user data isolation.

---

## 3. Key Features (10 Functional Groups)
*Author: Hao Lam | Review: Tri Le | Edit: Duc Van*

Mentora contains 10 functional groups that cover the full tutoring process:

### 3.1 Account Registration and Role Setup
Users can sign up and log in using Google accounts or email. During onboarding, users select whether they are a Student or a Mentor and pick their school level. The system then sets up their role-specific dashboard and permissions.

### 3.2 Course and Tutor Search
Students can search and filter mentors by subject name or university course code (e.g., CSC13002). Tutor cards display verified letter grades, hourly rates, student reviews, and topics taught, helping students find the right match quickly.

### 3.3 Session Booking and Schedule Management
Students can view a mentor's open calendar and book 30-minute or 60-minute time slots with one click. The system prevents double-booking and creates a calendar entry with an external meeting link (such as Google Meet or Zoom).

### 3.4 Shared Session Notes
During study sessions, both mentor and student use a shared in-browser notepad to write down formulas, code, and key takeaways. This keeps all session notes organized in one place without requiring external document tools or custom video software.

### 3.5 AI Diagnostic Intake (Core AI Feature 1)
When booking a session, the LLM asks the student 2–3 quick diagnostic questions about the chosen topic to find out what they struggle with. This replaces long, manual text descriptions, saves student time, and gives the mentor clear details on what to teach.

### 3.6 Post-Session Summary
After a session ends, the LLM reads the rough session notes and summarizes the main concepts, definitions, and steps. This gives the student a clean summary sheet to read later without spending time rewriting their notes.

### 3.7 Practice Quiz and Flashcard Generator (Core AI Feature 2)
The LLM turns the session summary into 3–5 multiple-choice quiz questions and flashcards, saved directly into the student's revision deck. Students can practice these cards regularly to prepare for upcoming tests and retain what they learned.

### 3.8 Ratings and Credibility Badges
After each session, students rate mentors on subject knowledge, clarity, and punctuality, and leave written reviews. The platform updates mentor ratings and gives out verified badges (such as "Top Mentor in Calculus") so students know which mentors they can trust.

### 3.9 Study Material Library
Mentors can upload course cheatsheets, formula lists, and sample exam solutions tagged by course code. Students can browse, preview, and download these materials to study on their own.

### 3.10 Admin Verification and Moderation
Administrators review mentor transcript submissions to verify course grades before approving tutor profiles. Admins also review flagged user reports and can suspend or ban accounts that post inappropriate content or violate study rules.

---

## 4. AI Features and Ethical Boundaries
*Author: Hao Lam | Review: Tri Le | Edit: Dat Nguyen*

### 4.1 LLM Capabilities (Google Gemini Flash)
Following TA feedback that AI features must provide genuine Generative AI value rather than basic search filtering or matching algorithms, Mentora integrates Google Gemini Flash via direct API calls for text generation:

1. **AI Diagnostic Intake:** When a student picks a topic (e.g., "Recursion in C++"), the LLM asks 2–3 targeted questions to pinpoint if the confusion is about base cases, memory stack, or call flow. This creates an instant study brief for the mentor.
2. **Session Notes Summary:** The LLM cleans up raw session notes into short, bulleted key takeaways.
3. **Quiz and Flashcard Generation:** The LLM creates 3–5 interactive self-test questions and flashcards so the student can practice active recall after the session.

```mermaid
flowchart TD
    subgraph Intake ["Pre-Session Intake"]
        I1["Student selects topic"] --> I2["LLM asks 2-3 quick questions"]
        I2 --> I3["Mentor receives clear brief"]
    end

    subgraph Review ["Post-Session Review"]
        R1["Shared session notes"] --> R2["LLM summarizes key concepts"]
        R2 --> R3["LLM generates 3-5 quiz flashcards"]
        R3 --> R4["Student practices for exams"]
    end
```

### 4.2 Prohibited AI Scope and Rules
Mentora enforces strict limits on what the AI is allowed to do:
- **No Direct Answers to Homework or Exams:** The AI is strictly blocked from writing full homework code, essays, or test answers. If a student asks for full solutions, the AI only provides hints to guide understanding.
- **No In-Call Voice or Video Recording:** Mentora does not record audio or transcribe live calls. This keeps the app fast, protects student privacy, and eliminates expensive server costs.
- **No Student Management by AI:** The AI does not manage schedules, set deadlines, or track student milestones. Only human mentors manage the student's study time and goals.

---

## 5. Legal and Ethical Standards
*Author: Duc Van | Review: Hao Lam | Edit: Tri Le*

### 5.1 Legal Compliance
Mentora follows Vietnamese law, including Decree 13/2023/ND-CP on Personal Data Protection:
- All user passwords, academic transcripts, and private notes are protected with TLS 1.3 encryption and secure database access policies.
- The platform bans illegal content, gambling, piracy, and spam. All reports are handled by administrators within 24 hours.

### 5.2 Academic Honesty
Mentora supports genuine learning. Mentors guide students to understand course concepts and must not complete graded coursework for them. Transcript verification guarantees that mentors are qualified students with real subject mastery.
