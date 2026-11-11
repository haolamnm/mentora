# User Descriptions & Use Cases
## Mentora - Actors, Profiles, Tasks & Workflows

**Course:** CSC13002 - Introduction to Software Engineering (24C04)  
**Author:** Duc Nguyen  
**Review:** Hao Lam  
**Edit:** Dat Nguyen, Tri Le  
**Version:** 1.4
**Date:** 2026-11-11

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
        G["External Services (OAuth / LLM)<br>(Supporting System)"]
    end

    S -->|uses| P["Mentora Platform"]
    T -->|uses| P
    A -->|manages| P
    G <-->|SSO, AI inference| P
```

| ID | Actor | Type | Summary |
| :--- | :--- | :--- | :--- |
| **AC-1** | Student / Mentee | Primary | Student in grades 10-12 (cấp 3) or at university seeking subject guidance, exam prep, and study materials from verified peer mentors. |
| **AC-2** | Peer Mentor / Tutor | Primary | High-achieving university student or top high-school student who showcases credentials, defines a mentorship scope, delivers 1-on-1 sessions, and earns reputation. |
| **AC-3** | Platform Administrator | Secondary | System manager who verifies academic credentials, supervises community standards, and maintains the global course catalogue. |
| **AC-4** | External Services (OAuth, LLM) | Supporting System | External services providing Google SSO and LLM inference for the Meowtor study booster. |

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
| **Sessions** | Private two-person Shared Workspace (real-time notes + whiteboard); no audio/video recording on platform servers (Constitution Rule 3.4). |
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
| T-6 | Student | Use the Meowtor dock to format LaTeX/code and tag `#flashcard` / `#quiz` items during study | Should |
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
        UC04["UC-04 Conduct Private Study Session in the Shared Workspace"]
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
    G["External Services (OAuth / LLM)"]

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
| UC-03 | Book a Conflict-Free Session (incl. Diagnostic Study Brief Intake) | Student | Mentor, Meowtor AI (diagnostic intake) | Must |
| UC-04 | Conduct Private Study Session in the Shared Workspace | Student, Mentor | Real-time sync service (WebSocket + CRDT), Meowtor AI (passive dock) | Must |
| UC-05 | Complete Session & Generate Study Synthesis (incl. Adaptive Flashcard Review) | Mentor, Student | Meowtor AI (LLM provider), Heuristic Planner (fallback) | Must |
| UC-06 | Publish Mentor Profile & Scope | Mentor | Administrator (verification) | Must |
| UC-07 | Upload Course Resource | Mentor | Cloudflare R2 | Should |
| UC-08 | Rate & Review Mentor | Student | Reputation Engine, Content Filter, Administrator (flagged reviews) | Must |
| UC-09 | Track Study Progress Analytics | Student, Mentor | — | Should |
| UC-10 | Verify Mentor Credentials | Administrator | — | Must |
| UC-11 | Moderate Content & Manage Catalogue | Administrator | — | Should |

---

## 4. Detailed Use Case Specifications
*Author: Duc Nguyen | Review: Hao Lam | Edit: Dat Nguyen, Tri Le*

### 4.0 Constitutional Guardrails for Workspace & AI Booster Flows
*Author: Tri Le | Review: Hao Lam (Tech Lead), Dat Nguyen (QA) | Edit: Tri Le*

UC-03, UC-04, UC-05, and UC-08 cover the Shared Workspace and the Meowtor booster flows. These flows must follow the governance rules in [`src/constitution.md`](../../src/constitution.md). The table below turns each rule into a check that testers can run against the specifications that follow.

| Constitution Rule | Testable Obligation in the Specifications | Enforced In |
| :--- | :--- | :--- |
| **Rule 1.1** — The human mentor is the sole instructional authority. | Only the mentor explains concepts, curates material, and judges mastery. Meowtor outputs are labelled *"Study booster — generated from your session notes"* and never as teaching. | UC-04, UC-05 |
| **Rule 1.2** — No automated AI replacement tutor. | No use case lets a student talk to Meowtor without a mentor-linked booking or session. No free-form "ask anything" chat exists. | UC-03, UC-04 |
| **Rule 2.2** — Meowtor never produces complete homework solutions, essays, or exam answers. | Every Meowtor request passes the **Prompt Guard**. Requests to solve, write, or answer graded work are refused with a redirect to the mentor (UC-03 alternative flow A5, UC-04 alternative flow A4). Synthesis output is validated against a JSON schema that has no "solution" field. | UC-03, UC-04, UC-05 |
| **Rule 2.3** — Meowtor's role is limited to matching, study-brief intake, passive dock formatting, and post-session synthesis. | In UC-03, Meowtor only asks diagnostic questions about the student's pain points. In UC-04, it only formats LaTeX and code and captures `#quiz` and `#flashcard` tags. In UC-05, it only builds the summary, plan, quiz, and flashcards from the co-authored notes. | UC-03, UC-04, UC-05 |
| **Rule 3.3 / 3.4** — Sync in under 100 ms; no audio or video recording. | Workspace edits are synchronized with a CRDT. Mentora never captures audio, video, or speech-to-text. | UC-04 |
| **Rule 5.1 / 5.2** — RLS isolation; no student data in public model training. | Notes, briefs, decks, and reviews are protected by RLS so that only the two enrolled participants can read them. LLM calls use a provider setting that excludes the data from training. | UC-03, UC-04, UC-05, UC-08 |

**Mapping from ticket SCRUM-36 to use-case IDs.** The team kept the existing UC-01 to UC-11 numbering, which the diagram, the traceability table, and the prototype screenshots all use. The five flows in the ticket map to these use cases:

| SCRUM-36 Flow | Specified In |
| :--- | :--- |
| Shared Workspace co-authoring | **UC-04** Conduct Private Study Session in the Shared Workspace |
| AI diagnostic intake | **UC-03** Book a Conflict-Free Session — included sub-flow *Diagnostic Study Brief Intake* |
| Post-session synthesis | **UC-05** Complete Session & Generate Study Synthesis — basic flow A |
| Adaptive flashcards | **UC-05** — basic flow B *Adaptive Flashcard Review* |
| Peer reviews | **UC-08** Rate & Review Mentor |

---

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

![UC-01 — Main 1–2: landing card with a single "Sign in with Google" button; copy says any Google account works and there is no domain restriction](../analysis-and-design/screenshots/uc-01/01-main-signin.png)
*UC-01 — Main 1–2: landing card with a single "Sign in with Google" button; copy says any Google account works and there is no domain restriction*

![UC-01 — Alt 3a: first-time login, where the user picks a role (Student/Mentor) and school level (THPT/ĐH)](../analysis-and-design/screenshots/uc-01/02-alt-3a-first-login-onboarding.png)
*UC-01 — Alt 3a: first-time login, where the user picks a role (Student/Mentor) and school level (THPT/ĐH)*

![UC-01 — Alt 3b: OAuth failed or denied, showing the "Sign-in failed, please try again" banner](../analysis-and-design/screenshots/uc-01/03-alt-3b-oauth-failed.png)
*UC-01 — Alt 3b: OAuth failed or denied, showing the "Sign-in failed, please try again" banner*

![UC-01 — Alt 4a: suspended account, showing "Account under review" and denying access](../analysis-and-design/screenshots/uc-01/04-alt-4a-suspended.png)
*UC-01 — Alt 4a: suspended account, showing "Account under review" and denying access*

![UC-01 — Main 1–2 on mobile (390 px)](../analysis-and-design/screenshots/uc-01/05-main-signin-mobile.png)
*UC-01 — Main 1–2 on mobile (390 px)*

![UC-01 — Alt 3b on mobile](../analysis-and-design/screenshots/uc-01/06-alt-3b-oauth-failed-mobile.png)
*UC-01 — Alt 3b on mobile*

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

![UC-02 — Main 1–3: course search with facets, and match cards with Meowtor's compatibility breakdown](../analysis-and-design/screenshots/uc-02/01-main-discover-results.png)
*UC-02 — Main 1–3: course search with facets, and match cards with Meowtor's compatibility breakdown*

![UC-02 — Main 4: verified mentor profile with credentials, reviews and the Book CTA](../analysis-and-design/screenshots/uc-02/02-main-mentor-profile.png)
*UC-02 — Main 4: verified mentor profile with credentials, reviews and the Book CTA*

![UC-02 — Alt 3a: no mentor for the filter, so the screen suggests adjacent subjects and unfiltered mentors](../analysis-and-design/screenshots/uc-02/03-alt-3a-no-results.png)
*UC-02 — Alt 3a: no mentor for the filter, so the screen suggests adjacent subjects and unfiltered mentors*

![UC-02 — Alt 4a: mentor pending verification, with a warning banner and no verified badge](../analysis-and-design/screenshots/uc-02/04-alt-4a-unverified-mentor.png)
*UC-02 — Alt 4a: mentor pending verification, with a warning banner and no verified badge*

![UC-02 — Main 1–3 on mobile, with the bottom tab bar](../analysis-and-design/screenshots/uc-02/05-main-discover-results-mobile.png)
*UC-02 — Main 1–3 on mobile, with the bottom tab bar*

![UC-02 — Alt 3a on mobile](../analysis-and-design/screenshots/uc-02/06-alt-3a-no-results-mobile.png)
*UC-02 — Alt 3a on mobile*

---

### UC-03: Book a Conflict-Free Session

| Field | Description |
| :--- | :--- |
| **Use Case ID** | UC-03 |
| **Use Case Name** | Book a Conflict-Free Session |
| **Primary Actor** | Student / Mentee (AC-1) |
| **Supporting Actors** | Peer Mentor (AC-2, receives the request); Meowtor AI (diagnostic study-brief intake, via the LLM provider); Calendar/Notification service |
| **Description** | The student reserves a 30- or 60-minute slot with a matched mentor. Before confirming, Meowtor runs a short **diagnostic intake**: it asks guiding questions about where the student is stuck and turns the answers into a structured Study Brief for the mentor. Meowtor never answers the academic questions itself. The booking locks the slot transactionally and provisions a private two-person Shared Workspace room. |
| **Goal** | A confirmed, conflict-free booking with a Study Brief attached and a workspace room ready. |
| **Preconditions** | (1) The student is authenticated with the `mentee` role (UC-01). (2) The student opened a verified mentor from UC-02. (3) The mentor has published availability (UC-06). |
| **Postconditions (Success)** | A `BOOKINGS` row exists with status `Confirmed`. A `STUDY_BRIEFS` row is linked to it, or the brief is marked `skipped`. A `WORKSPACE_ROOMS` row is provisioned with exactly two members (the mentee and the mentor). Both parties are notified and the calendar entries are synchronized. |
| **Postconditions (Failure)** | No booking is stored and the slot stays free. The partially written brief is kept as a draft for 24 hours. |
| **Trigger** | The student clicks **"Book this mentor"** on a match card or profile. |

**Basic Flow (Main Success Scenario)**

| Step | Actor Action | System Response |
| :---: | :--- | :--- |
| 1 | The student picks a duration (30 or 60 minutes) and an open slot on the mentor's weekly calendar. | The system places a **10-minute soft hold** on the slot and opens the booking panel. |
| 2 | The student starts the **Diagnostic Study Brief Intake** (included sub-flow below). | Meowtor asks 3–5 diagnostic questions, one at a time. |
| 3 | The student reviews the generated Study Brief and edits it if needed. | The system shows the brief: topic, specific pain points, prior attempts, confidence level (1–5), and session goal. |
| 4 | The student clicks **"Confirm booking"**. | `POST /api/bookings` is sent with the JWT cookie. |
| 5 | — | In one database transaction, FastAPI locks the slot row (`SELECT … FOR UPDATE`), checks that it is still free, inserts the booking (`Confirmed`), links the brief, and provisions the workspace room. |
| 6 | — | The API returns `201 Created`. The booking appears on the student's calendar with a "Join workspace" button that becomes active 10 minutes before the start time. |
| 7 | — | The mentor receives the booking notification with the Study Brief attached. |

**Included Sub-flow: Diagnostic Study Brief Intake (Meowtor)**

| Step | Actor Action | System Response |
| :---: | :--- | :--- |
| D1 | — | Meowtor asks: *"Which course and topic is this session for?"* The answer is pre-filled from the mentor's scope. |
| D2 | The student describes what is confusing them. | The Prompt Guard checks the input (Rule 2.2). Meowtor replies with **one** follow-up diagnostic question, such as *"Where exactly do you get stuck: setting up the recurrence, or solving it?"* It does not explain the concept. |
| D3 | The student rates their confidence (1–5) and lists what they have already tried. | Meowtor builds a structured JSON brief `{topic, pain_points[], attempts[], confidence, goal}`. |
| D4 | — | The brief is saved as a draft that only the student can read, and the mentor can read it once the booking is confirmed (RLS). |

**Alternative Flows**

- **A1 — Slot taken during confirmation (step 5):** The row lock finds a conflicting `Confirmed` booking. The API returns `409 Conflict`, and the UI shows *"This slot was just taken"* with the next three free slots of the same mentor. The brief draft is kept, and the flow resumes at step 1.
- **A2 — Soft hold expires (after step 1):** The 10-minute hold expires before step 4. The slot is released and the UI asks the student to pick it again. The brief draft is kept.
- **A3 — Student skips the intake (step 2):** The student clicks **"Skip — I'll explain in the session"**. The brief is marked `skipped`, the mentor sees a *"No brief provided"* tag, and the flow continues at step 4.
- **A4 — LLM unavailable or rate-limited (HTTP 429 / 5xx / timeout > 8 s at step D2):** The system retries once, honouring `Retry-After` and waiting at most 3 s. If the retry also fails, the intake falls back to a **static form** with the same fields (topic, pain points, attempts, confidence, goal), and the brief is tagged `source = form`. Booking is never blocked by an AI failure.
- **A5 — Student asks Meowtor to solve the problem (step D2):** For example, *"Just give me the answer to question 3."* The Prompt Guard classifies the input as a solution request. Meowtor replies: *"I can't solve graded work — that's what your session with {mentor} is for. Tell me which step you get stuck on so they can prepare."* The refusal is logged without the prompt text, and the flow continues at D2.
- **A6 — Unsafe or off-topic input (step D2):** The input is sanitized, a short policy notice is shown, and the flow continues at D2.
- **A7 — Mentor declines within 12 hours (after step 7):** The booking status becomes `Declined`, the student is notified with alternative mentors from UC-02, and the slot is released.
- **A8 — Student or mentor cancels more than 12 hours before the start:** The booking status becomes `Cancelled`, the slot is released, the workspace room is archived empty, and both parties are notified.

**Special Requirements**

- No double-booking: a unique partial index on `(mentor_id, slot_start)` where `status = 'Confirmed'`, combined with the row lock.
- The student needs at most 3 clicks to get from a match card to the confirmation.
- The intake must finish in under 2 minutes.
- Each Meowtor response must start streaming in under 800 ms.
- Study Brief JSON is validated with Pydantic, and briefs are only readable by the booking's mentee and mentor (Rule 5.1).

**Prototype Screens**

![UC-03 — Main 1–3: pick an open slot in the mentor's week, with a Meowtor topic suggestion](../analysis-and-design/screenshots/uc-03/01-main-pick-slot.png)
*UC-03 — Main 1–3: pick an open slot in the mentor's week, with a Meowtor topic suggestion*

![UC-03 — Included sub-flow D1–D3: diagnostic Study Brief intake. Meowtor asks one diagnostic question at a time ("Where exactly do you get stuck?") and never explains the concept](../analysis-and-design/screenshots/uc-03/02-alt-3b-brief-intake.png)
*UC-03 — Included sub-flow D1–D3: diagnostic Study Brief intake. Meowtor asks one diagnostic question at a time ("Where exactly do you get stuck?") and never explains the concept*

![UC-03 — Alt (LLM 429): "Meowtor is catching its breath", so a standard plan is used and booking still continues](../analysis-and-design/screenshots/uc-03/03-alt-ai-rate-limited.png)
*UC-03 — Alt (LLM 429): "Meowtor is catching its breath", so a standard plan is used and booking still continues*

![UC-03 — Alt (409): the slot was just taken; nothing is charged and the next free slots are offered](../analysis-and-design/screenshots/uc-03/04-alt-409-slot-conflict.png)
*UC-03 — Alt (409): the slot was just taken; nothing is charged and the next free slots are offered*

![UC-03 — Main 5–6: booking confirmed with the shared-workspace room, a calendar entry and a "Join workspace" button (no video link)](../analysis-and-design/screenshots/uc-03/05-main-confirmed.png)
*UC-03 — Main 5–6: booking confirmed with the shared-workspace room, a calendar entry and a "Join workspace" button (no video link)*

---

### UC-04: Conduct Private Study Session in the Shared Workspace

| Field | Description |
| :--- | :--- |
| **Use Case ID** | UC-04 |
| **Use Case Name** | Conduct Private Study Session in the Shared Workspace |
| **Primary Actor** | Student / Mentee (AC-1), Peer Mentor (AC-2) |
| **Supporting Actors** | Real-time sync service (WebSocket + CRDT); Meowtor AI (passive dock assistant) |
| **Description** | The mentee and mentor meet in a private two-person workspace. It combines a WYSIWYG rich-text note editor (dual cursors, live LaTeX, syntax-highlighted code) with a collaborative whiteboard for stylus and touch handwriting. The mentor teaches. Meowtor stays **passive** in the dock: it only formats math and code and records `#quiz` and `#flashcard` tags that the participants write, for use in UC-05. Nothing is recorded as audio or video. |
| **Goal** | Co-author a complete, loss-free set of session notes and whiteboard strokes that become the source for UC-05. |
| **Preconditions** | (1) A `Confirmed` booking exists (UC-03). (2) Both users are authenticated and are the room's only two members. (3) It is no earlier than 10 minutes before the scheduled start. |
| **Postconditions (Success)** | Every edit made by either participant is stored in the room's CRDT update log and in the final snapshot. The session status is `Ended` and the room is **archived as read-only**. UC-05 is triggered. |
| **Postconditions (Failure)** | Edits that have not been sent to the server stay in the participant's local storage (IndexedDB) and are uploaded on the next successful connection. No acknowledged edit is ever lost. |
| **Trigger** | Either participant clicks **"Join workspace"**. |

**Basic Flow (Main Success Scenario)**

| Step | Actor Action | System Response |
| :---: | :--- | :--- |
| 1 | The student clicks **"Join workspace"**. | The server checks the JWT and room membership (RLS) and opens a WebSocket. It loads the latest snapshot plus any later updates and shows the editor, the whiteboard, the Study Brief side panel, and the presence bar. |
| 2 | The mentor joins the same room. | The presence bar shows both avatars with role colours (mentee in blue, mentor in amber). A **"Live · 2 editing"** indicator appears, and the session status becomes `In Progress`. |
| 3 | Both participants type notes, write LaTeX (e.g. `$\int_0^1 x^2\,dx$`), add code blocks, and sketch on the whiteboard. | Each edit is applied locally first and then broadcast as a CRDT update. The remote participant sees it in under 100 ms (p95). Each cursor is labelled with its owner's name. |
| 4 | Either participant uses the Meowtor dock (e.g. *"format this as a matrix"*, or tags a line `#flashcard`). | Meowtor returns only a formatting transformation, or confirms that the tag was recorded. Tagged items are listed in the dock's *Captured for review* panel. |
| 5 | — | Every 30 s or every 200 updates, whichever comes first, the server writes a compacted snapshot to `SESSION_NOTES` (RLS-protected). |
| 6 | The mentor clicks **"End session & submit notes"** and can add a short wrap-up. | A final snapshot is flushed, the session status becomes `Ended`, the room switches to **Archived · read-only**, and UC-05 starts. |

**Alternative Flows**

- **A1 — WebSocket disconnects during live notes (any time after step 2):**
  1. The client misses two heartbeats in a row (one every 10 s), or the socket closes.
  2. The editor **stays editable**. A banner says *"Reconnecting… your edits are saved on this device"* and shows how many edits are queued.
  3. Each local update is written to IndexedDB before it is broadcast. The client retries the connection with exponential backoff: 1, 2, 4, 8, 16, then 30 s with jitter.
  4. When the connection returns, the client sends its CRDT *state vector*. The server returns the updates the client is missing, and the client uploads its queued updates. Both sides converge without any manual merge.
  5. A toast says *"Back online — 14 edits synced"*. The partner's presence bar shows the participant as *Offline* while disconnected and *Online* again afterwards.
- **A2 — Disconnected participant comes back after the session has ended (A1 lasts past step 6):** The client's queued updates are still accepted and merged into the archived log as **late edits** within 24 hours of the end time, so no data is lost. Late edits are shown with a *"Added after session end"* marker. If UC-05 synthesis has already run, the student is offered **"Regenerate synthesis"**.
- **A3 — Both participants edit the same sentence at the same moment (step 3):** The CRDT keeps **both** insertions in a deterministic order, and nothing is overwritten. If one participant deletes text the other is editing, the deletion is applied as a tombstone, and the text can be restored from **Version history** (snapshots from step 5).
- **A4 — A participant asks the Meowtor dock to solve the problem (step 4):** For example, *"solve this integral"*. The Prompt Guard refuses (Rule 2.2) with *"I only format and tag — ask {mentor} to walk you through it."* The text is not sent to the LLM for solving, and the refusal is logged without the prompt content.
- **A5 — Partner does not join within 15 minutes of the start (step 2):** The user who is present is offered **"Wait"**, **"Message mentor"**, or **"Report no-show"**. The booking is flagged for follow-up, and the notes written so far are kept.
- **A6 — Unauthorized user opens the room link (step 1):** The RLS membership check fails. The server returns `403` and shows *"This workspace is private to its two participants."* No content is sent.
- **A7 — Snapshot write fails (step 5):** The server keeps the in-memory log and retries with backoff. Clients keep their IndexedDB copy until the server acknowledges a snapshot that covers their updates, so there is always at least one durable copy.
- **A8 — Browser tab closes accidentally:** Rejoining loads the server snapshot and then replays any updates still in IndexedDB. The result is the same as A1.

**Design Decision — Collaborative Note Conflict Resolution (SCRUM-36 Question 2)**

**Decision:** Use a **CRDT** document model, specifically Yjs: `Y.XmlFragment` for rich text and `Y.Array` of stroke objects for the whiteboard. Do not use last-write-wins, operational transforms, or merge dialogs. Combine it with an **append-only update log** and periodic **snapshots** in PostgreSQL.

**Rationale:**
1. CRDT operations commute, so concurrent edits always converge on both clients **without a merge UI**. Students never see a conflict dialog.
2. Deletions are tombstones and every update is persisted in order, so any earlier state can be rebuilt. "Zero data loss" therefore means **every acknowledged update is durable, and every unacknowledged update is durable on the device that made it**.
3. Offline editing comes for free with IndexedDB persistence, which fits campus Wi-Fi and 4G with frequent drops.
4. Whiteboard strokes are immutable objects with unique IDs, so two people drawing at the same time only append and never collide.

**Trade-offs accepted:** The update log grows over time; snapshots every 30 s compact it. An interleaved concurrent edit of the same word may read awkwardly, but no text is lost, and either participant can fix it in the editor.

**Special Requirements**

- Sync latency is under 100 ms at p95 on normal networks (Rule 3.3).
- No audio, video, or speech-to-text capture of any kind (Rule 3.4).
- The room allows at most two members, enforced by RLS.
- Traffic uses TLS 1.3, and the WebSocket is authenticated with the same HTTP-only cookie as the rest of the app.
- The WYSIWYG editor needs no Markdown knowledge, and keyboard shortcuts are available (Rule 4.2).
- Archived rooms are read-only for both members. Edits are rejected server-side, except for late edits within A2's 24-hour window.

**Prototype Screens**

![UC-04 — Main 1–4: LIVE two-person WYSIWYG notes with presence avatars (mentee blue, mentor amber), named carets and LaTeX/code blocks. The passive dock shows format/tag quick actions and the "Captured for review" list](../analysis-and-design/screenshots/uc-04/01-main-live-workspace.png)
*UC-04 — Main 1–4: LIVE two-person WYSIWYG notes with presence avatars (mentee blue, mentor amber), named carets and LaTeX/code blocks. The passive dock shows format/tag quick actions and the "Captured for review" list*

![UC-04 — Main 3: shared whiteboard tab in the same live room](../analysis-and-design/screenshots/uc-04/02-main-shared-whiteboard.png)
*UC-04 — Main 3: shared whiteboard tab in the same live room*

![UC-04 — Alt A4: a participant types "write rotateLeft for me" into the dock; the Prompt Guard refuses with "I only format and tag — ask Hao Lam to walk you through it."](../analysis-and-design/screenshots/uc-04/03-alt-a4-dock-refuses-solve-request.png)
*UC-04 — Alt A4: a participant types "write rotateLeft for me" into the dock; the Prompt Guard refuses with "I only format and tag — ask Hao Lam to walk you through it."*

![UC-04 — Alt: unsafe or off-topic dock command; the input is removed and a short policy notice is shown](../analysis-and-design/screenshots/uc-04/04-alt-off-topic-policy-notice.png)
*UC-04 — Alt: unsafe or off-topic dock command; the input is removed and a short policy notice is shown*

![UC-04 — Alt A1 (1–3): WebSocket lost. The editor stays editable, a "Reconnecting… your edits are saved on this device" banner shows 3 queued edits, and the partner appears offline](../analysis-and-design/screenshots/uc-04/05-alt-a1-disconnected-offline-edits.png)
*UC-04 — Alt A1 (1–3): WebSocket lost. The editor stays editable, a "Reconnecting… your edits are saved on this device" banner shows 3 queued edits, and the partner appears offline*

![UC-04 — Alt A1 (4–5): back online, with a toast saying "Back online — 3 edits synced"; the CRDT converges without a merge dialog](../analysis-and-design/screenshots/uc-04/06-alt-a1-reconnected-synced.png)
*UC-04 — Alt A1 (4–5): back online, with a toast saying "Back online — 3 edits synced"; the CRDT converges without a merge dialog*

![UC-04 — Alt A6: a non-member opens the room link and gets 403 "This workspace is private to its two participants"; no content is loaded](../analysis-and-design/screenshots/uc-04/07-alt-a6-unauthorized-403.png)
*UC-04 — Alt A6: a non-member opens the room link and gets 403 "This workspace is private to its two participants"; no content is loaded*

![UC-04 — Main 6 post-condition: session ended; ARCHIVED read-only snapshot with editing disabled and an "Open synthesis" CTA](../analysis-and-design/screenshots/uc-04/08-main-archived-read-only.png)
*UC-04 — Main 6 post-condition: session ended; ARCHIVED read-only snapshot with editing disabled and an "Open synthesis" CTA*

---

### UC-05: Complete Session & Generate Study Synthesis

| Field | Description |
| :--- | :--- |
| **Use Case ID** | UC-05 |
| **Use Case Name** | Complete Session & Generate Study Synthesis |
| **Primary Actor** | Peer Mentor (AC-2), who ends the session; Student / Mentee (AC-1), who uses the outputs |
| **Supporting Actors** | Meowtor AI (LLM provider, e.g. the Gemini API, with structured JSON output); Heuristic Planner (offline fallback); Notification service |
| **Description** | When the session ends, Meowtor turns the **co-authored notes only** into retention assets: an Executive Concept Summary, a 3-Day Adaptive Study Plan, 3–5 diagnostic multiple-choice questions, and an active-recall flashcard deck. The student then reviews the deck with spaced repetition, rating each card *Hard*, *Good*, or *Easy*. Meowtor restates what the mentor and student wrote. It does not add new solutions or teaching (Rules 1.1, 2.2, and 2.3). |
| **Goal** | Leave the student with a durable, personal revision pack within 30 s of the session ending, even if the LLM fails. |
| **Preconditions** | (1) UC-04 ended and the room is archived. (2) The final snapshot of the session notes exists. |
| **Postconditions (Success)** | `SESSION_SYNTHESES` and `FLASHCARD_DECKS` rows exist and are readable only by the student and the mentor. The booking status is `Completed`. The student is notified, the analytics counters are updated (UC-09), and the review prompt (UC-08) is unlocked. |
| **Postconditions (Failure)** | The booking is still `Completed` and the notes are unchanged. The synthesis is stored as `pending_retry` or `heuristic`, and the student sees a clear status with a **"Regenerate"** action. |
| **Trigger** | UC-04 step 6: the mentor clicks **"End session & submit notes"**. |

**Basic Flow A — Generate Synthesis**

| Step | Actor Action | System Response |
| :---: | :--- | :--- |
| 1 | — | `POST /api/sessions/{id}/complete` is called. The backend builds the input from the final snapshot, the mentor's wrap-up, the Study Brief, and the captured `#quiz` and `#flashcard` items. |
| 2 | — | The backend checks the **content threshold**: at least 80 meaningful characters of note text, or at least one tagged item. |
| 3 | — | The backend calls the LLM with a fixed system prompt (*"Summarise and restate only what is in the notes; never add solutions"*) and a JSON schema `{summary, plan[3 days], quiz[3..5], flashcards[3..12]}`. |
| 4 | — | The response is validated with Pydantic. Every quiz and flashcard item must cite a `source_block_id` from the notes, and any item without a valid citation is dropped. |
| 5 | — | The synthesis and the deck are saved, and the booking status becomes `Completed`. |
| 6 | — | The mentor sees *"Session completed — revision pack created."* The student receives *"Your revision pack from {mentor} is ready."* |

**Basic Flow B — Adaptive Flashcard Review (Student)**

| Step | Actor Action | System Response |
| :---: | :--- | :--- |
| B1 | The student opens the deck from the notification or from the 3-Day Plan for today. | The system shows the cards that are due, ordered by due date and then by difficulty. |
| B2 | The student reads the prompt, recalls the answer, and clicks **"Show answer"**. | The answer is shown with a link to the source note block. |
| B3 | The student rates the card **Hard**, **Good**, or **Easy**. | A Leitner-style scheduler (an SM-2-lite simplification) moves the card. Hard → box 1, due the same day (+10 min). Good → next box, intervals 1 / 3 / 7 days. Easy → skips one box. |
| B4 | The student finishes the due cards. | The system shows a session summary (cards reviewed, % Good or Easy) and updates topic confidence for UC-09. |

**Alternative Flows**

- **A1 — LLM rate-limited (HTTP 429) or unreachable (5xx, DNS failure, or timeout > 15 s at step 3):** The backend retries at most twice with exponential backoff, honouring `Retry-After` and spending no more than 20 s in total. If both retries fail, the **Heuristic Planner** produces the pack (see the design decision below), tags it `source = heuristic`, and queues a background re-run three times over the next 30 minutes. If a re-run succeeds before the student starts Day 1, the AI version replaces the heuristic one, and the student's ratings are kept for any card that both versions share.
- **A2 — Blank or near-empty notes (step 2 fails):** The LLM is **not called**, so no content is invented from nothing. The student sees *"Not enough notes to build a revision pack."* The mentor is asked to add three key takeaways within 24 hours, and doing so re-runs Flow A from step 1. The student can also **"Create flashcards manually"**. The booking still becomes `Completed`.
- **A3 — Whiteboard-only session:** The text labels of whiteboard strokes are included in the input. If they still fall below the threshold, the flow continues as A2.
- **A4 — Output breaks the schema or the constitution (step 4):** For example, the output contains a worked solution that is not in the notes, or an uncited item. The offending items are dropped. If fewer than 3 flashcards or 3 quiz items remain, the backend retries once with a stricter prompt and then falls back to A1's heuristic pack.
- **A5 — Student clicks "Regenerate" (any time within 7 days):** The backend allows at most 3 regenerations per session. The previous version is kept in history.
- **A6 — Student skips review days (Flow B):** Overdue cards roll into the next day, which is capped at 20 cards. The plan rebalances the remaining days, and no card is lost.
- **A7 — Late edits arrive (UC-04 A2):** The student is offered *"Notes changed after synthesis — regenerate?"*

**Design Decision — Heuristic Fallback for the 3-Day Adaptive Plan (SCRUM-36 Question 1)**

**Decision:** When the external LLM (Gemini API) is rate-limited or unreachable, a **deterministic, rule-based planner** in FastAPI generates the pack from the structure of the notes. It never invents content.

**Inputs:** note headings (H1–H3) as topics; `#flashcard Q :: A` and `#quiz` items written by the participants; the Study Brief's `pain_points` and `confidence`; and any line the mentor starred as *important*.

**Algorithm:**
1. **Rank topics.** priority = 3 × (topic matches a brief pain point) + 2 × (mentor starred the topic) + 1 × (number of tagged items) + (5 − confidence).
2. **Day 1 (within 24 h, about 20 min):** re-read the summary outline of the top 3 topics, then attempt every human-written flashcard once. Recall within 24 hours of learning matters most.
3. **Day 2 (about 15 min):** review only the cards rated Hard or Good on Day 1, then do the `#quiz` items for the top 2 topics.
4. **Day 3 (about 15 min):** do a mixed self-test of all tagged items in shuffled order, then write a one-line self-explanation per topic to bring to the next session.
5. **Summary:** a heading outline with the mentor's starred lines quoted word for word.
6. **Flashcards:** only the cards written with `#flashcard` tags, which are human-authored and therefore safe under Rule 2.2. If there are none, the student is prompted to create cards.

**Rationale:** It costs nothing and runs instantly (Rule 5.3). It never produces content that was not written by a human (Rules 1.1 and 2.2). It still follows spaced-retrieval principles. Every fallback pack is badged *"Standard plan — Meowtor will refine it when available"* so that it is transparent.

**Special Requirements**

- The pack is ready in under 30 s at p95, including fallback.
- LLM calls use structured JSON output with a temperature of 0.3 or lower, and they use a provider setting that excludes the data from model training (Rule 5.2).
- Outputs carry over the session's RLS policy.
- All Meowtor outputs are labelled as study boosters generated from the session notes.
- Cards, quiz items, and plan entries must each cite their source block.

**Prototype Screens**

![UC-05 — Main 1: the mentor (mentor navbar) ends the session and submits a wrap-up. The input also includes the captured #flashcard/#quiz tags; only text is sent](../analysis-and-design/screenshots/uc-05/01-main-end-session-wrapup.png)
*UC-05 — Main 1: the mentor (mentor navbar) ends the session and submits a wrap-up. The input also includes the captured #flashcard/#quiz tags; only text is sent*

![UC-05 — Main 2–3: synthesis ready, with concept summary, 3-day plan, MCQ quiz and Hard/Good/Easy flashcards](../analysis-and-design/screenshots/uc-05/02-main-synthesis-ready.png)
*UC-05 — Main 2–3: synthesis ready, with concept summary, 3-day plan, MCQ quiz and Hard/Good/Easy flashcards*

![UC-05 — Main 5–6: "Session completed — revision pack created" and the student notified; the navbar shows the mentor role](../analysis-and-design/screenshots/uc-05/03-main-mentor-marks-done.png)
*UC-05 — Main 5–6: "Session completed — revision pack created" and the student notified; the navbar shows the mentor role*

![UC-05 — Alt: LLM timeout; notes are safe and a "Regenerate synthesis" button is shown](../analysis-and-design/screenshots/uc-05/04-alt-ai-timeout.png)
*UC-05 — Alt: LLM timeout; notes are safe and a "Regenerate synthesis" button is shown*

![UC-05 — Alt A1: LLM 429 after two retries. The heuristic planner's Day 1–3 plan uses only headings and human-written tags, and the 2 human-written #flashcard cards and the #quiz item are available right away](../analysis-and-design/screenshots/uc-05/05-alt-rate-limited-heuristic.png)
*UC-05 — Alt A1: LLM 429 after two retries. The heuristic planner's Day 1–3 plan uses only headings and human-written tags, and the 2 human-written #flashcard cards and the #quiz item are available right away*

![UC-05 — Alt: blank notes, so synthesis is skipped and the student is told why](../analysis-and-design/screenshots/uc-05/06-alt-blank-notes.png)
*UC-05 — Alt: blank notes, so synthesis is skipped and the student is told why*

![UC-05 — Main 2–3 on mobile](../analysis-and-design/screenshots/uc-05/07-main-synthesis-ready-mobile.png)
*UC-05 — Main 2–3 on mobile*

![UC-05 — Alt (timeout) on mobile](../analysis-and-design/screenshots/uc-05/08-alt-ai-timeout-mobile.png)
*UC-05 — Alt (timeout) on mobile*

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

![UC-06 — Main 1–3: background, credential uploads, mentee scope and weekly availability grid](../analysis-and-design/screenshots/uc-06/01-main-edit-profile.png)
*UC-06 — Main 1–3: background, credential uploads, mentee scope and weekly availability grid*

![UC-06 — Alt 1a: missing required credential and course; submission blocked and the fields highlighted](../analysis-and-design/screenshots/uc-06/02-alt-1a-missing-credential.png)
*UC-06 — Alt 1a: missing required credential and course; submission blocked and the fields highlighted*

![UC-06 — Main 4: published with "Pending verification" status and queued for UC-10](../analysis-and-design/screenshots/uc-06/03-main-submitted-pending.png)
*UC-06 — Main 4: published with "Pending verification" status and queued for UC-10*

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

![UC-07 — Main 1–2: direct-to-storage PDF upload in progress, with course/week tagging](../analysis-and-design/screenshots/uc-07/01-main-uploading.png)
*UC-07 — Main 1–2: direct-to-storage PDF upload in progress, with course/week tagging*

![UC-07 — Main 3: live in the CS162 library with the download counter at 0](../analysis-and-design/screenshots/uc-07/02-main-published.png)
*UC-07 — Main 3: live in the CS162 library with the download counter at 0*

![UC-07 — Alt 1a: presigned URL expired, so a new link is issued and the upload resumes](../analysis-and-design/screenshots/uc-07/03-alt-1a-url-expired.png)
*UC-07 — Alt 1a: presigned URL expired, so a new link is issued and the upload resumes*

![UC-07 — Alt 2a: upload failed at 73%; nothing is published and a Retry button is shown](../analysis-and-design/screenshots/uc-07/04-alt-2a-upload-failed.png)
*UC-07 — Alt 2a: upload failed at 73%; nothing is published and a Retry button is shown*

---

### UC-08: Rate & Review Mentor

| Field | Description |
| :--- | :--- |
| **Use Case ID** | UC-08 |
| **Use Case Name** | Rate & Review Mentor |
| **Primary Actor** | Student / Mentee (AC-1) |
| **Supporting Actors** | Reputation Engine; Content Filter (profanity and personal-data screen); Platform Administrator (AC-3, through UC-11 for flagged reviews) |
| **Description** | After a completed session, the mentee rates the mentor from 1 to 5 on three dimensions (pedagogical clarity, patience, punctuality) and can write a comment. The comment is screened for profanity, harassment, and personal data before it is published. The Reputation Engine then recalculates the mentor's average and badge eligibility. |
| **Goal** | Publish honest, civil, verified feedback that updates the mentor's reputation. |
| **Preconditions** | (1) The booking status is `Completed` (UC-05). (2) The current user is that booking's mentee. (3) No review exists yet for this booking. (4) It is within 14 days of the session ending. |
| **Postconditions (Success)** | A `REVIEWS` row is stored with status `Published`. The mentor's `rating_avg` and `rating_count` are recalculated and badge thresholds are re-evaluated. The mentor is notified. |
| **Postconditions (Failure)** | Nothing is published. The draft is kept on the client so the student can edit and resubmit it. |
| **Trigger** | The student clicks the post-session prompt *"How was your session with {mentor}?"* or **"Leave a review"** on the booking. |

**Basic Flow (Main Success Scenario)**

| Step | Actor Action | System Response |
| :---: | :--- | :--- |
| 1 | The student opens the review form. | The form shows three star rows and a comment box of up to 500 characters. |
| 2 | The student rates clarity, patience, and punctuality, and writes a comment. | The form validates as the student types: all three ratings are required and the comment is limited to 500 characters. |
| 3 | The student clicks **"Submit review"**. | `POST /api/bookings/{id}/review` is sent with the JWT cookie. |
| 4 | — | The server checks the preconditions, then runs the **Content Filter** on the comment. |
| 5 | — | The comment passes, so the `REVIEWS` row is inserted (`Published`). |
| 6 | — | The Reputation Engine recalculates the Bayesian average (prior of 5 reviews at the platform mean) and may award a badge, such as *"Top 5% Mentor in Algorithms"*. |
| 7 | — | The student sees *"Thanks — your review is live."* The mentor's profile shows the review. |

**Alternative Flows**

- **A1 — Booking not completed (step 1):** The review button is disabled, with the tooltip *"You can review after the session is completed."* A direct API call returns `403`.
- **A2 — Duplicate submission (step 3):** A review already exists for this booking. The API returns `200` with the existing review, which makes the request idempotent, and the UI switches to **"Edit review"**. Edits are allowed within 48 hours and are filtered again.
- **A3 — Profanity or harassment detected (step 4):** The API returns `422` with `{code: "review_language", spans: [...]}`, and the review is **not stored**. The UI highlights the flagged words and says *"Please rephrase — your review contains language that breaks our community guidelines."* The ratings the student entered are kept, and the flow resumes at step 2.
- **A4 — Repeated filter violations (3 or more A3 failures on the same booking within 24 hours):** The review is held as `Pending Moderation` and sent to UC-11, and the student is told it will be checked by a moderator.
- **A5 — Personal data in the comment (step 4):** Phone numbers, email addresses, and social handles are detected and masked automatically (e.g. `09•• ••• •••`). The student is shown the masked text before it is published.
- **A6 — Ratings only, no comment (step 2):** This is allowed. The Content Filter is skipped, and the flow continues at step 5.
- **A7 — Review window expired (more than 14 days):** The form is read-only, with the notice *"The review window for this session has closed."*
- **A8 — Mentor disputes a review (after step 7):** The mentor clicks **"Report review"**. The review stays visible while the report is queued to UC-11. Mentors cannot delete reviews.

**Content Filter Rules**

1. The filter normalizes the text first: lowercase, Vietnamese diacritics removed, leetspeak mapped (`@→a`, `0→o`, `1→i`, `$→s`), and repeated characters collapsed.
2. It matches the normalized text against a team-maintained Vietnamese and English blocklist, using whole-word matching to avoid false positives such as *"class"* or *"assessment"*.
3. It flags targeted insults: a second-person pronoun followed by a blocklisted term within 3 tokens.
4. The filter runs **server-side**, and the same rules also run on the client for instant feedback. The client check is never trusted on its own.

**Special Requirements**

- One review per booking, enforced by a unique constraint on `booking_id`.
- The filter adds less than 50 ms of latency.
- The review text is never sent to the LLM for scoring.
- Ratings are integers from 1 to 5, and the averages are recalculated in the same transaction as the insert.
- Only a mentee who attended the booking can write its review (RLS).

**Prototype Screens**

![UC-08 — Main 1: rate clarity, patience and punctuality, and add a comment](../analysis-and-design/screenshots/uc-08/01-main-rate-session.png)
*UC-08 — Main 1: rate clarity, patience and punctuality, and add a comment*

![UC-08 — Main 2–3: review stored, mentor average recalculated, badge awarded](../analysis-and-design/screenshots/uc-08/02-main-submitted.png)
*UC-08 — Main 2–3: review stored, mentor average recalculated, badge awarded*

![UC-08 — Alt 1a: booking not completed yet, so the review form is disabled](../analysis-and-design/screenshots/uc-08/03-alt-1a-not-completed.png)
*UC-08 — Alt 1a: booking not completed yet, so the review form is disabled*

![UC-08 — Alt 2a: a review already exists, so the existing review is shown read-only](../analysis-and-design/screenshots/uc-08/04-alt-2a-duplicate.png)
*UC-08 — Alt 2a: a review already exists, so the existing review is shown read-only*

![UC-08 — Alt: comment breaks community guidelines; inline "Please rephrase" error and Submit disabled](../analysis-and-design/screenshots/uc-08/05-alt-profanity-blocked.png)
*UC-08 — Alt: comment breaks community guidelines; inline "Please rephrase" error and Submit disabled*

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

![UC-09 — Main (student): study hours, flashcard recall, mastered topics, upcoming sessions and confidence trend](../analysis-and-design/screenshots/uc-09/01-main-student-progress.png)
*UC-09 — Main (student): study hours, flashcard recall, mastered topics, upcoming sessions and confidence trend*

![UC-09 — Main (mentor): teaching hours, rating, mentee retention and feedback trend](../analysis-and-design/screenshots/uc-09/02-main-mentor-analytics.png)
*UC-09 — Main (mentor): teaching hours, rating, mentee retention and feedback trend*

![UC-09 — Alt 1a: no study history yet, so an empty state offers "Find your first mentor"](../analysis-and-design/screenshots/uc-09/03-alt-1a-no-data.png)
*UC-09 — Alt 1a: no study history yet, so an empty state offers "Find your first mentor"*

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

![UC-10 — Main 1: queue, document viewer from private storage, and a claims-vs-document checklist](../analysis-and-design/screenshots/uc-10/01-main-review-documents.png)
*UC-10 — Main 1: queue, document viewer from private storage, and a claims-vs-document checklist*

![UC-10 — Main 2: approved, so the verified badge is enabled and the mentor is notified](../analysis-and-design/screenshots/uc-10/02-main-approved.png)
*UC-10 — Main 2: approved, so the verified badge is enabled and the mentor is notified*

![UC-10 — Alt 2a: reject modal with a mandatory reason and message; the empty message shows a validation error](../analysis-and-design/screenshots/uc-10/03-alt-2a-reject-with-reason.png)
*UC-10 — Alt 2a: reject modal with a mandatory reason and message; the empty message shows a validation error*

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

![UC-11 — Main 1: reports queue sorted by severity, with context and Warn / Hide / Suspend actions](../analysis-and-design/screenshots/uc-11/01-main-reports-queue.png)
*UC-11 — Main 1: reports queue sorted by severity, with context and Warn / Hide / Suspend actions*

![UC-11 — Main 2: item hidden, the action logged and the owner notified](../analysis-and-design/screenshots/uc-11/02-main-item-hidden.png)
*UC-11 — Main 2: item hidden, the action logged and the owner notified*

![UC-11 — Alt 1a: no reports, so the queue shows an empty state](../analysis-and-design/screenshots/uc-11/03-alt-1a-no-reports.png)
*UC-11 — Alt 1a: no reports, so the queue shows an empty state*

![UC-11 — Main 3: edit the course catalogue (code, name, department) and retire an old code](../analysis-and-design/screenshots/uc-11/04-main-edit-catalogue.png)
*UC-11 — Main 3: edit the course catalogue (code, name, department) and retire an old code*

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
