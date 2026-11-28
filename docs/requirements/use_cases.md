# User Descriptions & Use Cases
Performed: Duc Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex
## Mentora - Actors, Profiles, Tasks & Workflows
Performed: Duc Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

**Course:** CSC13002 - Introduction to Software Engineering (24C04)
**Author:** Duc Nguyen
**Review:** pending team review for PA3
**Edit:** Codex assisting Hao Lam (PA3); Dat Nguyen, Tri Le (source)
**Version:** 2.0 (PA3)
**Date:** 2026-11-14

---

## 1. User Descriptions
Performed: Duc Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

### 1.1 Actors Overview
Performed: Duc Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Mentora serves three primary actors. Two of them are end users (Student/Mentee and Peer Mentor) who interact directly with the platform daily; the third (Administrator) operates backstage to keep the credential and course data trustworthy.

```mermaid
flowchart LR
    subgraph External ["External Actors"]
        S["Student / Mentee<br>(Primary)"]
        T["Peer Mentor / Tutor<br>(Primary)"]
        A["Platform Administrator<br>(Secondary)"]
        G["External Services (OAuth / LLM / Storage)<br>(Supporting System)"]
    end

    S -->|uses| P["Mentora Platform"]
    T -->|uses| P
    A -->|manages| P
    G <-->|SSO, bounded AI assistance,<br>protected files| P
```

| ID | Actor | Type | Summary |
| :--- | :--- | :--- | :--- |
| **AC-1** | Student / Mentee | Primary | Student in grades 10-12 (cấp 3) or at university seeking subject guidance, exam prep, and study materials from verified peer mentors. |
| **AC-2** | Peer Mentor / Tutor | Primary | High-achieving university student or top high-school student who showcases credentials, defines a mentorship scope, delivers 1-on-1 sessions, and earns reputation. |
| **AC-3** | Platform Administrator | Secondary | System manager who verifies academic credentials, supervises community standards, and maintains the global course catalogue. |
| **AC-4** | External Services (OAuth, LLM, Storage) | Supporting System | External services providing target SSO, bounded AI assistance and object storage; not invoked by the local booking demo. |

### 1.2 Persona: Minh Tran — Student / Mentee (AC-1)
Performed: Duc Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

| Attribute | Description |
| :--- | :--- |
| **Name / Age** | Minh Tran, 17 |
| **Role** | Grade 12 student (cấp 3) at a high school in TP.HCM |
| **Account** | `minhtran2009@gmail.com` (illustrative personal Google account; permitted by the open-account policy) |
| **Context** | Preparing for the high-school graduation exam in Math and Physics, plus midterm/final tests across subjects. Previous attempts at self-study with generic AI chatbots left him copying answers without understanding them. |
| **Goals** | (1) Find a peer mentor who already mastered the exact same subject and syllabus, (2) book a session without scheduling back-and-forth, (3) retain concepts after the session instead of re-reading notes. |
| **Frustrations** | Expensive private tutors who don't know his school's syllabus; group study with mismatched pacing; AI tools that hand over finished homework solutions. |
| **Technical proficiency** | High — fluent with web apps, Google Calendar, and Discord; primarily uses a laptop for study and a mobile phone for browsing and calendar checks. |
| **Access environment** | Responsive web app on Chrome (laptop, 1440x900) and Safari (mobile); expects FCP < 1.5s and ≤ 3 clicks from a match card to a confirmed booking. |
| **Success criteria** | Booked a compatible mentor in one sitting; left the session with a 3-day study plan and 3–5 flashcards. |

### 1.3 Persona: An Pham — University Student / Mentee (AC-1)
Performed: Duc Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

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
Performed: Duc Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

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
Performed: Duc Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

| Attribute | Description |
| :--- | :--- |
| **Name / Age** | Thao Le, 27 (teaching assistant / platform operator) |
| **Role** | Platform Administrator responsible for trust & safety |
| **Account** | Admin-privileged account with role-based access control (separate dashboard). |
| **Context** | Keeps the platform credible before and during the midterm deployment window. |
| **Goals** | (1) Verify mentor transcripts and certificates, (2) approve or reject reported content, (3) maintain the global course catalogue, (4) monitor platform metrics (signups, bookings, session completion). |
| **Frustrations** | Unverified tutors inflating credentials, outdated course codes, unresolved reports lingering during exam weeks. |
| **Technical proficiency** | High — operates web admin tooling and dashboards daily. |
| **Access environment** | Desktop-first admin console; UI targeting WCAG 2.2 AA (conformance not yet certified). |
| **Success criteria** | Credential review turnaround < 24 hours; unverified profiles never display a verified badge; pending profiles are clearly labeled. |

### 1.6 User Environment
Performed: Duc Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

| Dimension | Specification |
| :--- | :--- |
| **Client** | Responsive web application (Next.js 16, React 19, Tailwind CSS 4, TypeScript); no native install required. Exact installed versions are in the source lockfiles. |
| **Viewports** | Desktop 1440x900 / 1920x1080; mobile (Chrome, Safari). |
| **Browsers** | Chrome, Safari, Firefox, Edge (latest two versions). |
| **Connectivity** | School/campus Wi-Fi or 4G; pages must reach FCP < 1.5 s via edge CDN (target; not established by local PA3 tests). |
| **Accounts** | Target Google SSO accepts personal and school-issued accounts without a university-domain gate. Local PA3 uses synthetic demo identities only. |
| **Sessions** | Two-person shared text/whiteboard workspace; no audio/video capture. Legacy Meet integration remains a future product decision, not a PA3 demo feature. |
| **AI** | Meowtor assists matching, study briefs, formatting and post-session revision; it does not replace human teaching. Latency values are product targets, not measured PA3 results. |
| **Accessibility** | WCAG 2.2 AA target color contrast, readable typography, full keyboard navigation. |

### 1.7 User Tasks Summary
Performed: Duc Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

| ID | Actor | Task | Priority |
| :--- | :--- | :--- | :--- |
| T-1 | Student | Sign in with a Google account under the open personal/school-account policy | Must |
| T-2 | Student | Search and filter mentors by subject, school level, and course code | Must |
| T-3 | Student | Review compatibility cards and open a match | Must |
| T-4 | Student | Draft a study brief with Meowtor and request a slot | Must |
| T-5 | Student | Join the private study room and collaborate on the shared notepad | Must |
| T-6 | Student | Use Meowtor formatting and revision-tag shortcuts during study | Should |
| T-7 | Student | Review generated summary, study plan, and flashcards | Must |
| T-8 | Student | Rate the mentor after a completed session | Must |
| T-9 | Student | Track study hours, mastered topics, and upcoming sessions | Should |
| T-10 | Student | Bookmark and download course resources | Could |
| T-11 | Mentor | Publish mentorship scope, credentials, and availability | Must |
| T-12 | Mentor | Publish availability and review confirmed learner bookings | Must |
| T-13 | Mentor | Run the session and submit wrap-up notes | Must |
| T-14 | Mentor | Upload cheatsheets and past-exam walkthroughs | Should |
| T-15 | Mentor | Monitor rating, badges, and teaching analytics | Should |
| T-16 | Admin | Verify mentor credentials and certificates | Must |
| T-17 | Admin | Moderate reported content and profiles | Should |
| T-18 | Admin | Maintain the global course catalogue | Must |
| T-19 | Admin | Review platform metrics | Could |

---

## 2. User Flows
Performed: Duc Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

### 2.1 Flow A — Student: Discover, Book, Learn & Retain
Performed: Duc Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

```mermaid
flowchart LR
    A1["Discover<br>Sign in; choose level;<br>match by subject or course"] --> A2["Book<br>Study brief; slot;<br>resolve conflicts"]
    A2 --> A3["Learn and retain<br>Private session; summary;<br>flashcards; review"]
```

### 2.2 Flow B — Mentor: Publish Scope, Review & Deliver
Performed: Duc Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

```mermaid
flowchart LR
    B1["Publish<br>Profile; credentials;<br>scope; availability"] --> B2["Review and teach<br>Review brief; confirmed slot;<br>run private session"]
    B2 --> B3["Reflect and share<br>Submit notes; receive review;<br>upload resources"]
```

### 2.3 Flow C — Administrator: Verify & Moderate
Performed: Duc Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

```mermaid
flowchart LR
    C1["Verify mentors<br>Review credentials;<br>approve or reject"] --> C2["Maintain trust<br>Moderate reports;<br>update catalogue"]
    C2 --> C3["Monitor progress<br>Signups; bookings;<br>session completion"]
```

---

## PA3 scope and evidence status
Performed: Duc Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

This document specifies the complete intended product. Only the Session Booking & Availability functional group is implemented end to end for this PA3 increment: React/Next.js UI, Python FastAPI logic, and PostgreSQL persistence. It covers future availability publication, learner slot holds, confirmation, participant-only booking lists, cancellation and calendar-file export. The local implementation uses synthetic demo identities with HTTP-only session cookies. It does not implement Google OAuth, Supabase hosting, Google Meet creation, email delivery, external calendar synchronization, live collaboration or AI inference.

All screenshots labeled **UI prototype** illustrate intended behavior and alternative states; they are not evidence of backend implementation. UC-03 screenshots show the actual local booking implementation. The prototype gallery is available at `/pa3-prototypes?uc=UC-01&state=main`, with `state=alternative` showing the alternate screen. Prototype interactions use local state. Provider names, security and latency statements below are target requirements unless verified separately in the implementation report.

**Reconciled PA3 policy:** Vision §1.2/§5.1 and the current project plan accept personal and school-issued Google accounts without a university-domain gate, consistent with the high-school audience. Mentor qualification verification and admin privileges remain separate. Legacy Meet/Socratic-chat wording is superseded for workspace prototypes by the private text/whiteboard and non-teaching study-assistant requirements. Real Google OAuth remains unimplemented in the local booking demo. This is a documented product-policy reconciliation, not organizer approval or completed human peer review.

## 3. Use Case Model
Performed: Duc Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

### 3.1 System boundary and actor relationships
Performed: Duc Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

The following Mermaid flowchart uses rounded use-case nodes inside the system boundary. Solid lines associate actors with goals. Dotted labeled edges distinguish actor generalization and the optional review extension. Sign-in is a precondition for protected goals, not an artificial include relationship that would repeat login on every action.

```mermaid
flowchart LR
    U["Registered user"]
    S["Student / Mentee (AC-1)"]
    T["Peer Mentor (AC-2)"]
    A["Administrator (AC-3)"]
    O["Google OAuth (supporting)"]
    L["LLM provider (supporting)"]
    R["Object storage (supporting)"]
    S -.->|generalization| U
    T -.->|generalization| U
    A -.->|generalization| U
    subgraph SYS["Mentora system boundary"]
        UC01(["UC-01 Sign in and onboard"])
        UC02(["UC-02 Discover and match mentor"])
        UC03(["UC-03 Book and manage session"])
        UC04(["UC-04 Collaborate in study workspace"])
        UC05(["UC-05 Complete session and revise"])
        UC06(["UC-06 Publish mentor profile and scope"])
        UC07(["UC-07 Share and access course resources"])
        UC08(["UC-08 Rate and review mentor"])
        UC09(["UC-09 Track study progress"])
        UC10(["UC-10 Verify mentor credentials"])
        UC11(["UC-11 Moderate content and catalogue"])
    end
    U --- UC01
    S --- UC02
    S --- UC03
    T --- UC03
    S --- UC04
    T --- UC04
    S --- UC05
    T --- UC05
    T --- UC06
    S --- UC07
    T --- UC07
    S --- UC08
    S --- UC09
    T --- UC09
    A --- UC10
    A --- UC11
    O --- UC01
    L --- UC02
    L --- UC03
    L --- UC04
    L --- UC05
    R --- UC06
    R --- UC07
    R --- UC10
    UC08 -.->|"extend: optional feedback after completion"| UC05
```

The UC-08 extension point occurs after UC-05 has saved a completed session. Review is optional and does not block completion. External actor associations describe intended integrations; the local booking demo does not contact them. Mentor and learner are roles that one account may hold; administrator privileges are granted explicitly rather than selected by ordinary onboarding.

### 3.2 Use-case index
Performed: Duc Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

| ID | Use-case name | Primary actor(s) | Vision functional groups | PA3 evidence |
| :--- | :--- | :--- | :--- | :--- |
| UC-01 | Sign in and onboard | Student, Mentor, Administrator | 5.1 | UI prototype; demo-account substitute for local booking |
| UC-02 | Discover and match a peer mentor | Student | 5.2, 5.5 | UI prototype |
| UC-03 | Book and manage a conflict-free session | Student, Mentor | 5.3, pre-session part of 5.5 | Working local booking group; manual study brief |
| UC-04 | Collaborate in the private study workspace | Student, Mentor | 5.4, in-workspace part of 5.5 | UI prototype |
| UC-05 | Complete session and generate revision assets | Student, Mentor | 5.6, post-session part of 5.5 | UI prototype |
| UC-06 | Publish mentor profile, scope and availability | Mentor | 5.1, 5.2, 5.3 | Profile UI prototype; availability publication works in booking |
| UC-07 | Share and access course resources | Mentor, Student | 5.9 | UI prototype |
| UC-08 | Rate and review mentor | Student | 5.7 | UI prototype |
| UC-09 | Track study progress | Student, Mentor | 5.8 | UI prototype |
| UC-10 | Verify mentor credentials | Administrator | 5.1, 5.2 | UI prototype |
| UC-11 | Moderate content and manage catalogue | Administrator | 5.1, 5.9 | UI prototype |

## 4. Detailed Use-Case Specifications
Performed: Duc Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

### UC-01: Sign in and onboard
Performed: Duc Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

| Field | Specification |
| :--- | :--- |
| **Use-case ID** | UC-01 |
| **Use-case name** | Sign in and onboard |
| **Actor(s)** | Student (AC-1), Mentor (AC-2), Administrator (AC-3) |
| **Supporting actors** | Google OAuth (target integration) |
| **Description** | Authenticate the user, establish a secure session and route to the authorized role dashboard. First-time users complete their learner/mentor profile; admin privileges are assigned separately. |
| **Preconditions** | User has a Google account and can reach the identity provider; personal and school-issued accounts are eligible without a university-domain gate. Local PA3 rehearsal instead offers three seeded synthetic identities. |
| **Trigger** | User opens Mentora and selects sign in. |
| **Postconditions — success** | Authenticated user record and role are available; an HTTP-only session cookie is issued; the authorized dashboard is displayed. |
| **Postconditions — failure** | No unauthorized role or active session is created; the user receives a retry or support path. |

**Basic flow / main success scenario**

| Step | Actor action | System response |
| :---: | :--- | :--- |
| 1 | Select Sign in with Google. | Start an OAuth request with state/CSRF protection. |
| 2 | Choose an account and grant required consent. | Verify the provider response and locate the account. |
| 3 | For first login, enter display name and choose learner or mentor. | Validate required fields; persist profile and approved role. |
| 4 | Continue. | Issue the secure session and show the role dashboard. |

**Alternative and exception flows**

- 2a. Consent denied or provider unreachable: show sign-in failure with Retry; return to step 1 without a session.
- 2b. Expired/invalid OAuth state or token: reject the response and start a fresh sign-in.
- 2c. Suspended account: deny access and show the support route; do not issue a session.
- 3a. Missing profile field: preserve entered values, mark invalid inputs and resume step 3.
- 3b. Ordinary user requests admin: deny self-elevation; an authorized administrator must assign this role.
- 4a. Existing account: skip onboarding and route using its saved role.
- 4b. Session expires later or user logs out: clear/revoke session and return to sign-in; protected requests receive unauthorized status.

**Special requirements**

Production authentication must use HTTP-only cookies, CSRF protection, server-side role checks and HTTPS. The local demo account selector is explicitly a development substitute and must be disabled before hosting publicly.

**Prototype / implementation screen evidence**

**UI prototype:** `/pa3-prototypes?uc=UC-01&state=main` and `state=alternative`. Screens show intended main-flow and alternative-flow states. Additional failures listed above follow the same error, retry or denied-access pattern and remain specified requirements.

![UC-01 main-flow UI prototype](../analysis-and-design/screenshots/pa3/uc-01-main.png)

![UC-01 alternative-flow UI prototype](../analysis-and-design/screenshots/pa3/uc-01-alt.png)

---

### UC-02: Discover and match a peer mentor
Performed: Duc Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

| Field | Specification |
| :--- | :--- |
| **Use-case ID** | UC-02 |
| **Use-case name** | Discover and match a peer mentor |
| **Actor(s)** | Student (AC-1) |
| **Supporting actors** | LLM provider for compatibility explanation (target) |
| **Description** | Find mentors whose subjects, syllabus coverage, scope and availability match the learner goal; inspect transparent compatibility rationale before booking. |
| **Preconditions** | User is authenticated; mentor catalogue is available. Matching does not require a successful AI response to show ordinary search results. |
| **Trigger** | Learner opens Discover or enters a course/subject. |
| **Postconditions — success** | Matching mentor cards and profile details are displayed; the learner may proceed to UC-03. |
| **Postconditions — failure** | No private credentials or false verification badge is exposed; search terms remain available for correction. |

**Basic flow / main success scenario**

| Step | Actor action | System response |
| :---: | :--- | :--- |
| 1 | Enter subject/course code and learning goal. | Search public mentor profiles and relevant syllabus tags. |
| 2 | Apply school level, verified status, rating and availability filters. | Update results and applied-filter summary. |
| 3 | Browse mentor cards. | Show scope, badge status, availability and compatibility rationale. |
| 4 | Open a profile. | Display mentoring boundaries, public credentials summary and reviews. |
| 5 | Choose Book this mentor. | Open UC-03 with the selected mentor. |

**Alternative and exception flows**

- 2a. No results: show a clear empty state, keep search terms and offer Clear filters.
- 2b. Invalid or overlong query: explain allowed input before searching.
- 3a. AI timeout or malformed response: show normal filtered results with compatibility explanation unavailable; offer retry.
- 3b. Pending credential verification: label the profile pending and never show a verified badge.
- 4a. Profile removed/suspended or changed while browsing: refresh results and explain why booking is unavailable.
- 5a. Selected availability was taken: UC-03 refreshes slots and asks for a different time.

**Special requirements**

Only public mentor data is searchable. Compatibility is a suggestion, not a verified guarantee. Search latency and catalogue-size goals require separate measurement; the prototype does not prove them.

**Prototype / implementation screen evidence**

**UI prototype:** `/pa3-prototypes?uc=UC-02&state=main` and `state=alternative`. Screens show intended main-flow and alternative-flow states. Additional failures listed above follow the same error, retry or denied-access pattern and remain specified requirements.

![UC-02 main-flow UI prototype](../analysis-and-design/screenshots/pa3/uc-02-main.png)

![UC-02 alternative-flow UI prototype](../analysis-and-design/screenshots/pa3/uc-02-alt.png)

---

### UC-03: Book and manage a conflict-free session
Performed: Duc Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

| Field | Specification |
| :--- | :--- |
| **Use-case ID** | UC-03 |
| **Use-case name** | Book and manage a conflict-free session |
| **Actor(s)** | Student (AC-1), Mentor (AC-2) |
| **Supporting actors** | External calendar / Meet services and optional brief assistant are future integrations, not called by PA3 |
| **Description** | Let a mentor publish availability and a learner reserve a future session, save a study brief, view the booking and cancel it without double-booking. |
| **Preconditions** | Mentor has published a future slot. Learner is authenticated. PA3 uses a seeded synthetic account; server derives account and role from its HTTP-only session cookie. |
| **Trigger** | Mentor publishes availability or learner selects an available slot. |
| **Postconditions — success** | Exactly one confirmed booking is persisted for the selected slot; only its learner and assigned mentor can view it. Cancellation preserves history and releases the slot. |
| **Postconditions — failure** | No conflicting or unauthorized booking is saved; an expired/foreign hold produces a visible conflict and refreshed availability. |

**Basic flow / main success scenario**

| Step | Actor action | System response |
| :---: | :--- | :--- |
| 1 | Mentor enters a future start time and publishes a 60-minute slot. | Validate role, future time and non-overlap; persist the availability. |
| 2 | Learner selects a free future slot. | Acquire a database row lock and create a learner-owned hold expiring after ten minutes. |
| 3 | Enter a topic and optional questions in the study brief. | Validate topic length and notes length; display selected time and remaining hold. |
| 4 | Confirm booking. | Recheck slot/hold in a database transaction; save one confirmed booking and clear the hold. |
| 5 | Refresh or return to My bookings. | Load the saved booking from PostgreSQL using participant-only access. |
| 6 | Download calendar file, if desired. | Return an ICS file for the confirmed booking; no email, Meet link or external calendar sync is claimed. |

**Alternative and exception flows**

- 1a. Learner attempts to publish: reject with forbidden status; only mentors can publish.
- 1b. Past/invalid time or overlapping mentor availability: reject with validation/conflict feedback; preserve form input.
- 2a. Another learner holds or has booked the slot: reject with conflict; refresh choices and return to step 2.
- 2b. Slot no longer exists or is in the past: mark it unavailable and ask for another slot.
- 3a. Topic is blank/too short/too long or notes exceed the limit: explain the invalid field; do not save.
- 4a. Hold expires or belongs to another learner: reject; select and hold an available slot again.
- 4b. Concurrent or repeated confirmation: a row lock and unique confirmed-booking constraint allow one booking; subsequent requests report conflict.
- 4c. API/database/network failure: show failure; keep study-brief input, refresh saved bookings before retrying an uncertain submission.
- 5a. Another learner guesses a booking ID: return no record; prevent read, calendar export and cancellation.
- 5b. Session expired: require sign-in again; existing persisted booking remains unchanged.
- 5c. Learner cancels a future booking: request confirmation, save Cancelled, retain history and release the slot; repeated cancellation is harmless.
- 5d. Learner keeps the session after opening cancellation confirmation: return without changing it.
- 5e. Mentor attempts cancellation, or learner attempts to cancel a past session: reject according to the local API policy.
- 6a. Booking was cancelled before export: no confirmed calendar file is available.

**Special requirements**

The implemented stack is React/Next.js, Python FastAPI and PostgreSQL with row-level policies on bookings. Slot state refreshes every ten seconds; final conflict checks are transactional, not browser-only. Calendar export is an ICS download. Google SSO, notifications, Meet generation and external calendar synchronization remain target product capabilities. Tests must separately verify contention, participant isolation, cancellation and persistence.

**Prototype / implementation screen evidence**

The following are screenshots of the implemented local booking group, not provider-integrated production screens. The manual brief, demo sign-in, local calendar download and stated limits are visible in the UI.

![Actual local booking: selected slot and server-backed hold](../analysis-and-design/screenshots/pa3/booking-held.png)

![Actual local booking: confirmed persisted session](../analysis-and-design/screenshots/pa3/booking-confirmed.png)

![Actual local booking: cancelled record and released slot](../analysis-and-design/screenshots/pa3/booking-cancelled.png)

---

### UC-04: Collaborate in the private study workspace
Performed: Duc Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

| Field | Specification |
| :--- | :--- |
| **Use-case ID** | UC-04 |
| **Use-case name** | Collaborate in the private study workspace |
| **Actor(s)** | Student (AC-1), Mentor (AC-2) |
| **Supporting actors** | LLM provider for optional formatting only (target) |
| **Description** | Use a two-person shared text/code/math workspace and whiteboard during human-led peer mentoring. Meowtor supports formatting and revision tags, not homework solving. |
| **Preconditions** | User is an authorized participant of a confirmed session; the workspace is open for the session. |
| **Trigger** | Participant opens the study workspace from a confirmed session. |
| **Postconditions — success** | Notes, whiteboard content and revision tags are saved with participant ownership and available for UC-05. |
| **Postconditions — failure** | Unauthorized users receive no session content; unsaved edits are identified for recovery rather than silently overwritten. |

**Basic flow / main success scenario**

| Step | Actor action | System response |
| :---: | :--- | :--- |
| 1 | Open the session workspace. | Check participant access and show notes, whiteboard and presence. |
| 2 | Learner describes the question; mentor guides the discussion. | Display a shared text/code/math editor and whiteboard. |
| 3 | Edit notes or draw an explanation. | Synchronize authorized changes and indicate save/sync state. |
| 4 | Optionally mark #quiz or #flashcard content, or request formatting. | Store revision tags; format written content without teaching or solving homework. |
| 5 | Choose End session. | Save workspace content and continue to UC-05. |

**Alternative and exception flows**

- 1a. User is not a session participant or session is unavailable: deny access without exposing content.
- 1b. Peer has not joined: show waiting state; allow permitted local preparation.
- 3a. Connection drops: show offline/unsaved status and offer reconnection; preserve recoverable local edits.
- 3b. Concurrent edit conflict: show a conflict/recovery state; do not silently overwrite another participant.
- 3c. Drawing unavailable or user cannot drag: provide text/keyboard alternatives and retain existing notes.
- 4a. AI unavailable or request is unsafe/asks for homework answers: explain the limitation; keep human collaboration usable.
- 5a. Save fails: keep the workspace open, identify unsaved work and offer retry/export before ending.

**Special requirements**

No audio/video recording or transcription is performed by this workspace. Live synchronization and whiteboard persistence are target requirements illustrated by UI prototypes, not working PA3 backend features. Participant-only access, recoverable edits and accessible drawing alternatives must be verified when implemented.

**Prototype / implementation screen evidence**

**UI prototype:** `/pa3-prototypes?uc=UC-04&state=main` and `state=alternative`. Screens show intended main-flow and alternative-flow states. Additional failures listed above follow the same error, retry or denied-access pattern and remain specified requirements.

![UC-04 main-flow UI prototype](../analysis-and-design/screenshots/pa3/uc-04-main.png)

![UC-04 alternative-flow UI prototype](../analysis-and-design/screenshots/pa3/uc-04-alt.png)

---

### UC-05: Complete session and generate revision assets
Performed: Duc Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

| Field | Specification |
| :--- | :--- |
| **Use-case ID** | UC-05 |
| **Use-case name** | Complete session and generate revision assets |
| **Actor(s)** | Mentor (AC-2), Student (AC-1) |
| **Supporting actors** | LLM provider (target) |
| **Description** | Close the human-led session, preserve its notes, then generate a concept summary, three-day study plan, diagnostic quiz and flashcards from authorized written content. |
| **Preconditions** | An authorized participant has a session to complete; session notes or wrap-up notes may be supplied. Only permitted written content is sent for generation. |
| **Trigger** | Participant chooses End session and reviews the wrap-up. |
| **Postconditions — success** | Session is completed and notes retained. Valid generated assets are linked to that session; the learner can self-test and optionally proceed to UC-08. |
| **Postconditions — failure** | Completion and notes remain saved even if AI generation fails; no invented success state or unusable output is presented as complete. |

**Basic flow / main success scenario**

| Step | Actor action | System response |
| :---: | :--- | :--- |
| 1 | Review the saved notes and submit wrap-up. | Validate participant access; save session as completed independently of AI. |
| 2 | Request revision assets from authorized notes. | Generate a summary and three-day plan, three to five diagnostic questions and flashcards. |
| 3 | Inspect the generated assets. | Show each asset with its session source and an AI-generated label. |
| 4 | Answer quiz questions and flip/rate flashcards. | Show answer feedback and record permitted revision progress. |
| 5 | Optionally choose Leave a review. | Open the optional UC-08 extension; otherwise return to session history. |

**Alternative and exception flows**

- 1a. No notes: request a short wrap-up or finish without generation; do not fabricate a summary.
- 1b. Completion/save fails: preserve text and retry; do not show Completed prematurely.
- 2a. AI timeout, rate limit or provider failure: retain completed session and offer Retry generation.
- 2b. Invalid/malformed/irrelevant output: reject it and offer retry; show no invented generated assets.
- 2c. Repeated generation request: reuse or version assets safely; avoid duplicate progress/reward events.
- 3a. Learner spots an incorrect generated statement: flag/correct it and seek mentor clarification; AI is not authoritative.
- 4a. User leaves before finishing quiz: retain supported progress and permit return; incomplete questions do not count as mastered.
- 5a. Review already exists or learner skips it: show existing feedback or return to history; completion is unaffected.

**Special requirements**

AI output is grounded in written session notes and remains labeled. Generation must not require audio/video capture or replace human teaching. Provider latency, safe content, structured output and privacy need behavioral verification; prototypes alone do not establish these properties.

**Prototype / implementation screen evidence**

**UI prototype:** `/pa3-prototypes?uc=UC-05&state=main` and `state=alternative`. Screens show intended main-flow and alternative-flow states. Additional failures listed above follow the same error, retry or denied-access pattern and remain specified requirements.

![UC-05 main-flow UI prototype](../analysis-and-design/screenshots/pa3/uc-05-main.png)

![UC-05 alternative-flow UI prototype](../analysis-and-design/screenshots/pa3/uc-05-alt.png)

---

### UC-06: Publish mentor profile, scope and availability
Performed: Duc Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

| Field | Specification |
| :--- | :--- |
| **Use-case ID** | UC-06 |
| **Use-case name** | Publish mentor profile, scope and availability |
| **Actor(s)** | Mentor (AC-2) |
| **Supporting actors** | Administrator (AC-3) for verification; object storage for credentials (target) |
| **Description** | Publish a truthful mentor profile describing subjects, teaching boundaries, credentials and open hours, then request credential verification. |
| **Preconditions** | Mentor is authenticated and authorized to edit their own profile. |
| **Trigger** | Mentor opens Edit mentor profile. |
| **Postconditions — success** | Profile and permitted availability are saved; verification status is Pending until UC-10 approves it. Public profile does not expose private credential documents. |
| **Postconditions — failure** | Invalid data is not published; draft inputs are retained and no verified badge is awarded. |

**Basic flow / main success scenario**

| Step | Actor action | System response |
| :---: | :--- | :--- |
| 1 | Enter biography, course coverage and what is in/out of mentoring scope. | Validate required fields and display a public-profile preview. |
| 2 | Attach required credential documents. | Validate file metadata and upload through protected storage. |
| 3 | Add future availability. | Check valid times and overlaps; save permitted slots. |
| 4 | Submit profile for verification. | Persist profile with Pending status and create a verification request. |
| 5 | Inspect the published preview. | Show public scope, availability and pending status while credentials remain private. |

**Alternative and exception flows**

- 1a. Required fields missing or invalid: mark fields and preserve draft.
- 1b. User tries to edit another mentor: deny access.
- 2a. Unsupported/oversized credential or upload failure: explain error; retry without publishing an incomplete verification request.
- 3a. Past or overlapping availability: reject conflicting times and preserve the rest of the draft.
- 4a. Existing request is pending: show its status instead of creating duplicate requests.
- 4b. Previously rejected credentials: show the reason and permit corrected resubmission.
- 4c. Saving fails or session expires: retain recoverable draft and require retry/sign-in; do not claim publication.

**Special requirements**

Badge status comes only from administrator verification. File access must be limited to the mentor and authorized reviewers. The local PA3 booking screen implements availability publication; the broader profile/credential flow is a UI prototype.

**Prototype / implementation screen evidence**

**UI prototype:** `/pa3-prototypes?uc=UC-06&state=main` and `state=alternative`. Screens show intended main-flow and alternative-flow states. Additional failures listed above follow the same error, retry or denied-access pattern and remain specified requirements.

![UC-06 main-flow UI prototype](../analysis-and-design/screenshots/pa3/uc-06-main.png)

![UC-06 alternative-flow UI prototype](../analysis-and-design/screenshots/pa3/uc-06-alt.png)

---

### UC-07: Share and access course resources
Performed: Duc Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

| Field | Specification |
| :--- | :--- |
| **Use-case ID** | UC-07 |
| **Use-case name** | Share and access course resources |
| **Actor(s)** | Mentor (AC-2) for upload; Student (AC-1) for browse/download |
| **Supporting actors** | Object storage such as Cloudflare R2 (target) |
| **Description** | Let mentors publish course-tagged PDF study materials and learners search, preview and download relevant resources. |
| **Preconditions** | Uploader is an authenticated mentor with a published profile; learner has access to the resource catalogue. Uploads are permitted PDF files up to the documented 50 MB limit. |
| **Trigger** | Mentor chooses Upload resource or learner opens the resource library. |
| **Postconditions — success** | Validated resource metadata links to a stored object, or an authorized learner receives the selected resource. Download/upvote events use the agreed deduplication policy. |
| **Postconditions — failure** | Invalid or failed uploads do not create a public broken resource record; inaccessible files remain protected. |

**Basic flow / main success scenario**

| Step | Actor action | System response |
| :---: | :--- | :--- |
| 1 | Mentor selects a PDF and enters title, course/week and topic. | Validate metadata, file type, size and uploader role. |
| 2 | Confirm upload. | Issue a short-lived upload URL, store the object, then finalize resource metadata. |
| 3 | Learner searches by course/topic. | List available resources and applied filters. |
| 4 | Open a resource preview and select Download. | Check resource availability and return an authorized object/download URL. |
| 5 | Optionally bookmark or upvote. | Save one permitted user action and reflect its state. |

**Alternative and exception flows**

- 1a. Missing title/course, non-PDF or oversized file: reject with field/file feedback.
- 1b. Learner tries to upload as mentor: deny the action.
- 2a. Upload URL expires: obtain a new authorized URL and retry.
- 2b. Network/object-store failure: retry/resume when supported; do not publish unverified metadata.
- 2c. Object stored but finalization fails: retain recoverable state and clean unreferenced objects according to retention policy.
- 3a. No matching resources: show empty state and Clear filters.
- 4a. Resource removed/moderated or URL expired: explain unavailability and refresh/reissue if still authorized.
- 5a. Repeated bookmark/upvote: show existing state without duplicate credit; removal reverses only the current user action.

**Special requirements**

Use private credential storage separately from public study resources. Validate content and authorization on the server; client file checks alone are insufficient. Course resource backend, object storage and counters are target requirements represented by prototypes.

**Prototype / implementation screen evidence**

**UI prototype:** `/pa3-prototypes?uc=UC-07&state=main` and `state=alternative`. Screens show intended main-flow and alternative-flow states. Additional failures listed above follow the same error, retry or denied-access pattern and remain specified requirements.

![UC-07 main-flow UI prototype](../analysis-and-design/screenshots/pa3/uc-07-main.png)

![UC-07 alternative-flow UI prototype](../analysis-and-design/screenshots/pa3/uc-07-alt.png)

---

### UC-08: Rate and review mentor
Performed: Duc Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

| Field | Specification |
| :--- | :--- |
| **Use-case ID** | UC-08 |
| **Use-case name** | Rate and review mentor |
| **Actor(s)** | Student (AC-1) |
| **Supporting actors** | Mentor public profile / reputation service (target) |
| **Description** | Collect feedback from the actual learner of a completed session and update the mentor rating without duplicate reviews or reward events. |
| **Preconditions** | Learner is authenticated, owns the completed session and has not submitted a review for it. |
| **Trigger** | Learner chooses Leave a review after completion (UC-05 extension point). |
| **Postconditions — success** | One review is stored against the completed session; rating aggregates and configured reputation events are updated. |
| **Postconditions — failure** | No duplicate or unauthorized review is created; rejected content is explained. |

**Basic flow / main success scenario**

| Step | Actor action | System response |
| :---: | :--- | :--- |
| 1 | Open review form for the completed session. | Verify eligibility and show the mentor/session context. |
| 2 | Rate clarity, patience and punctuality from one to five; enter a comment. | Validate values and comment limits. |
| 3 | Submit feedback. | Persist a unique review for that learner/session and update aggregates. |
| 4 | View confirmation. | Display submitted review and refreshed reputation summary. |

**Alternative and exception flows**

- 1a. Session not completed or learner is not the participant: deny review and explain eligibility.
- 1b. Review already exists: display existing feedback instead of a second form.
- 2a. Missing/out-of-range rating or invalid comment: mark input and retain draft.
- 3a. Concurrent duplicate submit: return existing result without duplicate rating/reward events.
- 3b. Network failure: check saved review before retrying an uncertain submission.
- 3c. Abusive/private content violates moderation rules: reject or flag under agreed policy and explain next action.

**Special requirements**

One review per eligible session is enforced on the server. Reputation badge rules and Koban reward values remain explicit product decisions and must not be inferred from a prototype number.

**Prototype / implementation screen evidence**

**UI prototype:** `/pa3-prototypes?uc=UC-08&state=main` and `state=alternative`. Screens show intended main-flow and alternative-flow states. Additional failures listed above follow the same error, retry or denied-access pattern and remain specified requirements.

![UC-08 main-flow UI prototype](../analysis-and-design/screenshots/pa3/uc-08-main.png)

![UC-08 alternative-flow UI prototype](../analysis-and-design/screenshots/pa3/uc-08-alt.png)

---

### UC-09: Track study progress
Performed: Duc Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

| Field | Specification |
| :--- | :--- |
| **Use-case ID** | UC-09 |
| **Use-case name** | Track study progress |
| **Actor(s)** | Student (AC-1), Mentor (AC-2) |
| **Supporting actors** | None beyond internal analytics data |
| **Description** | View personal learning or mentoring activity, upcoming sessions, study hours and supported revision trends without exposing another user’s private data. |
| **Preconditions** | User is authenticated; history may be empty. |
| **Trigger** | User opens Analytics and selects a period. |
| **Postconditions — success** | An authorized dashboard shows available metrics with their time period and source, or a meaningful empty state. |
| **Postconditions — failure** | No fabricated measurements are shown as personal history; stale/error data is labeled. |

**Basic flow / main success scenario**

| Step | Actor action | System response |
| :---: | :--- | :--- |
| 1 | Open the analytics view. | Select the role-specific authorized dataset. |
| 2 | Choose a time range. | Aggregate completed sessions, permitted reviews and revision progress for that period. |
| 3 | Inspect metrics and upcoming sessions. | Show hours, topics and confidence/progress where source data supports them; mentor sees teaching/feedback trends. |
| 4 | Open a related session or revision item. | Navigate to the authorized underlying record. |

**Alternative and exception flows**

- 1a. No history: show zero/empty states and Find your first mentor or Publish availability.
- 2a. Invalid date range: explain the problem and retain previous valid selection.
- 2b. Source data delayed or aggregation unavailable: label stale data and offer retry rather than inventing totals.
- 3a. Only some sources exist: show available metrics and label unavailable ones.
- 4a. Record removed or not authorized: deny access and refresh the summary.

**Special requirements**

Show calculation basis and selected period. “Mastered” topics need an agreed evidence rule; a completed session alone does not prove mastery. Dashboard numbers in UI prototypes are synthetic.

**Prototype / implementation screen evidence**

**UI prototype:** `/pa3-prototypes?uc=UC-09&state=main` and `state=alternative`. Screens show intended main-flow and alternative-flow states. Additional failures listed above follow the same error, retry or denied-access pattern and remain specified requirements.

![UC-09 main-flow UI prototype](../analysis-and-design/screenshots/pa3/uc-09-main.png)

![UC-09 alternative-flow UI prototype](../analysis-and-design/screenshots/pa3/uc-09-alt.png)

---

### UC-10: Verify mentor credentials
Performed: Duc Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

| Field | Specification |
| :--- | :--- |
| **Use-case ID** | UC-10 |
| **Use-case name** | Verify mentor credentials |
| **Actor(s)** | Administrator (AC-3) |
| **Supporting actors** | Mentor applicant (AC-2); protected object storage (target) |
| **Description** | Review submitted credential evidence and approve or reject a verification request with an audit trail. |
| **Preconditions** | Authorized administrator is signed in; a pending request exists. Credential access is restricted to authorized reviewers. |
| **Trigger** | Administrator opens the verification queue. |
| **Postconditions — success** | Approval enables the verified badge; rejection retains no verified badge and records a reason. Applicant can see the outcome. |
| **Postconditions — failure** | No unreviewed credential is marked verified; failed or conflicting decisions leave a clear state. |

**Basic flow / main success scenario**

| Step | Actor action | System response |
| :---: | :--- | :--- |
| 1 | Select a pending request. | Display applicant context, credential metadata and protected document preview. |
| 2 | Inspect evidence and choose Approve. | Validate admin authority and ensure the request is still pending. |
| 3 | Confirm the decision. | Save Verified status and reviewer/time audit data; enable the public badge. |
| 4 | Return to the queue. | Remove the resolved request from pending items and show its recorded outcome. |

**Alternative and exception flows**

- 1a. Queue empty: display No pending requests.
- 1b. Non-admin requests credentials: deny access without exposing documents.
- 1c. Preview URL expired or file missing: retry protected access; do not approve unread evidence.
- 2a. Evidence unreadable, inconsistent or tampered: choose Reject, enter a mandatory reason, save Rejected and invite corrected resubmission.
- 2b. Missing rejection reason: block rejection and highlight the reason field.
- 3a. Another administrator already resolved the request: show the latest state and prevent overwriting it silently.
- 3b. Save/notification failure: preserve the decision audit state; distinguish an unsaved decision from a saved decision awaiting notification.

**Special requirements**

Every decision requires an audit entry and server-side admin authorization. Review-turnaround targets are operational goals, not measured PA3 results. Credential review is a UI prototype in this increment.

**Prototype / implementation screen evidence**

**UI prototype:** `/pa3-prototypes?uc=UC-10&state=main` and `state=alternative`. Screens show intended main-flow and alternative-flow states. Additional failures listed above follow the same error, retry or denied-access pattern and remain specified requirements.

![UC-10 main-flow UI prototype](../analysis-and-design/screenshots/pa3/uc-10-main.png)

![UC-10 alternative-flow UI prototype](../analysis-and-design/screenshots/pa3/uc-10-alt.png)

---

### UC-11: Moderate content and manage catalogue
Performed: Duc Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

| Field | Specification |
| :--- | :--- |
| **Use-case ID** | UC-11 |
| **Use-case name** | Moderate content and manage catalogue |
| **Actor(s)** | Administrator (AC-3) |
| **Supporting actors** | Reported content owner; reporting user (target notifications) |
| **Description** | Investigate reports, apply proportionate moderation decisions and maintain accurate course codes/tags used by search and resources. |
| **Preconditions** | Authorized administrator is authenticated. A report or catalogue-maintenance task may be available. |
| **Trigger** | Administrator opens reports or course catalogue maintenance. |
| **Postconditions — success** | Moderation action/reason is audited and content visibility updated; valid catalogue edits are saved without breaking existing references. |
| **Postconditions — failure** | Unauthorized or invalid actions do not change content/catalogue state; unresolved items remain visible for follow-up. |

**Basic flow / main success scenario**

| Step | Actor action | System response |
| :---: | :--- | :--- |
| 1 | Open reports queue and inspect an item. | Show report context, current visibility and relevant history. |
| 2 | Choose Dismiss, Warn, Hide or Suspend and enter a reason. | Validate authority and required reason; show confirmation for impactful actions. |
| 3 | Confirm decision. | Persist action/audit record and update relevant visibility/account state. |
| 4 | Open catalogue and add/correct/retire a course code. | Validate unique code, name and affected references; save the permitted update. |
| 5 | Inspect the updated queue/catalogue. | Show saved state and notification status without claiming unsent delivery. |

**Alternative and exception flows**

- 1a. No reports: show empty queue; catalogue maintenance remains available.
- 1b. Non-admin access: deny protected data/actions.
- 2a. Insufficient evidence: dismiss or leave pending with a reason rather than hide content automatically.
- 2b. Missing reason or invalid action: preserve selection and request correction.
- 2c. Administrator abandons confirmation: make no change.
- 3a. Item already changed/deleted by another administrator: refresh current state and require reconsideration.
- 3b. Save fails: keep item unresolved and offer retry; distinguish notification failures after a saved action.
- 4a. Duplicate/blank course code or invalid name: reject with field feedback.
- 4b. Course has linked mentors/resources: retire or migrate references under the agreed policy; do not delete silently.
- 4c. Catalogue edit and moderation are separate tasks: administrator may complete either without the other.

**Special requirements**

Administrator permissions and an audit trail are mandatory. Destructive actions require visible confirmation. Moderation criteria, appeals and catalogue-retirement policy must be agreed by the team; prototypes do not establish implemented enforcement.

**Prototype / implementation screen evidence**

**UI prototype:** `/pa3-prototypes?uc=UC-11&state=main` and `state=alternative`. Screens show intended main-flow and alternative-flow states. Additional failures listed above follow the same error, retry or denied-access pattern and remain specified requirements.

![UC-11 main-flow UI prototype](../analysis-and-design/screenshots/pa3/uc-11-main.png)

![UC-11 alternative-flow UI prototype](../analysis-and-design/screenshots/pa3/uc-11-alt.png)

---

## 5. Traceability and completeness check
Performed: Duc Nguyen (source); Nguyen Minh Duc (PA4 revision on 2026-11-17, assisted by an AI agent) | Reviewed: human peer review pending; S4-40 reconciliation (SCRUM-92) and S4-41 integration (SCRUM-93) are still open | Edited: AI agent

The PA3 status table is superseded by the PA4 table below. **Merged** means the named source and tests are on `origin/main` (`ea19dc3`); an open PR is listed as pending and is never counted as evidence. Each row links the functional group to its specification and to the tests that exercise the main and alternative flows.

| Vision functional group | Use cases | Specification (spec / plan / tasks) | Merged backend and tests | Frontend on main | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 5.1 Authentication and role access | UC-01, UC-06, UC-10, UC-11 | `specs/003-auth-identity/{spec,plan,tasks}.md` | `features/auth/*`, `core/security.py`, `core/supabase_auth.py`; `tests/test_auth.py`, `tests/test_supabase_auth.py`, `tests/test_admin.py` | `/login`, three-step `/onboarding` (#91), `/credentials`, `/admin` (shared admin area, #109) | Backend and UI merged. Real Google sign-in needs the Supabase provider consent. |
| 5.2 Mentor discovery and matching | UC-02, UC-06 | `specs/009-connected-discovery-auth-ui/`, `specs/004-mentor-profile/`, `specs/008-mentor-connections/` | `learning/service.py` mentor search and `matching.py`; real card details + track record; `PUT/GET /mentors/me/profile`; `features/connections/*` and booking gate; `tests/test_learning.py`, `test_profiles.py`, `test_connections.py`, `test_mentor_track_record.py` | `/discover` (need-first deck, compare grid), `/mentors/{id}` public profile, mentor `/profile` editor, real `/connections`; `/feed` has no backend fallback and shows unavailable rather than sample posts | Discovery, profile data/editing and connections are server-backed. Rating/verified filters and the social-feed backend remain open. |
| 5.3 Booking and calendar dispatcher | UC-03, availability in UC-06 | `specs/001-session-booking/` | `features/booking/*`; `tests/test_booking.py` (hold, confirm, cancel, ICS, RLS) | `/booking` (discovery context, week grid #103, server-timed hold) | Merged (PA3 baseline, preserved). |
| 5.4 Shared notes and whiteboard | UC-04 | `specs/002-learning-core/`, `specs/006-workspace-sync/` | Workspace snapshot, versions, sync, notes, whiteboard v2 elements and RLS; `tests/test_learning.py`, `test_whiteboard.py`, `test_workspace_sync.py` | `/study-room` (pen/highlighter, shapes, text, sticky notes, per-user zoom, polling, conflict recovery, version history) and `/post-session` | Merged. |
| 5.5 Meowtor lifecycle assistance | UC-02, UC-03, UC-04, UC-05 | `specs/002-learning-core/` | Pre-session brief `PUT/GET /bookings/{id}/brief`; `tests/test_brief.py`, `tests/test_learning.py` | Brief panel in `/study-room`; fit reasons on `/discover` | Merged; provider calls need a server-side key, never a browser key. |
| 5.6 Summary, plan, quiz and flashcards | UC-05 | `specs/002-learning-core/` | Revision generation, persistence, consent and retry bounds; Gemini adapter; `tests/test_learning.py` (fake provider; live tests excluded) | `/post-session` wrap-up (generate, retry, earlier revisions) (#68) | Merged. |
| 5.7 Review, rating and reputation | UC-08 | No specification directory yet | `features/reviews/*` (submit, eligible list, reputation), migration `009_reviews_progress.sql`; `backend/tests/test_reviews_progress.py` (4 review cases) | `/reviews` (#90), `lib/review-api.ts` | Merged. |
| 5.8 Progress analytics | UC-09 | No specification yet | `features/progress/*` (`GET /api/progress`); `backend/tests/test_reviews_progress.py` (2 progress cases) | `/progress` (#90) | Merged. |
| 5.9 Resource repository | UC-07, UC-11 | `specs/007-course-resources/` | `features/resources/*`, migration `009_resources.sql`; `backend/tests/test_resources.py` (13 cases) | `/resources`, `/admin/resources`, shared admin nav (#109) | Merged. |

Migration note: `009_resources.sql` and `009_reviews_progress.sql` share the `009` prefix. `core/db.migrate` applies files in lexical filename order and both are idempotent; new migrations must start at `010`.

All eleven use cases have a specification above. All nine groups now have merged backend and connected UI paths. The 2026-11-18 SCRUM-95 UI sweep (landing, compare grid, network, week grid, focus-room presence/follow, trust ladder, admin navigation and accessibility) is merged; reconciling the narrative use-case text with those screens belongs to S4-40 (SCRUM-92), still open. Mentor connections are now server-backed with PostgreSQL RLS and a booking gate; the mentor profile editor and real profile/track-record fields are delivered. The `/feed` backend is still not implemented, so its screen shows an unavailable state and never invents posts. Remaining gaps: rating/verified filters, real Google/object-storage/AI configuration, and the final S4-40/S4-41 reconciliation remain open. Implemented coverage is stated per row. Each specification states actors, description, preconditions, ordered basic flow, alternative/exception flows, postconditions, special requirements and linked screenshots. The listed alternatives cover identified user, validation, authorization, concurrency and dependency failures; implementation may identify additional exceptions, which must be added rather than treated as impossible. Screens illustrate key main and alternative states, not an exhaustive screenshot for every described error. Prototype coverage and implemented functional coverage are deliberately reported separately.

<details>
<summary>PA3 status table (historical, superseded by the PA4 table above)</summary>

| Vision functional group | Use-case coverage | Main and alternative UI evidence | Backend status in PA3 |
| :--- | :--- | :--- | :--- |
| 5.1 Authentication and role access | UC-01, UC-06, UC-10, UC-11 | Sign-in/onboarding, invalid login, mentor/admin screens | Demo sessions and API roles only; Google SSO pending |
| 5.2 Mentor discovery and matching | UC-02, UC-06, UC-10 | Search/profile, empty results, pending credentials | Prototype |
| 5.3 Booking and calendar dispatcher | UC-03, availability part of UC-06 | Actual hold/confirm/cancel screens; mentor publication | Local PostgreSQL-backed implementation; ICS export only |
| 5.4 Shared notes and whiteboard | UC-04 | Collaborative text/drawing and connection-failure states | Prototype |
| 5.5 Meowtor lifecycle assistance | UC-02, UC-03, UC-04, UC-05 | Match explanation, brief, formatting/tags, generation failure | Prototype; local booking brief is manual |
| 5.6 Summary, plan, quiz and flashcards | UC-05 | Generated assets and failed-generation/retry states | Prototype |
| 5.7 Review, rating and reputation | UC-08 | Review form and duplicate/ineligible state | Prototype |
| 5.8 Progress analytics | UC-09 | Metrics and no-history state | Prototype |
| 5.9 Resource repository | UC-07, UC-11 | Upload/browse/download and invalid upload/moderation | Prototype |

</details>

## 6. Open decisions and review status
Performed: Duc Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

- Apply the reconciled open Google-account policy consistently when production OAuth is implemented; mentor verification and admin-role assignment remain separate controls.
- Confirm the final shared-workspace scope and retire contradictory legacy video/Socratic-teaching claims in dependent documents.
- Decide provider integration, credential retention, cancellation cutoff, rewards/badges and collaboration conflict behavior before those target features are implemented.
- Human team review is pending for this PA3 revision; author/reviewer/editor lines do not assert a review that has not occurred.
- Final screenshot presence and PDF rendering must be checked after the prototype/booking capture jobs finish. A linked filename alone is not evidence of a rendered screen.
