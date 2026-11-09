# User Descriptions & Use Cases
## Mentora - Actors, Profiles, Tasks & Workflows

**Course:** CSC13002 - Introduction to Software Engineering (24C04)  
**Author:** Duc Nguyen  
**Review:** Hao Lam  
**Edit:** Dat Nguyen, Tri Le  
**Version:** 1.3
**Date:** 2026-10-16

---

## 1. User Descriptions
*Author: Duc Nguyen | Review: Hao Lam | Edit: Tri Le*

### 1.1 Actors Overview

Mentora serves three primary actors. Two of them are end users (Student/Mentee and Peer Mentor) who interact directly with the platform daily; the third (Administrator) operates backstage to keep the credential and course data trustworthy.

```mermaid
flowchart LR
    subgraph External ["External Actors"]
        S["Student / Mentee<br>(Primary)"]
        T["Peer Mentor / Tutor<br>(Primary)"]
        A["Platform Administrator<br>(Secondary)"]
        G["External Services (OAuth / LLM / Meet)<br>(Supporting System)"]
    end

    S -->|uses| P["Mentora Platform"]
    T -->|uses| P
    A -->|manages| P
    G <-->|SSO, AI inference,<br>video sessions| P
```

| ID | Actor | Type | Summary |
| :--- | :--- | :--- | :--- |
| **AC-1** | Student / Mentee | Primary | Student in grades 10-12 (cấp 3) or at university seeking subject guidance, exam prep, and study materials from verified peer mentors. |
| **AC-2** | Peer Mentor / Tutor | Primary | High-achieving university student or top high-school student who showcases credentials, defines a mentorship scope, delivers 1-on-1 sessions, and earns reputation. |
| **AC-3** | Platform Administrator | Secondary | System manager who verifies academic credentials, supervises community standards, and maintains the global course catalogue. |
| **AC-4** | External Services (OAuth, LLM, Meet) | Supporting System | External service providing SSO, Socratic AI inference, and video conference links. |

### 1.2 Persona: Minh Tran — Student / Mentee (AC-1)

| Attribute | Description |
| :--- | :--- |
| **Name / Age** | Minh Tran, 17 |
| **Role** | Grade 12 student (cấp 3) at a high school in TP.HCM |
| **Account** | `minhtran2009@gmail.com` (Google SSO — open to any Google account) |
| **Context** | Preparing for the high-school graduation exam in Math and Physics, plus midterm/final tests across subjects. Previous attempts at self-study with generic AI chatbots left him copying answers without understanding them. |
| **Goals** | (1) Find a peer mentor who already mastered the exact same subject and syllabus, (2) book a session without scheduling back-and-forth, (3) retain concepts after the session instead of re-reading notes. |
| **Frustrations** | Expensive private tutors who don't know his school's syllabus; group study with mismatched pacing; AI tools that hand over finished homework solutions. |
| **Technical proficiency** | High — fluent with web apps, Google Calendar, and Discord; primarily uses a laptop for study and a mobile phone for browsing and calendar checks. |
| **Access environment** | Responsive web app on Chrome (laptop, 1440x900) and Safari (mobile); expects FCP < 1.5s and ≤ 3 clicks from a match card to a confirmed booking. |
| **Success criteria** | Booked a compatible mentor in one sitting; left the session with a 3-day study plan and 3–5 flashcards. |

### 1.3 Persona: An Pham — University Student / Mentee (AC-1)

| Attribute | Description |
| :--- | :--- |
| **Name / Age** | An Pham, 19 |
| **Role** | First-year university student taking introductory programming and calculus |
| **Account** | Personal Google account used for Google SSO |
| **Context** | New to university course pacing and struggling to connect lecture material with assignments and exam topics. |
| **Goals** | Find a mentor who has passed the same university course, compare teaching styles and schedules, and leave each session with a concrete study plan. |
| **Frustrations** | Generic tutoring profiles do not identify course coverage; lecture notes alone do not reveal where their understanding breaks down. |
| **Access environment** | Laptop for course search and study sessions; mobile browser for schedule checks and flashcard review. |
| **Success criteria** | Books a mentor for the correct course and can explain a difficult concept independently after the session. |

### 1.4 Persona: Linh Nguyen — Peer Mentor / Tutor (AC-2)

| Attribute | Description |
| :--- | :--- |
| **Name / Age** | Linh Nguyen, 22 |
| **Role** | 4th-year university student, top 5% in *Algorithms* (grade A+), mentors high-school (cấp 3) and undergraduate learners; 2 years of tutoring experience |
| **Account** | `linhnguyen21@gmail.com` (Google SSO) + verified TUTOR_PROFILE |
| **Context** | Wants to build an accredited mentorship portfolio before applying for graduate school, and to earn peer-tutoring rewards without commercial platform overhead. |
| **Goals** | (1) Showcase verified grades, certificates, and a clear "Mentee Scope", (2) receive pre-vetted mentee study briefs instead of vague requests, (3) keep a conflict-free weekly calendar, (4) upload curated cheatsheets to build reputation. |
| **Frustrations** | Last-minute cancellations, double-booked slots, students asking for finished homework answers, and hidden platform fees. |
| **Technical proficiency** | Medium-high — comfortable with Google Calendar, PDF authoring, and markdown notes. |
| **Access environment** | Desktop browser for schedule and material management; mobile for booking notifications. |
| **Success criteria** | No calendar conflicts, verified badges displayed on profile, growing rating average and material download counts. |

### 1.5 Persona: Thao Le — Platform Administrator (AC-3)

| Attribute | Description |
| :--- | :--- |
| **Name / Age** | Thao Le, 27 (teaching assistant / platform operator) |
| **Role** | Platform Administrator responsible for trust & safety |
| **Account** | Admin-privileged account with role-based access control (separate dashboard). |
| **Context** | Keeps the platform credible before and during the midterm deployment window. |
| **Goals** | (1) Verify mentor transcripts and certificates, (2) approve or reject reported content, (3) maintain the global course catalogue, (4) monitor platform metrics (signups, bookings, session completion). |
| **Frustrations** | Unverified tutors inflating credentials, outdated course codes, unresolved reports lingering during exam weeks. |
| **Technical proficiency** | High — operates web admin tooling and dashboards daily. |
| **Access environment** | Desktop-first admin console; WCAG 2.1 AA compliant UI. |
| **Success criteria** | Credential review turnaround < 24 hours; zero unverified profiles visible in search results. |

### 1.6 User Environment

| Dimension | Specification |
| :--- | :--- |
| **Client** | Responsive web application (Next.js 16, Tailwind CSS 4, TypeScript 7); no native install required. |
| **Viewports** | Desktop 1440x900 / 1920x1080; mobile (Chrome, Safari). |
| **Browsers** | Chrome, Safari, Firefox, Edge (latest two versions). |
| **Connectivity** | School/campus Wi-Fi or 4G; pages must reach FCP < 1.5 s via edge CDN. |
| **Accounts** | Google SSO open to any Google account (personal or school-issued); no school or university domain restriction. |
| **Sessions** | 1-on-1 video via generated Google Meet links; no in-meeting audio/video capture. |
| **AI** | Meowtor (LLM Model) invoked only before/after sessions; responses stream < 800 ms. |
| **Accessibility** | WCAG 2.1 AA color contrast, readable typography, full keyboard navigation. |

### 1.7 User Tasks Summary

| ID | Actor | Task | Priority |
| :--- | :--- | :--- | :--- |
| T-1 | Student | Sign in with a Google account (open to all) | Must |
| T-2 | Student | Search and filter mentors by subject, school level, and course code | Must |
| T-3 | Student | Review compatibility cards and open a match | Must |
| T-4 | Student | Draft a study brief with Meowtor and request a slot | Must |
| T-5 | Student | Join the private study room and collaborate on the shared notepad | Must |
| T-6 | Student | Ask Meowtor Socratic questions during study | Should |
| T-7 | Student | Review generated summary, study plan, and flashcards | Must |
| T-8 | Student | Rate the mentor after a completed session | Must |
| T-9 | Student | Track study hours, mastered topics, and upcoming sessions | Should |
| T-10 | Student | Bookmark and download course resources | Could |
| T-11 | Mentor | Publish mentorship scope, credentials, and availability | Must |
| T-12 | Mentor | Accept or decline booking requests conflict-free | Must |
| T-13 | Mentor | Run the session and submit wrap-up notes | Must |
| T-14 | Mentor | Upload cheatsheets and past-exam walkthroughs | Should |
| T-15 | Mentor | Monitor rating, badges, and teaching analytics | Should |
| T-16 | Admin | Verify mentor credentials and certificates | Must |
| T-17 | Admin | Moderate reported content and profiles | Should |
| T-18 | Admin | Maintain the global course catalogue | Must |
| T-19 | Admin | Review platform metrics | Could |

---

## 2. User Flows
*Author: Duc Nguyen | Review: Hao Lam | Edit: Dat Nguyen*

### 2.1 Flow A — Student: Discover, Book, Learn & Retain

```mermaid
flowchart LR
    A1["Discover<br>Sign in; choose level;<br>match by subject or course"] --> A2["Book<br>Study brief; slot;<br>resolve conflicts"]
    A2 --> A3["Learn and retain<br>Private session; summary;<br>flashcards; review"]
```

### 2.2 Flow B — Mentor: Publish Scope, Accept & Deliver

```mermaid
flowchart LR
    B1["Publish<br>Profile; credentials;<br>scope; availability"] --> B2["Accept and teach<br>Review brief; resolve slot;<br>run private session"]
    B2 --> B3["Reflect and share<br>Submit notes; receive review;<br>upload resources"]
```

### 2.3 Flow C — Administrator: Verify & Moderate

```mermaid
flowchart LR
    C1["Verify mentors<br>Review credentials;<br>approve or reject"] --> C2["Maintain trust<br>Moderate reports;<br>update catalogue"]
    C2 --> C3["Monitor progress<br>Signups; bookings;<br>session completion"]
```

---

## 3. Use Case Model
*Author: Duc Nguyen | Review: Tri Le | Edit: Hao Lam*

### 3.1 System Boundary & Actor–Use Case Diagram

```mermaid
flowchart TB
    subgraph MentoraSystem["Mentora System"]
        UC01["UC-01 Sign In with Google Account"]
        UC02["UC-02 Discover & Match a Peer Mentor"]
        UC03["UC-03 Book a Conflict-Free Session"]
        UC04["UC-04 Conduct Private Study Session with Meowtor"]
        UC05["UC-05 Complete Session & Generate Study Synthesis"]
        UC06["UC-06 Publish Mentor Profile & Scope"]
        UC07["UC-07 Upload Course Resource"]
        UC08["UC-08 Rate & Review Mentor"]
        UC09["UC-09 Track Study Progress Analytics"]
        UC10["UC-10 Verify Mentor Credentials"]
        UC11["UC-11 Moderate Content & Manage Catalogue"]
    end

    S["Student / Mentee"]
    T["Peer Mentor / Tutor"]
    A["Platform Administrator"]
    G["External Services (OAuth / LLM / Meet)"]

    S --> UC01
    S --> UC02
    S --> UC03
    S --> UC04
    S --> UC05
    S --> UC08
    S --> UC09

    T --> UC01
    T --> UC04
    T --> UC05
    T --> UC06
    T --> UC07
    T --> UC09

    A --> UC10
    A --> UC11

    UC01 -.-> G
    UC03 -.-> G
    UC04 -.-> G
    UC05 -.-> G
```

### 3.2 Use Case Index

| ID | Use Case Name | Primary Actor | Supporting Actors | Priority |
| :--- | :--- | :--- | :--- | :--- |
| UC-01 | Sign In with Google Account | Student, Mentor | Google OAuth, Cloudflare Worker (edge auth proxy), FastAPI Auth Module | Must |
| UC-02 | Discover & Match a Peer Mentor | Student | Meowtor AI | Must |
| UC-03 | Book a Conflict-Free Session | Student | Mentor, Google Meet, Meowtor AI | Must |
| UC-04 | Conduct Private Study Session with Meowtor | Student, Mentor | Meowtor AI (Socratic), Google Meet | Must |
| UC-05 | Complete Session & Generate Study Synthesis | Mentor, Student | Meowtor AI (LLM Model) | Must |
| UC-06 | Publish Mentor Profile & Scope | Mentor | Administrator (verification) | Must |
| UC-07 | Upload Course Resource | Mentor | Cloudflare R2 | Should |
| UC-08 | Rate & Review Mentor | Student | Reputation Engine | Must |
| UC-09 | Track Study Progress Analytics | Student, Mentor | — | Should |
| UC-10 | Verify Mentor Credentials | Administrator | — | Must |
| UC-11 | Moderate Content & Manage Catalogue | Administrator | — | Should |

---

## 4. Detailed Use Case Specifications
*Author: Duc Nguyen | Review: Hao Lam | Edit: Dat Nguyen*

### UC-01: Sign In with Google Account

| Field | Description |
| :--- | :--- |
| **Use Case ID** | UC-01 |
| **Use Case Name** | Sign In with Google Account |
| **Primary Actor** | Student / Mentee (AC-1), Peer Mentor (AC-2) |
| **Supporting Actors** | Google OAuth, Cloudflare Worker (edge auth proxy), FastAPI Auth Module |
| **Goal** | Gain authenticated access to a role-specific dashboard with a verified identity — open to any Google account, with no school or university domain restriction. |
| **Preconditions** | User possesses any Google account (personal or school-issued), e.g. `minhtran2009@gmail.com`. |
| **Postconditions (Success)** | HTTP-only JWT cookie set; user redirected to the student or mentor dashboard; user record created on first login. |
| **Postconditions (Failure)** | No session issued; friendly error banner displayed. |
| **Trigger** | User clicks "Sign in with Google". |

**Main Success Scenario**

| Step | Actor Action | System Response |
| :---: | :--- | :--- |
| 1 | User opens Mentora and chooses Google SSO. | Landing page presents the sign-in option. |
| 2 | User selects their Google account (any domain). | OAuth token forwarded to the Cloudflare Worker. |
| 3 | — | Worker verifies the Google OAuth token signature and CSRF state — no email-domain restriction is applied. |
| 4 | — | Worker proxies to `POST /api/auth/google-login`; FastAPI finds or creates the user and issues a JWT. |
| 5 | — | HTTP-only auth cookie set; user is redirected to the dashboard matching their role. |

**Extensions / Alternatives**
- **3a. First-time login:** System creates the `USERS` record and runs onboarding — user picks a role (Student or Mentor) and school level (THPT / ĐH) before landing on the dashboard.
- **3b. OAuth failed or denied:** Worker returns `400`; UI shows a "Sign-in failed, please try again" banner; flow ends.
- **4a. Suspended account (admin action):** System displays "Account under review" and denies access.

**Special Requirements**
- No email-domain gating at any layer (edge or backend); TLS 1.3 in transit; JWT in HTTP-only cookie (no localStorage); response time < 1.5 s FCP; rate limiting enforced at the Cloudflare Worker.

**Prototype Screens**

> TODO: Add the verified existing-prototype screenshot for UC-01 here. Expected file: `screenshots/UC-01.jpg`.

---

### UC-02: Discover & Match a Peer Mentor

| Field | Description |
| :--- | :--- |
| **Use Case ID** | UC-02 |
| **Use Case Name** | Discover & Match a Peer Mentor |
| **Primary Actor** | Student / Mentee (AC-1) |
| **Supporting Actors** | Meowtor AI (compatibility scoring), TUTOR_PROFILES / COURSES data |
| **Goal** | Find a verified mentor whose course coverage, schedule, and teaching style fit the mentee's goal. |
| **Preconditions** | Student is authenticated (UC-01); at least one active mentor profile exists for the catalogue. |
| **Postconditions (Success)** | Student views a ranked compatibility card / mentor profile and can proceed to booking (UC-03). |
| **Postconditions (Failure)** | Empty state with suggested broaden-filters guidance. |
| **Trigger** | Student selects "Find a Mentor" or enters a subject. |

**Main Success Scenario**

| Step | Actor Action | System Response |
| :---: | :--- | :--- |
| 1 | Student enters a subject, school level, or course code (e.g., "Toán 12", "Vật lý 10", `IT3100 - Data Structures`). | System loads matching mentors. |
| 2 | Student applies facets: letter grade, verified badge, rating, availability. | Multi-facet search returns results < 300 ms. |
| 3 | Student browses compatibility cards. | Meowtor computes a match percentage from syllabus overlap, schedule intersection, and learning style. |
| 4 | Student opens a mentor profile. | Profile shows credentials, Mentee Scope, reviews, and open slots. |
| 5 | Student selects "Book this mentor". | System transitions to UC-03. |

**Extensions / Alternatives**
- **3a. No results:** System recommends adjacent subjects and unfiltered mentors.
- **4a. Mentor unverified:** Verification badge hidden; profile is still browsable but flagged as pending.

**Special Requirements**
- ≤ 3 clicks from match card to booking; search catalog up to 5,000 listings; RLS prevents exposure of other students' private notes.

**Prototype Screens**

> TODO: Add the verified existing-prototype screenshot for UC-02 here. Expected file: `screenshots/UC-02.jpg`.

---

### UC-03: Book a Conflict-Free Session

| Field | Description |
| :--- | :--- |
| **Use Case ID** | UC-03 |
| **Use Case Name** | Book a Conflict-Free Session |
| **Primary Actor** | Student / Mentee (AC-1) |
| **Supporting Actors** | Peer Mentor (AC-2, recipient), Google Meet (link generation), Meowtor AI (conflict resolution) |
| **Goal** | Lock a 30- or 60-minute slot with a confirmed meeting link and calendar entry. |
| **Preconditions** | Student completed UC-02; mentor has published availability; student has drafted a Study Brief (Meowtor-assisted). |
| **Postconditions (Success)** | `BOOKINGS` row inserted with status `Confirmed`, Meet link generated, both parties notified, calendar synchronized. |
| **Postconditions (Failure)** | No booking persisted; student prompted to pick another slot. |
| **Trigger** | Student picks a time slot and clicks "Confirm booking". |

**Main Success Scenario**

| Step | Actor Action | System Response |
| :---: | :--- | :--- |
| 1 | Student selects duration (30/60 min) and a slot on the weekly calendar. | System previews the slot and attached Study Brief. |
| 2 | Student confirms. | `POST /api/bookings` routed through the Worker with JWT. |
| 3 | — | FastAPI begins a DB transaction and checks slot availability. |
| 4 | — | Slot free → booking inserted (`Confirmed`); Meet link generated. |
| 5 | — | 201 Created returned; booking rendered on the student's calendar. |
| 6 | — | Notification dispatched to the mentor's calendar. |

**Extensions / Alternatives**
- **3a. Slot already taken:** DB reports conflict → `409 Conflict` ("Slot was just taken") → UI prompts another slot → resume at step 1.
- **3b. Study Brief missing:** Meowtor offers to draft the brief before confirmation; booking paused until attached or skipped.

**Special Requirements**
- Conflict prevention via database transaction lock (no double-booking); ≤ 3 clicks from card to confirmation; calendar sync across devices; RLS isolates booking records.

**Prototype Screens**

> TODO: Add the verified existing-prototype screenshot for UC-03 here. Expected file: `screenshots/UC-03.jpg`.

---

### UC-04: Conduct Private Study Session with Meowtor

| Field | Description |
| :--- | :--- |
| **Use Case ID** | UC-04 |
| **Use Case Name** | Conduct Private Study Session with Meowtor |
| **Primary Actor** | Student / Mentee (AC-1), Peer Mentor (AC-2) |
| **Supporting Actors** | Google Meet (video), Meowtor AI (Socratic Prompt Guard, LLM Model), shared markdown notepad |
| **Goal** | Hold a private 1-on-1 session with shared notes and guided — never answer-dumping — AI assistance. |
| **Preconditions** | Booking exists with status `Confirmed` (UC-03); both parties authenticated; session start time reached. |
| **Postconditions (Success)** | Session notes, code snippets, and notepad content persisted for UC-05; no audio/video was recorded. |
| **Postconditions (Failure)** | Notepad content retained locally as draft; user notified to retry. |
| **Trigger** | Either party clicks "Join session". |

**Main Success Scenario**

| Step | Actor Action | System Response |
| :---: | :--- | :--- |
| 1 | Student clicks "Join session". | Study room loads with embedded Google Meet link and the shared markdown notepad. |
| 2 | Mentor joins the same room. | Both participants connected; session status → `In Progress`. |
| 3 | Both parties co-edit notes and code scratchpad during the session. | Edits synchronized in real time and stored under RLS-protected rows. |
| 4 | Student asks Meowtor a question (e.g., "Write my SQL for Lab 3"). | Prompt Guard injects the Socratic system prompt; LLM streams guiding questions instead of a finished answer. |
| 5 | Either party ends the session. | Flow continues to UC-05. |

**Extensions / Alternatives**
- **1a. Meet link failure:** UI offers link regeneration from the booking record.
- **4a. Direct-answer request:** Prompt Guard refuses to emit code/solution and replies with a leading diagnostic question.
- **4b. Off-topic / unsafe content:** Prompt Guard sanitizes the input and returns a policy notice.

**Special Requirements**
- **Zero in-meeting audio/video surveillance** — no speech-to-text capture, ever; private conversation remains between the two participants; token streaming < 800 ms; shared notes encrypted under TLS 1.3.

**Prototype Screens**

> TODO: Add the verified existing-prototype screenshot for UC-04 here. Expected file: `screenshots/UC-04.jpg`.

---

### UC-05: Complete Session & Generate Study Synthesis

| Field | Description |
| :--- | :--- |
| **Use Case ID** | UC-05 |
| **Use Case Name** | Complete Session & Generate Study Synthesis |
| **Primary Actor** | Peer Mentor (AC-2) — submits wrap-up; Student (AC-1) — consumes output |
| **Supporting Actors** | Meowtor AI (LLM Model), Flashcard Deck store, Notification service |
| **Goal** | Turn the session's raw notes into durable learning assets: summary, 3-day study plan, and 3–5 flashcards. |
| **Preconditions** | Session was conducted (UC-04); wrap-up notes and/or shared notepad content exist. |
| **Postconditions (Success)** | `FLASHCARD_DECKS` row created for the student; session archived; student notified; analytics counters updated. |
| **Postconditions (Failure)** | Session still archived with an error banner and "Regenerate" action; raw notes preserved. |
| **Trigger** | Mentor clicks "End session & submit notes". |

**Main Success Scenario**

| Step | Actor Action | System Response |
| :---: | :--- | :--- |
| 1 | Mentor submits rough meeting notes. | `POST /api/sessions/{id}/complete` routed with JWT. |
| 2 | — | Backend sends notes to the LLM model requesting structured JSON: executive summary + 3–5 flashcards + 3-day plan. |
| 3 | — | Response saved to `FLASHCARD_DECKS`; session marked `Completed`. |
| 4 | — | Mentor sees "Session completed. Flashcards created." |
| 5 | — | Student receives: "New flashcards ready to review in your deck!" |
| 6 | Student reviews flashcards / study plan. | Progress analytics (hours, mastered topics) updated → UC-09. |

**Extensions / Alternatives**
- **2a. AI timeout or quota exhausted:** System returns stored notes with a "Regenerate synthesis" button; booking is not lost.
- **2b. Empty notes:** System falls back to the shared notepad transcript; if still empty, synthesis is skipped with an explanatory notice.

**Special Requirements**
- Output is Socratic-study oriented (active recall, not answers); zero student data sent to public model training; generated artifacts inherit the student's RLS policy.

**Prototype Screens**

> TODO: Add the verified existing-prototype screenshot for UC-05 here. Expected file: `screenshots/UC-05.jpg`.

---

### UC-06: Publish Mentor Profile & Scope

| Field | Description |
| :--- | :--- |
| **Use Case ID** | UC-06 |
| **Use Case Name** | Publish Mentor Profile & Scope |
| **Primary Actor** | Peer Mentor (AC-2) |
| **Supporting Actors** | Administrator (AC-3, for verification) |
| **Goal** | Present verified credentials, course coverage, Mentee Scope, and availability. |
| **Preconditions** | Mentor authenticated (UC-01). |
| **Postconditions** | Profile and recurring availability published; verification request queued to UC-10. |
| **Trigger** | Mentor opens "My Profile" or completes onboarding. |

**Main Success Scenario**

| Step | Actor Action | System Response |
| :---: | :--- | :--- |
| 1 | Mentor enters grades, certificates, and teaching scope (e.g., target courses, exam prep, freshman guidance). | Fields validated and stored. |
| 2 | Mentor uploads credential files. | Presigned R2 URLs issued; files upload directly to storage. |
| 3 | Mentor defines weekly availability. | Recurring slots persisted; conflict rules enforced. |
| 4 | Mentor submits for verification. | Profile published with `Pending` status → queued for UC-10. |

**Extensions**
- **1a. Missing required credential:** System blocks submission and highlights missing fields.

**Prototype Screens**

> TODO: Add the verified existing-prototype screenshot for UC-06 here. Expected file: `screenshots/UC-06.jpg`.

---

### UC-07: Upload Course Resource

| Field | Description |
| :--- | :--- |
| **Use Case ID** | UC-07 |
| **Use Case Name** | Upload Course Resource |
| **Primary Actor** | Peer Mentor (AC-2) |
| **Supporting Actors** | Cloudflare R2 (direct-to-storage), COURSES catalogue |
| **Goal** | Share a curated cheatsheet or past-exam walkthrough tagged by course week/topic. |
| **Preconditions** | Mentor has a published profile; file is a PDF ≤ 50 MB. |
| **Postconditions** | Material live in the course library with download counter initialized. |
| **Trigger** | Mentor clicks "Upload resource". |

**Main Success Scenario**

| Step | Actor Action | System Response |
| :---: | :--- | :--- |
| 1 | Mentor selects the PDF and target course/week. | `POST /api/materials/presigned-url` returns a temporary PUT URL (10-min expiry). |
| 2 | Mentor's browser uploads the file directly to R2. | Backend RAM untouched; 200 OK returned. |
| 3 | Mentor confirms metadata (title, course code). | `STUDY_MATERIALS` row inserted; material appears in the course library. |

**Extensions**
- **1a. Expired URL:** System issues a fresh presigned URL.
- **2a. Upload failure:** Retry prompt shown; no orphan metadata written.

**Prototype Screens**

> TODO: Add the verified existing-prototype screenshot for UC-07 here. Expected file: `screenshots/UC-07.jpg`.

---

### UC-08: Rate & Review Mentor

| Field | Description |
| :--- | :--- |
| **Use Case ID** | UC-08 |
| **Use Case Name** | Rate & Review Mentor |
| **Primary Actor** | Student / Mentee (AC-1) |
| **Supporting Actors** | Reputation Engine, Mentor's public profile |
| **Goal** | Provide multi-dimensional feedback that updates the mentor's reputation. |
| **Preconditions** | Booking status is `Completed` (UC-05); student is the booking's mentee; no prior review exists for this booking. |
| **Postconditions** | Review stored; `rating_avg` recalculated; verified badge thresholds re-evaluated. |
| **Trigger** | Post-session screen or "Leave a review" prompt. |

**Main Success Scenario**

| Step | Actor Action | System Response |
| :---: | :--- | :--- |
| 1 | Student rates clarity, patience, and punctuality (1–5) and writes a comment. | Input validated. |
| 2 | Student submits. | `REVIEWS` row inserted against the booking ID. |
| 3 | — | Reputation engine recalculates the average and may award badges (e.g., "Top 5% Mentor in Algorithms"). |

**Extensions**
- **1a. Booking not completed:** Review option disabled.
- **2a. Duplicate review:** System returns the existing review (idempotent).

**Prototype Screens**

> TODO: Add the verified existing-prototype screenshot for UC-08 here. Expected file: `screenshots/UC-08.jpg`.

---

### UC-09: Track Study Progress Analytics

| Field | Description |
| :--- | :--- |
| **Use Case ID** | UC-09 |
| **Use Case Name** | Track Study Progress Analytics |
| **Primary Actor** | Student / Mentee (AC-1), Peer Mentor (AC-2) |
| **Goal** | Visualize study hours, mastered topics, upcoming sessions, ratings, and retention trends. |
| **Preconditions** | User authenticated; at least one completed session exists. |
| **Postconditions** | Dashboard renders up-to-date metrics (read-only). |
| **Trigger** | User opens "Dashboard" / "Analytics". |

**Main Success Scenario**

| Step | Actor Action | System Response |
| :---: | :--- | :--- |
| 1 | User opens the analytics view. | System aggregates bookings, flashcard decks, and reviews. |
| 2 | — | Student sees hours, topics, upcoming sessions, confidence trend; mentor sees retention, teaching hours, and feedback trend. |

**Extensions**
- **1a. No history:** Empty-state illustrations with a call to action ("Find your first mentor").

**Prototype Screens**

> TODO: Add the verified existing-prototype screenshot for UC-09 here. Expected file: `screenshots/UC-09.jpg`.

---

### UC-10: Verify Mentor Credentials

| Field | Description |
| :--- | :--- |
| **Use Case ID** | UC-10 |
| **Use Case Name** | Verify Mentor Credentials |
| **Primary Actor** | Platform Administrator (AC-3) |
| **Supporting Actors** | Peer Mentor (AC-2, applicant) |
| **Goal** | Confirm submitted grades/certificates before granting the verified badge. |
| **Preconditions** | Admin authenticated with admin role; a pending verification request exists (from UC-06). |
| **Postconditions** | Profile becomes `Verified` (badge shown in search) or `Rejected` with reason; applicant notified. |
| **Trigger** | Admin opens the verification queue. |

**Main Success Scenario**

| Step | Actor Action | System Response |
| :---: | :--- | :--- |
| 1 | Admin reviews the applicant's uploaded credentials. | Documents displayed from R2 with metadata. |
| 2 | Admin approves. | `is_verified = true`; badge enabled; applicant notified. |

**Extensions**
- **2a. Document tampered or unreadable:** Admin rejects with a mandatory reason; badge withheld; applicant may resubmit.

**Special Requirements**
- Target review turnaround < 24 hours; unverified profiles never display a verified badge (trust guarantee).

**Prototype Screens**

> TODO: Add the verified existing-prototype screenshot for UC-10 here. Expected file: `screenshots/UC-10.jpg`.

---

### UC-11: Moderate Content & Manage Catalogue

| Field | Description |
| :--- | :--- |
| **Use Case ID** | UC-11 |
| **Use Case Name** | Moderate Content & Manage Catalogue |
| **Primary Actor** | Platform Administrator (AC-3) |
| **Goal** | Keep community standards and the global course catalogue accurate. |
| **Preconditions** | Admin authenticated with admin role. |
| **Postconditions** | Reported items warned/hidden/suspended; course codes added, corrected, or retired. |
| **Trigger** | Report received or catalogue maintenance scheduled. |

**Main Success Scenario**

| Step | Actor Action | System Response |
| :---: | :--- | :--- |
| 1 | Admin opens the reports queue. | Reported profiles/resources listed with context. |
| 2 | Admin issues a warning, hides the item, or suspends the account. | Action logged; owner notified; UI updated. |
| 3 | Admin edits the course catalogue (code, name, department). | Search facets and mentor course links refreshed. |

**Extensions**
- **1a. No reports:** Queue shows an empty state.

**Prototype Screens**

> TODO: Add the verified existing-prototype screenshot for UC-11 here. Expected file: `screenshots/UC-11.jpg`.

---

## 5. Traceability to Product Features
*Author: Duc Nguyen | Review: Hao Lam*

| Use Case | Vision Doc Feature (Section 3) | Architecture Workflow (Section 4) |
| :--- | :--- | :--- |
| UC-01 | 3.1 Authentication & Role-Based Access Control | 4.1 Student Login and Role Onboarding |
| UC-02 | 3.2 Mentor Discovery & Mutual Compatibility Matching | — |
| UC-03 | 3.3 Interactive Booking & Smart Calendar Dispatcher | 4.2 Booking a Peer Tutoring Session |
| UC-04 | 3.4 Private Study Room & 3.5 Meowtor AI Cat Companion | 4.3 Socratic AI Companion |
| UC-05 | 3.6 Post-Session Synthesis & Adaptive Study Planner | 4.5 Post-Session Summary & Flashcard Generation |
| UC-06 / UC-10 | 3.2 Verified credentials, 3.1 Role-based access | — |
| UC-07 | 3.9 Resource Repository & Syllabus Notes Management | 4.4 Direct-to-R2 Study Material Upload |
| UC-08 | 3.7 Peer Review, Rating & Reputation Management | — |
| UC-09 | 3.8 Study Progress & Goal Analytics Dashboard | — |
| UC-11 | 3.1 Role-Based Access Control (admin scope) | — |
