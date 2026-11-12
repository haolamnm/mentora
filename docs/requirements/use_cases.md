# User Descriptions & Use Cases
## Mentora - Actors, Profiles, Tasks & Workflows

**Course:** CSC13002 - Introduction to Software Engineering (24C04)  
**Author:** Duc Nguyen  
**Review:** Hao Lam  
**Edit:** Dat Nguyen, Tri Le  
**Version:** 1.4
**Date:** 2026-11-12

> PA3 revision scope: use-case model, functional-group traceability and the detailed specifications for UC-01 to UC-06. UC-07 to UC-11 remain at their PA2 baseline in this revision; the model still covers all eleven use cases.

---

## 1. User Descriptions
*Author: Duc Nguyen | Review: Hao Lam | Edit: Tri Le*

### 1.1 Actors Overview

Mentora serves three actor roles. Two of them are end users (Student/Mentee and Peer Mentor) who interact directly with the platform daily; the third (Administrator) operates backstage to keep the credential and course data trustworthy.

```mermaid
flowchart LR
    subgraph External ["External Actors"]
        RU["Registered User<br>(abstract base actor)"]
        S["Student / Mentee<br>(Primary)"]
        T["Peer Mentor / Tutor<br>(Primary)"]
        A["Platform Administrator<br>(Secondary)"]
    end
    G["External Services (OAuth / LLM / Meet)<br>(Supporting System)"]

    S -.->|generalizes| RU
    T -.->|generalizes| RU
    S -->|uses| P["Mentora Platform"]
    T -->|uses| P
    A -->|manages| P
    G <-->|SSO, AI inference,<br>video sessions| P
```

Actor generalization: Student/Mentee and Peer Mentor/Tutor both specialize the abstract **Registered User** actor, which owns the shared sign-in and session behaviours. The Administrator is deliberately not a specialization of Registered User because administrative capabilities are granted by role assignment, not self-selected during onboarding.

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

The diagram below is the unified use-case model for all ten functional groups. Actors sit outside the system boundary; the system contains the eleven use cases plus the included and extending behaviours needed to make the relationships explicit.

```mermaid
flowchart TB
    S["Student / Mentee"]
    T["Peer Mentor / Tutor"]
    A["Platform Administrator"]
    G["External Services<br/>(OAuth / AI provider / meeting link)"]

    subgraph MentoraSystem["Mentora System"]
        UC01["UC-01 Sign In and Role Onboarding"]
        UC02["UC-02 Discover and Match a Mentor"]
        UC03["UC-03 Book a Conflict-Free Session"]
        UC04["UC-04 Conduct Private Study Session<br/>in the Shared Workspace"]
        UC05["UC-05 Complete Session and<br/>Generate Study Synthesis"]
        UC06["UC-06 Publish Mentor Profile and Scope"]
        UC07["UC-07 Upload Course Resource"]
        UC08["UC-08 Rate and Review Mentor"]
        UC09["UC-09 Track Study Progress Analytics"]
        UC10["UC-10 Verify Mentor Credentials"]
        UC11["UC-11 Moderate Content and Manage Catalogue"]

        I01["Filter Mentor Catalogue"]
        I02["Acquire 10-Minute Slot Hold"]
        I03["Draft Study Brief"]
        I04["Open Shared Workspace"]
        I05["Persist Session Notes"]
        I06["Manage Availability Slots"]
        E01["Advanced Semantic Compatibility Scoring<br/>(stretch)"]
        E02["Ask Meowtor a Socratic Question"]
        E03["Generate AI Summary and Flashcards"]
        E04["Request Credential Verification"]
        E05["Submit Post-Session Review"]
    end

    S --> UC01
    S --> UC02
    S --> UC03
    S --> UC04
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

    UC02 -.->|"«include»"| I01
    UC03 -.->|"«include»"| I02
    UC03 -.->|"«include»"| I03
    UC04 -.->|"«include»"| I04
    UC05 -.->|"«include»"| I05
    UC06 -.->|"«include»"| I06

    E01 -.->|"«extend»"| UC02
    E02 -.->|"«extend»"| UC04
    E03 -.->|"«extend»"| UC05
    E04 -.->|"«extend»"| UC06
    E05 -.->|"«extend»"| UC08
```

Relationship rationale:

- **Include** means the base use case always performs the included behaviour: discovery always filters the catalogue; booking always acquires a hold and attaches a brief; a study session always opens the workspace; completion always persists notes; mentor publishing always manages availability.
- **Extend** means the behaviour is optional or conditional: advanced semantic scoring is a stretch feature; Meowtor chat is optional during a session; AI synthesis may fail and therefore cannot be mandatory; verification is requested only when the mentor submits credentials; a review is submitted only after completion.
- **Actor generalization** is documented in §1.1: Student/Mentee and Peer Mentor/Tutor specialize the abstract Registered User actor.

### 3.2 Use Case Index

| ID | Use Case Name | Primary Actor | Supporting Actors | Proposal FG | Priority |
| :--- | :--- | :--- | :--- | :--- | :--- |
| UC-01 | Sign In and Role Onboarding | Student, Mentor | Google OAuth identity provider, application identity module | FG1 | Must |
| UC-02 | Discover & Match a Peer Mentor | Student | Application catalogue/search; advanced semantic scoring is a stretch extension | FG2 | Must |
| UC-03 | Book a Conflict-Free Session | Student | Mentor, meeting-link provider, AI intake (optional) | FG3, FG5 | Must |
| UC-04 | Conduct Private Study Session in the Shared Workspace | Student, Mentor | Meowtor (Socratic), meeting-link provider | FG4 | Must |
| UC-05 | Complete Session & Generate Study Synthesis | Mentor | Student (consumes the result), Meowtor (LLM adapter), flashcard store | FG6, FG7 | Must |
| UC-06 | Publish Mentor Profile & Scope | Mentor | Administrator (verification) | FG1, FG2 (cross-cutting) | Must |
| UC-07 | Upload Course Resource | Mentor | Object storage provider | FG9 | Should |
| UC-08 | Rate & Review Mentor | Student | Reputation engine | FG8 | Must |
| UC-09 | Track Study Progress Analytics | Student, Mentor | — | FG7, FG8 (cross-cutting) | Should |
| UC-10 | Verify Mentor Credentials | Administrator | — | FG10 | Must |
| UC-11 | Moderate Content & Manage Catalogue | Administrator | — | FG10 | Should |

### 3.3 Functional Group Coverage

The proposal defines **10 functional groups**; this document models **11 use cases**. The groups are not a one-to-one renaming of use cases: FG5 and FG7 are realized inside UC-03/UC-05 as included or extending behaviour, while UC-06 and UC-09 are cross-cutting.

| FG | Proposal functional group | Covered by | Coverage note |
| :--- | :--- | :--- | :--- |
| FG1 | Account Registration and Role Setup | UC-01, UC-06 | UC-01 covers sign-in, onboarding, role/level selection and suspension. UC-06 covers the mentor capability of the same account. |
| FG2 | Meowtor-Powered Mentor Discovery and Semantic Matching | UC-02, UC-06 | UC-02 covers real catalogue search/filter and mentor detail. Advanced semantic scoring is the `<<extend>>` stretch path, not a fabricated score. |
| FG3 | Session Booking and Smart Schedule Coordinator | UC-03 | UC-03 covers the 10-minute hold, confirmation, expiry, cancellation and concurrency. |
| FG4 | Two-Person Shared Academic Workspace | UC-04 | UC-04 covers participant-only workspace access, notes and the optional Meowtor dock. Whiteboard remains a stretch item. |
| FG5 | AI Diagnostic Intake | UC-03 (included behaviour) | The study brief is produced by the intake path inside booking; a manual brief remains available when AI is unavailable. |
| FG6 | Post-Session Concept Synthesis | UC-05 (extending behaviour) | Synthesis is requested after completion and cannot block session completion or data retention. |
| FG7 | Practice Quiz and Flashcard Generator | UC-05, UC-09 | UC-05 produces the artifact; UC-09 displays progress derived from persisted events. |
| FG8 | Ratings, Reputation Badges & Koban Rewards | UC-08, UC-09 | UC-08 covers learner-only review; UC-09 exposes derived progress. Reward rules require a separate policy decision. |
| FG9 | Course Resource Repository | UC-07 | UC-07 covers authorized upload/download and metadata limits. |
| FG10 | Admin Verification and Content Moderation | UC-10, UC-11 | UC-10 covers credential decisions; UC-11 covers reports, moderation and catalogue maintenance. |

**Coverage claim:** all ten proposal groups map to at least one use case, and all eleven use cases map to at least one proposal group. UC-06 and UC-09 are intentionally cross-cutting and are not standalone proposal groups.

---

## 4. Detailed Use Case Specifications
*Author: Duc Nguyen | Review: Hao Lam | Edit: Dat Nguyen*

### 4.0 Decisions applied in this PA3 revision

| Decision | Applied value | Consequence |
| :--- | :--- | :--- |
| Cancellation cutoff | A participant may cancel until the session start time. After start time, cancellation is rejected. | UC-03 reopens the slot only when the booking was still cancellable. |
| Notes collaboration | Optimistic version check using an expected version; real-time co-editing is not claimed. | UC-04 preserves a local draft and surfaces a conflict instead of silent last-write-wins. |
| Session completion authority | Only the mentor may complete the session and submit wrap-up notes. | UC-05 rejects student and non-participant completion requests. |
| Discovery matching | Deterministic catalogue filter and ordering. Advanced semantic scoring is an explicitly labelled stretch extension. | UC-02 never presents a fabricated AI percentage as a real feature. |
| Functional-group baseline | 10 proposal functional groups mapped to 11 use cases. | §3.3 is the authoritative traceability table. |

> These decisions are implementation baselines for PA3, not evidence that later PA4/PA5 features already exist. Any change must be recorded here and in the affected specification.

---

### UC-01: Sign In and Role Onboarding

| Field | Description |
| :--- | :--- |
| **Use Case ID** | UC-01 |
| **Use Case Name** | Sign In and Role Onboarding |
| **Primary Actor** | Student / Mentee (AC-1), Peer Mentor (AC-2) |
| **Supporting Actors** | Google OAuth identity provider; application identity module |
| **Description** | Gain authenticated access to a role-specific dashboard with a server-verified identity — open to any Google account, with no school or university domain restriction. |
| **Preconditions** | User possesses any Google account (personal or school-issued), e.g. `minhtran2009@gmail.com`, and is not already signed in. |
| **Postconditions (Success)** | Identity is verified server-side; an HTTP-only session cookie is set; a user record exists in `pending` or `active` state; the user is redirected to onboarding or to the dashboard matching their role. |
| **Postconditions (Failure)** | No authenticated session is issued; any pending account row remains pending and reusable on a later retry; a friendly, non-technical error is displayed. |
| **Trigger** | User clicks "Sign in with Google". |

**Main Flow (Basic Success Scenario)**

| Step | Actor Action | System Response |
| :---: | :--- | :--- |
| 1 | User opens Mentora and chooses Google SSO. | Landing page presents the sign-in option and the data-sharing notice. |
| 2 | User selects their Google account (any domain) and grants consent. | The identity provider returns an authorization response to the registered callback URI. |
| 3 | — | Application API verifies the token/authorization code signature, issuer, audience, expiry and CSRF `state`; no email-domain restriction is applied. |
| 4 | — | API finds or idempotently creates the user record in `pending` state and issues an HTTP-only session cookie. |
| 5 | — | First-time user is redirected to onboarding; an active returning user is redirected to their role dashboard. |
| 6 | First-time user selects role (Student or Mentor) and school level (THPT or University) and submits. | API validates the role against an allowlist, stores the profile, activates the account and redirects to the matching dashboard. |
| 7 | — | The login outcome is audited without storing tokens, authorization codes or raw provider payloads. |

**Alternative Flows**

- **2a. User denies consent or closes the provider window:** provider returns `access_denied`; API issues no session; UI shows "Sign-in cancelled" and the user remains on the landing page.
- **2b. OAuth token revoked or authorization expired:** API rejects the token with `401`; no session is created; UI asks the user to sign in again.
- **2c. Invalid signature, wrong issuer/audience or expired token:** API rejects with `401`; the failure is logged without the raw token; no user is created.
- **2d. CSRF `state` mismatch, replay or missing state:** API rejects with `400`; no session or account is created; the user restarts sign-in.
- **2e. Callback URI mismatch or authorization code already used:** API rejects with `400`; UI explains that sign-in expired; the user restarts.
- **3a. Identity provider unavailable or times out:** API returns `503`; UI offers retry; no partial session or account activation.
- **4a. Concurrent first logins with the same identity:** a uniqueness constraint on the verified identity ensures one user row; the second request reuses the same account instead of creating a duplicate.
- **4b. Account is suspended:** API denies access, shows "Account under review" and the configured dispute contact; no dashboard data is returned.
- **4c. Account is pending from an interrupted previous attempt:** the user resumes onboarding instead of creating a second account.
- **5a. Session cookie cannot be set (browser policy or insecure transport):** UI reports that the browser blocked the session; no authenticated navigation occurs; HTTPS is required outside development.
- **6a. Invalid or unsupported role/school level:** API returns a validation error; the account remains pending; the user corrects the selection.
- **6b. User attempts to submit `admin` or another privileged role:** API rejects the request; the account remains pending; the attempt is audited.
- **6c. Duplicate onboarding submission or double-click:** the operation is idempotent; an already-active account is not re-onboarded and is redirected to its dashboard.
- **6d. Role change after activation:** rejected as a normal user action; role changes require an administrator action.
- **7a. Protected route reached with an expired or revoked session:** user is redirected to sign-in with a safe return path; no protected data is rendered.
- **7b. Open-redirect attempt in the return path:** absolute or protocol-relative return URLs are ignored; the user lands on the role dashboard.

**UI Screens**

| Screen | Route | Required states |
| :--- | :--- | :--- |
| Sign-in landing | `/login` | Default, loading, provider error, cancelled, suspended-account message |
| Role onboarding | `/onboarding` | Default, validation error, duplicate submission, role-tampering error |
| Forbidden | `/forbidden` | Wrong-role access explanation and safe return link |
| Suspended | `/suspended` | Account-under-review message and dispute contact |

**Special Requirements**

- Identity is verified on the server; the client never decides its own role, account status or permissions.
- No email-domain gating at any layer; TLS is required outside development; the session cookie is HTTP-only and not stored in `localStorage`.
- Suspension and revocation are checked against the authoritative application record, not only against token expiry.
- Rate limiting applies to sign-in and callback endpoints; logs exclude tokens, authorization codes and raw provider payloads.
- Target first-contentful-paint is under 1.5 s on the supported browsers; the sign-in path must remain usable on mobile.

---

### UC-02: Discover & Match a Peer Mentor

| Field | Description |
| :--- | :--- |
| **Use Case ID** | UC-02 |
| **Use Case Name** | Discover & Match a Peer Mentor |
| **Primary Actor** | Student / Mentee (AC-1) |
| **Supporting Actors** | Persisted catalogue/search service (profiles, subjects, availability); advanced semantic scoring is a stretch extension, not a baseline dependency |
| **Description** | Find an active, permitted mentor whose real course coverage and schedule fit the mentee's need, then open the mentor profile and choose a slot. |
| **Preconditions** | Student is authenticated (UC-01). The catalogue may legitimately be empty; that case is handled explicitly rather than hidden. |
| **Postconditions (Success)** | Student sees persisted, authorized results and a real mentor profile, and can proceed to booking (UC-03). |
| **Postconditions (Failure)** | Student sees an honest empty or error state; no invented mentor, review, availability or compatibility score is displayed. |
| **Trigger** | Student selects "Find a Mentor" or enters a subject/course code. |

**Main Flow (Basic Success Scenario)**

| Step | Actor Action | System Response |
| :---: | :--- | :--- |
| 1 | Student enters a subject, school level, or course code (e.g., "Toán 12", "Vật lý 10", `IT3100 - Data Structures`). | API validates the query and returns only active, permitted mentor profiles from persisted data. |
| 2 | Student applies facets: subject, school level, verified badge, rating, availability. | Deterministic filters are applied to the permitted result set and the response states the ordering rule used. |
| 3 | Student browses mentor cards. | Cards show persisted fields: name, subjects/scope, verification state, rating if one exists, and open-slot summary. No AI percentage is shown unless the stretch scoring extension is enabled. |
| 4 | Student opens a mentor profile. | Profile shows credentials, Mentee Scope, real reviews and open slots; unavailable sections are labelled, not fabricated. |
| 5 | Student selects "Book this mentor" or a specific slot. | System transitions to UC-03. |

**Alternative Flows**

- **1a. Empty catalogue:** API returns an empty result; UI shows "No mentors are published yet" with a call to action, not a fake profile.
- **1b. Unsupported or malformed course code:** API returns a validation error; UI explains the accepted format and keeps the user's input.
- **1c. Course code is valid but unknown to the catalogue:** API returns no matches and suggests only real adjacent subjects; it does not invent mentoring offers.
- **1d. Query is too short or empty:** API applies the documented minimum-length rule or returns the permitted default listing; no client-only filtering is treated as the source of truth.
- **1e. School level is outside the supported values:** API rejects the filter and lists the supported values.
- **2a. Filters produce no results:** UI preserves the applied filters, offers to clear them and shows the actual count (zero); it does not silently widen the search.
- **2b. Invalid filter combination:** API normalizes or rejects the combination with a readable explanation; no silent fallback to sensitive data.
- **2c. Large result set:** API applies the documented page size and returns a next-page cursor; the UI never silently truncates results.
- **2d. Search service unavailable:** API returns `503`; UI shows a retry state; cached private data is not served.
- **3a. Advanced semantic scoring unavailable or not enabled:** UI uses the deterministic ordering and labels it as rule-based; it never displays a fabricated percentage.
- **3b. Rating is absent:** Card shows "No reviews yet" rather than a synthetic rating.
- **4a. Mentor is unverified:** The verified badge is hidden; the profile may be browsable if policy permits, but it is clearly flagged as pending verification.
- **4b. Mentor is suspended, inactive or outside policy:** The profile is excluded from results; direct access returns not-found or forbidden without leaking private data.
- **4c. Mentor has no open slots:** Profile shows an honest "No open slots" state and does not offer a fake booking action.
- **4d. Session expired or user unauthorized:** Request is rejected with `401`/`403`; UI redirects to UC-01 instead of rendering protected data.
- **5a. Student opens a stale profile after a slot was booked:** Booking transition re-checks authoritative state in UC-03 and reports the conflict there.

**UI Screens**

| Screen | Route | Required states |
| :--- | :--- | :--- |
| Discovery feed | `/discover` | Loading, results, empty catalogue, no matches, invalid filter, service error, pagination |
| Mentor profile | `/profile` | Verified, pending verification, no reviews, no open slots, unauthorized direct access |

**Special Requirements**

- Only active, permitted mentor profiles are returned; authorization is enforced on the server and cannot be bypassed by the client.
- Results use persisted data. Seed accounts are explicitly synthetic and never presented as real mentors.
- The target of "under 300 ms" applies to a defined catalogue size and measured environment; without that measurement it remains a target, not a guarantee.
- Filters and keyboard operation meet the accessibility baseline; focus is visible and results announce changes.
- ≤ 3 clicks from a result card to a booking action.
- No invented AI compatibility percentage. If the stretch semantic extension is enabled later, its score must be labelled, explainable and backed by a real provider call.

---

### UC-03: Book a Conflict-Free Session

| Field | Description |
| :--- | :--- |
| **Use Case ID** | UC-03 |
| **Use Case Name** | Book a Conflict-Free Session |
| **Primary Actor** | Student / Mentee (AC-1) |
| **Supporting Actors** | Peer Mentor (AC-2, recipient), meeting-link provider, optional AI intake, authoritative persistence/transaction layer |
| **Description** | Acquire a short server-issued hold on an open slot, attach a study brief and convert the hold into exactly one confirmed booking, without double-booking either participant. |
| **Preconditions** | Student completed UC-02; the mentor has published an open future slot; the student is authenticated and is not the mentor; a study brief can be drafted with AI or entered manually. |
| **Postconditions (Success)** | The hold is converted to `Confirmed` and the slot becomes `Booked` in the same transaction; a session record exists or is provisioned idempotently; a meeting link is available; both participants see the authoritative booking. |
| **Postconditions (Failure)** | No confirmed booking is persisted; an expired or released hold leaves the slot open; the student is prompted to select another slot; no half-written session or link is exposed. |
| **Trigger** | Student selects a slot and clicks "Confirm booking" after reviewing the brief. |

**Main Flow (Basic Success Scenario)**

| Step | Actor Action | System Response |
| :---: | :--- | :--- |
| 1 | Student selects a duration (30 or 60 minutes) and an open slot on the mentor's calendar. | API returns the authoritative slot, the server time and the brief requirement; the client countdown is not yet authoritative. |
| 2 | Student requests the slot. | API starts a transaction, locks the slot row, samples database wall time **after** acquiring the lock, reclaims an expired hold if safe, and inserts a `held` booking with `expires_at = server_now + 10 minutes`; the transaction commits immediately. |
| 3 | — | UI displays a countdown derived from the server `expires_at`; the student drafts the study brief through Meowtor intake or manually. |
| 4 | Student submits the brief and confirms before expiry. | API starts a second transaction, locks the same slot row, samples wall time after the lock, and verifies hold ID, holder identity, `held` status and `server_now < expires_at`. |
| 5 | — | The hold is converted to `Confirmed` and the slot to `Booked` in one atomic step; the session record is created idempotently. |
| 6 | — | A meeting link is provisioned, both participants can see the booking, and the mentor is notified. |
| 7 | — | Any refresh or reload reconciles the client to the persisted server state rather than to a local timer. |

**Alternative Flows**

- **1a. Slot is in the past or starts too soon:** API rejects the hold with `409`; UI explains the rule and offers the next open slots.
- **1b. Student tries to book their own mentor slot:** API returns `403`; no hold is created.
- **1c. Slot belongs to a suspended or inactive mentor:** API returns not-found or conflict; no private data is leaked.
- **2a. Slot is already held by another learner and the hold is still live:** API returns `409 Conflict`; the UI shows "This slot is temporarily held by another learner" and offers alternatives.
- **2b. Slot is already confirmed:** API returns `409`; no second booking is created.
- **2c. Two learners request the same slot in the same millisecond:** the row lock serializes the transactions; exactly one acquires the hold, the other receives `409`; the database constraint remains the final guard.
- **2d. An expired hold exists on the slot:** the transaction reclaims it only if it is genuinely expired under server time; then the new hold may proceed; otherwise the request loses with `409`.
- **2e. Hold creation fails after the lock:** the transaction rolls back; no partial booking, slot status change or session row remains.
- **2f. Deterministic lock order is violated across multiple rows:** the transaction retries a bounded number of times or fails cleanly; no deadlock is exposed as a success.
- **3a. Student cannot produce a brief:** a manual brief is accepted; Meowtor is optional and its unavailability does not block booking.
- **3b. AI intake times out or is unavailable:** UI switches to manual entry and preserves what the student already typed; the hold continues to count down.
- **4a. Hold has expired before confirmation:** API returns `409 expired`; the hold is released and the slot reopens; UI tells the student to select the slot again; no booking is created.
- **4b. Confirmation request starts before expiry but obtains the row lock after expiry:** API samples wall time after the lock and rejects with `409`; this is the critical expiry-after-lock test.
- **4c. Student submits confirmation twice (double-click or retry):** the operation is idempotent for the same holder and returns the existing confirmed booking; no duplicate booking or session is created.
- **4d. A different user tries to confirm someone else's hold:** API returns `403`; the hold remains unchanged for its legitimate holder.
- **4e. Network drops after the server commits:** the client retries with the same idempotency key; the server returns the committed result rather than creating a second booking.
- **5a. Learner already has an overlapping confirmed booking with another mentor:** API rejects the request with `409`; the cross-mentor learner collision check runs in the same transaction.
- **5b. Mentor's slot overlaps another active slot or booking:** the database constraint rejects the write; no inconsistent availability is persisted.
- **5c. Session provisioning fails after the booking commits:** the booking remains confirmed; provisioning is retried idempotently and the failure is surfaced without losing the booking.
- **5d. Cancellation before session start:** an authorized participant may cancel; the booking becomes `cancelled`; the slot reopens only if the cancellation policy permits and no other hold exists.
- **5e. Cancellation at or after session start:** API rejects with `409`; the UI explains the cutoff; no slot is reopened.
- **5f. Mentor edits or removes a slot that is held or booked:** the edit is rejected or routed through the cancellation policy; a confirmed booking is never silently destroyed.
- **5g. Timezone difference between browser and server:** storage and expiry use UTC/server time; the UI displays the user's timezone; the server remains authoritative.
- **5h. Reclaim and confirmation race on the same slot:** both acquire the same slot lock in a deterministic order; only one outcome commits; the other receives a conflict.

**UI Screens**

| Screen | Route | Required states |
| :--- | :--- | :--- |
| Slot selection | `/booking` | Default, loading, slot unavailable, past slot, mentor unavailable |
| Study brief | `/booking` | AI-assisted, manual fallback, AI unavailable, required-field error |
| Hold countdown | `/booking` | Live countdown from server time, expiring, expired, release |
| Confirmation | `/booking` | Confirming, confirmed, concurrent conflict, expired hold, retry |
| Cancellation | `/booking` | Cancellable, cutoff reached, cancelled, reopen result |

**Special Requirements**

- The server clock is authoritative; the client countdown is display-only and must never be used to decide a state transition.
- The hold is persisted with an expiry; a database transaction or connection is never held open while the student writes the brief.
- The slot row is locked before checking or reclaiming a hold and before confirming; wall time is sampled after the lock is acquired.
- One active hold or confirmed booking per slot; learner and mentor collisions are both tested with separate transactions.
- Confirmation is idempotent and safe on retry; expired, cancelled and wrong-actor transitions return stable conflict/forbidden errors and leave persisted state unchanged.
- Authorization is enforced on every operation; private booking data is never returned to a non-participant.
- ≤ 3 clicks from the selected slot to confirmation; the booking screen remains usable on mobile and by keyboard.

---

### UC-04: Conduct Private Study Session in the Shared Workspace

| Field | Description |
| :--- | :--- |
| **Use Case ID** | UC-04 |
| **Use Case Name** | Conduct Private Study Session in the Shared Workspace |
| **Primary Actor** | Student / Mentee (AC-1), Peer Mentor (AC-2) |
| **Supporting Actors** | Meeting-link provider, Meowtor (Socratic prompt guard), shared notes store |
| **Description** | Hold a private one-to-one session with a shared notes workspace and optional guided AI assistance that never dumps finished answers. |
| **Preconditions** | A booking exists with status `Confirmed` (UC-03); both participants are authenticated; the session is within its allowed join window. |
| **Postconditions (Success)** | Notes are persisted with a version for UC-05; both participants saw the same persisted content; no audio or video was recorded. |
| **Postconditions (Failure)** | The user's local draft is retained; the UI reports an unsaved or conflicting state; no unauthorized user gains access to notes. |
| **Trigger** | Either participant clicks "Join session". |

**Main Flow (Basic Success Scenario)**

| Step | Actor Action | System Response |
| :---: | :--- | :--- |
| 1 | A participant clicks "Join session". | API verifies that the caller is a participant of a confirmed or in-progress booking and that the join window is valid. |
| 2 | — | Workspace loads the persisted notes, their current version and the meeting link for the booking. |
| 3 | Either participant edits notes or the scratchpad and saves. | Server compares the submitted expected version with the stored version, writes the next version, and returns the new version. |
| 4 | Student optionally asks Meowtor a question (e.g., "Write my SQL for Lab 3"). | Prompt guard applies the Socratic policy and returns guiding questions, not a finished solution. |
| 5 | Mentor ends the session and submits wrap-up notes (UC-05). | Session completion follows UC-05; the student cannot complete the session. |

**Alternative Flows**

- **1a. Non-participant or anonymous user attempts to join:** API returns `401`/`403`; no notes, meeting link or participant identity is exposed; UI redirects to sign-in or a forbidden page.
- **1b. Booking is cancelled or already completed:** API denies entry with a clear state message; notes remain readable only under the retention policy.
- **1c. Session has not started:** UI shows the scheduled time and does not open editing; the participant may return at the allowed join window.
- **1d. Meeting link is missing or invalid:** UI offers link regeneration from the booking; notes remain usable if policy permits.
- **2a. Notes load fails:** UI shows an error state and does not present stale content as current; retry is available.
- **2b. Participant reconnects after a disconnect:** workspace reloads persisted notes and version, preserves the local draft and reconciles without silently discarding either side.
- **3a. Concurrent save by the other participant:** the expected version no longer matches; server returns `409` with the current version and safe recovery metadata; the local draft is preserved for a deliberate merge or retry.
- **3b. Duplicate save request:** idempotent handling returns the already-written version or a conflict; no duplicated content is appended.
- **3c. Save fails or the network drops:** UI shows "not saved" rather than a false success; the draft remains local; retry is explicit.
- **3d. User attempts last-write-wins silently:** rejected by the version check; the system never claims real-time co-editing when only optimistic concurrency is implemented.
- **4a. Direct-answer or homework-completion request:** prompt guard refuses to emit the finished answer and replies with a leading diagnostic question.
- **4b. Off-topic, unsafe or prompt-injection input:** input is sanitized and the model returns a policy notice; the exchange is not treated as teaching content.
- **4c. AI provider timeout, quota or failure:** the workspace and notes continue to work; the UI shows AI unavailable and allows retry.
- **4d. Unauthorized user attempts to call the AI endpoint directly:** API checks session participation before contacting the provider; the request is denied.
- **5a. Student tries to complete the session:** rejected; only the mentor may complete (decision in §4.0).
- **5b. Mentor completes while a save is in flight:** version check and completion are ordered so the last saved version is the one attached to the session; a stale save cannot overwrite completed notes.
- **5c. Session completion fails after notes were saved:** notes remain persisted; completion is retried idempotently; the session is not marked complete on a failed write.

**UI Screens**

| Screen | Route | Required states |
| :--- | :--- | :--- |
| Study room | `/study-room` | Loading, participant view, unauthorized, not-started, reconnect, save pending, saved, conflict, AI unavailable, session completed |

**Special Requirements**

- Participant-only access is enforced on the server for every read, write and AI request.
- Notes use an optimistic version check. Real-time multi-user co-editing is **not** claimed unless a synchronization protocol is implemented and tested with two clients and reconnects.
- No in-meeting audio/video capture or speech-to-text recording occurs; private conversation stays between the participants.
- Notes and drafts are protected in transit; secrets and note content are excluded from logs.
- The workspace remains usable when the AI provider is unavailable, and AI output is clearly labelled as generated.
- Token streaming, if used, targets under 800 ms to first useful response on the defined environment; this is a target, not a guarantee.

---

### UC-05: Complete Session & Generate Study Synthesis

| Field | Description |
| :--- | :--- |
| **Use Case ID** | UC-05 |
| **Use Case Name** | Complete Session & Generate Study Synthesis |
| **Primary Actor** | Peer Mentor (AC-2) — the only actor allowed to complete the session and submit wrap-up notes; Student (AC-1) consumes the result |
| **Supporting Actors** | Meowtor AI adapter, artifact store, notification service |
| **Description** | Close the session safely, retain the notes, and produce durable learning assets — a summary, a short study plan and 3–5 flashcards — without letting AI failure block completion. |
| **Preconditions** | A session was conducted (UC-04) and is currently `in_progress`; the mentor is a participant; notes may exist in the workspace. |
| **Postconditions (Success)** | The session is `completed`, the booking state is consistent, the notes version is retained, a ready AI artifact is linked to that version, and the student is notified. |
| **Postconditions (Partial)** | The session is still `completed` and notes are preserved, but the AI artifact is `failed` with an explicit retry action; no mock output is shown. |
| **Postconditions (Failure)** | The session is not marked complete if the completion write fails; notes remain persisted and the operation can be retried idempotently. |
| **Trigger** | Mentor clicks "End session & submit notes". |

**Main Flow (Basic Success Scenario)**

| Step | Actor Action | System Response |
| :---: | :--- | :--- |
| 1 | Mentor submits rough wrap-up notes or accepts the current workspace notes. | API verifies that the caller is the mentor participant and that the session is `in_progress`. |
| 2 | — | API saves the notes with the expected version, marks the session `completed` and keeps the booking consistent in one transaction. |
| 3 | — | API records an AI artifact request with the input notes version and returns a `pending` status to the client. |
| 4 | — | AI adapter requests a bounded structured output: executive summary, 3-day plan and 3–5 flashcards; the request minimizes student data. |
| 5 | — | Output is validated against the schema and stored as `ready`, linked to the source notes version. |
| 6 | — | Mentor sees "Session completed"; student is notified that the learning assets are ready. |
| 7 | Student reviews the summary, plan or flashcards. | Progress is derived from persisted completion and artifact events (UC-09). |

**Alternative Flows**

- **1a. Student or non-participant attempts completion:** API returns `403`; only the mentor may complete (decision in §4.0); no state changes.
- **1b. Session does not exist:** API returns `404` without disclosing another user's session.
- **1c. Session is not `in_progress` (scheduled, already completed or cancelled):** API returns `409`; a repeat completion of an already-completed session returns the existing idempotent result.
- **1d. Duplicate completion request:** idempotent; no second completion event, duplicate artifact or duplicate reward is created.
- **2a. Notes are empty:** the API falls back to the persisted workspace notes; if those are also empty, the session still completes with an explicit "no notes to synthesize" notice.
- **2b. Notes version conflict at completion:** API rejects the completion with `409` and the current version; the mentor reconciles the draft and retries; the session is not silently completed with stale notes.
- **2c. Completion write fails:** transaction rolls back; session remains `in_progress`; notes stay persisted; retry is safe.
- **3a. AI is unavailable, over quota or times out:** session completion succeeds; artifact becomes `failed`; UI shows "Synthesis unavailable" with "Retry"; no fabricated summary or flashcards appear.
- **3b. AI returns malformed or schema-invalid output:** output is rejected; artifact becomes `failed`; no partial artifact is displayed; retry is explicit.
- **3c. AI returns unsafe or off-policy content:** output is rejected or sanitized according to policy; the failure is recorded; no unsafe content reaches the student.
- **3d. Provider request would disclose unnecessary data:** input is minimized before sending; notes and prompts are excluded from logs; the request is denied if the data-sharing policy is not satisfied.
- **4a. Student opens the artifact before it is ready:** UI shows `pending` and no mock content; polling or refresh reflects the persisted status.
- **4b. Student opens the artifact after failure:** UI shows the failure and retry action; notes remain readable.
- **4c. Unauthorized user requests the artifact or session notes:** API returns `403`; no private content is returned.
- **5a. Retry after failure:** a new attempt is recorded; only one ready artifact per input version is presented; repeated retries cannot create duplicate rewards or progress events.
- **5b. Notes change after the artifact was generated:** the artifact stays linked to its input version; it is not silently presented as describing newer notes.
- **6a. Notification fails:** session and artifact remain persisted; notification is retried independently; the UI still shows the real state.
- **7a. Review submitted before completion:** UC-08 eligibility check rejects it until the session is completed.

**UI Screens**

| Screen | Route | Required states |
| :--- | :--- | :--- |
| Post-session workspace | `/post-session` | Completing, completed, no notes, synthesis pending, synthesis ready, synthesis failed, retry |
| Study room completion | `/study-room` | Mentor-only completion control, student read-only state, conflict, completion error |

**Special Requirements**

- Session completion is independent of AI success: a provider outage must never lose the session or notes.
- Generated content is clearly labelled and linked to the source notes version; it is never presented as human-authored or as certain truth.
- Output validation covers schema, required fields, item counts and unsafe content; malformed output is a failure, not a partial success.
- Student data is minimized before provider calls and is not sent to public model training; secrets and raw prompts are not logged.
- Artifacts and notes inherit participant-only authorization; another user cannot read them by guessing an identifier.
- Completion and artifact creation are idempotent and safe on retry.

---

### UC-06: Publish Mentor Profile & Scope

| Field | Description |
| :--- | :--- |
| **Use Case ID** | UC-06 |
| **Use Case Name** | Publish Mentor Profile & Scope |
| **Primary Actor** | Peer Mentor (AC-2) |
| **Supporting Actors** | Administrator (AC-3, for verification); authorized credential storage provider |
| **Description** | Present an accurate mentor profile, Mentee Scope and future availability, and optionally request credential verification without claiming a verified badge before a decision exists. |
| **Preconditions** | The user is authenticated (UC-01) and has the mentor capability; the account is not suspended. |
| **Postconditions (Success)** | The profile and valid future slots are published under the current visibility policy; a verification request, if submitted, is queued for UC-10; the badge reflects the real decision state. |
| **Postconditions (Failure)** | Validation errors are shown; nothing invalid is published; existing bookings and slots remain intact. |
| **Trigger** | Mentor opens "My Profile" or completes onboarding. |

**Main Flow (Basic Success Scenario)**

| Step | Actor Action | System Response |
| :---: | :--- | :--- |
| 1 | Mentor enters profile fields, subjects/courses and teaching scope (e.g., target courses, exam prep, freshman guidance). | API validates ownership, field lengths, subject/course references and allowed values, then stores the profile. |
| 2 | Mentor optionally attaches credential files through the authorized upload flow. | Files use private storage keys; only the mentor and authorized administrators can read them; metadata is stored only after a successful upload. |
| 3 | Mentor defines future availability slots. | API validates start/end, timezone and overlap rules and persists the slots; a held or booked slot is not silently overwritten. |
| 4 | Mentor publishes the profile. | Profile becomes visible under the current policy; if verification is pending or absent, the verified badge is hidden. |
| 5 | Mentor optionally submits for verification. | Request is queued for UC-10 with a `pending` status; the public profile shows the true state and no verified claim. |

**Alternative Flows**

- **1a. Missing required profile field:** API returns validation errors; publishing and verification submission are blocked until corrected.
- **1b. Unknown or malformed subject/course code:** API rejects the value and returns the accepted catalogue values; no invented subject is stored.
- **1c. Unsupported school level or profile value:** API rejects the value and lists the supported options.
- **1d. Field exceeds its length or contains unsafe markup:** API rejects or sanitizes the input; the stored profile never contains executable content.
- **2a. File type or size is not allowed:** API rejects the upload before storage; the profile is unchanged.
- **2b. Upload fails or is interrupted:** no orphan metadata is written; the mentor can retry; a partial file is not exposed.
- **2c. Upload URL or authorization expires:** the flow issues a fresh authorized upload path; the mentor is not asked to publish an incomplete credential.
- **2d. A non-owner requests a credential file:** API returns `403`; private storage keys are never returned in public profile metadata.
- **3a. Slot start is in the past:** API rejects the slot; no invalid availability is persisted.
- **3b. Slot end is before or equal to start:** API rejects the slot with a validation error.
- **3c. Slot overlaps another active slot for the same mentor:** the database constraint rejects the write; the mentor sees the conflicting interval.
- **3d. Mentor edits or removes a held or confirmed slot:** the write is rejected or routed through the cancellation policy; an active booking is never silently destroyed.
- **3e. Browser timezone differs from stored timezone:** slots are stored in UTC and displayed in the mentor's selected timezone; the server remains authoritative.
- **3f. Two edits race on the same slot:** the database constraint or version check makes one write fail cleanly; the mentor retries with fresh data.
- **3g. Mentor tries to edit another mentor's profile or slot:** API returns `403`; ownership is enforced on the server.
- **4a. Mentor publishes without verification:** allowed only if policy permits; the profile is clearly unverified and the badge is absent.
- **4b. Account is suspended:** publishing and slot changes are denied; existing data is not exposed as active.
- **4c. Dual-role account switches from learner to mentor:** mentor capabilities require the mentor role/capability; the user cannot gain another user's mentor permissions.
- **4d. Profile is incomplete:** the public view hides unavailable sections and does not fabricate credentials, reviews or slots.
- **5a. Duplicate verification submission:** idempotent; the existing pending request is returned; no duplicate queue item is created.
- **5b. Verification was rejected:** the mentor may resubmit only with corrected evidence; the public profile remains unverified with the rejection state handled privately.
- **5c. Administrator decision is pending:** the badge remains hidden; the profile does not claim verification.

**UI Screens**

| Screen | Route | Required states |
| :--- | :--- | :--- |
| Mentor profile editor | `/profile` | Default, validation errors, upload pending, upload failed, publishing, published, unverified, verification pending/rejected |
| Availability editor | `/profile` | Empty, valid slots, past slot, inverted slot, overlap, held/booked slot, timezone |
| Onboarding handoff | `/onboarding` | Mentor role selected, profile incomplete, continuation to profile |

**Special Requirements**

- Ownership and role checks are enforced on the server for every profile and slot write.
- Availability invariants are enforced in the database as well as the UI: start before end, no overlapping active slots, no newly created past slots.
- Verification state is never self-asserted: the badge comes from an administrator decision, and unverified profiles never display a verified claim.
- Credential files are private to the mentor and authorized administrators; public metadata contains no private object URL.
- Slot editing must not damage existing holds or bookings; the cancellation policy governs removal of an active slot.
- The profile and availability screens remain usable with keyboard and on mobile widths.

---

### UC-07: Upload Course Resource

| Field | Description |
| :--- | :--- |
| **Use Case ID** | UC-07 |
| **Use Case Name** | Upload Course Resource |
| **Primary Actor** | Peer Mentor (AC-2) |
| **Supporting Actors** | Cloudflare R2 (direct-to-storage), COURSES catalogue |
| **Description** | Share a curated cheatsheet or past-exam walkthrough tagged by course week/topic. |
| **Preconditions** | Mentor has a published profile; file is a PDF ≤ 50 MB. |
| **Postconditions** | Material live in the course library with download counter initialized. |
| **Trigger** | Mentor clicks "Upload resource". |

**Main Flow (Basic Success Scenario)**

| Step | Actor Action | System Response |
| :---: | :--- | :--- |
| 1 | Mentor selects the PDF and target course/week. | `POST /api/materials/presigned-url` returns a temporary PUT URL (10-min expiry). |
| 2 | Mentor's browser uploads the file directly to R2. | Backend RAM untouched; 200 OK returned. |
| 3 | Mentor confirms metadata (title, course code). | `STUDY_MATERIALS` row inserted; material appears in the course library. |

**Extensions**
- **1a. Expired URL:** System issues a fresh presigned URL.
- **2a. Upload failure:** Retry prompt shown; no orphan metadata written.

---

### UC-08: Rate & Review Mentor

| Field | Description |
| :--- | :--- |
| **Use Case ID** | UC-08 |
| **Use Case Name** | Rate & Review Mentor |
| **Primary Actor** | Student / Mentee (AC-1) |
| **Supporting Actors** | Reputation Engine, Mentor's public profile |
| **Description** | Provide multi-dimensional feedback that updates the mentor's reputation. |
| **Preconditions** | Booking status is `Completed` (UC-05); student is the booking's mentee; no prior review exists for this booking. |
| **Postconditions** | Review stored; `rating_avg` recalculated; verified badge thresholds re-evaluated. |
| **Trigger** | Post-session screen or "Leave a review" prompt. |

**Main Flow (Basic Success Scenario)**

| Step | Actor Action | System Response |
| :---: | :--- | :--- |
| 1 | Student rates clarity, patience, and punctuality (1–5) and writes a comment. | Input validated. |
| 2 | Student submits. | `REVIEWS` row inserted against the booking ID. |
| 3 | — | Reputation engine recalculates the average and may award badges (e.g., "Top 5% Mentor in Algorithms"). |

**Extensions**
- **1a. Booking not completed:** Review option disabled.
- **2a. Duplicate review:** System returns the existing review (idempotent).

---

### UC-09: Track Study Progress Analytics

| Field | Description |
| :--- | :--- |
| **Use Case ID** | UC-09 |
| **Use Case Name** | Track Study Progress Analytics |
| **Primary Actor** | Student / Mentee (AC-1), Peer Mentor (AC-2) |
| **Description** | Visualize study hours, mastered topics, upcoming sessions, ratings, and retention trends. |
| **Preconditions** | User authenticated; at least one completed session exists. |
| **Postconditions** | Dashboard renders up-to-date metrics (read-only). |
| **Trigger** | User opens "Dashboard" / "Analytics". |

**Main Flow (Basic Success Scenario)**

| Step | Actor Action | System Response |
| :---: | :--- | :--- |
| 1 | User opens the analytics view. | System aggregates bookings, flashcard decks, and reviews. |
| 2 | — | Student sees hours, topics, upcoming sessions, confidence trend; mentor sees retention, teaching hours, and feedback trend. |

**Extensions**
- **1a. No history:** Empty-state illustrations with a call to action ("Find your first mentor").

---

### UC-10: Verify Mentor Credentials

| Field | Description |
| :--- | :--- |
| **Use Case ID** | UC-10 |
| **Use Case Name** | Verify Mentor Credentials |
| **Primary Actor** | Platform Administrator (AC-3) |
| **Supporting Actors** | Peer Mentor (AC-2, applicant) |
| **Description** | Confirm submitted grades/certificates before granting the verified badge. |
| **Preconditions** | Admin authenticated with admin role; a pending verification request exists (from UC-06). |
| **Postconditions** | Profile becomes `Verified` (badge shown in search) or `Rejected` with reason; applicant notified. |
| **Trigger** | Admin opens the verification queue. |

**Main Flow (Basic Success Scenario)**

| Step | Actor Action | System Response |
| :---: | :--- | :--- |
| 1 | Admin reviews the applicant's uploaded credentials. | Documents displayed from R2 with metadata. |
| 2 | Admin approves. | `is_verified = true`; badge enabled; applicant notified. |

**Extensions**
- **2a. Document tampered or unreadable:** Admin rejects with a mandatory reason; badge withheld; applicant may resubmit.

**Special Requirements**
- Target review turnaround < 24 hours; unverified profiles never display a verified badge (trust guarantee).

---

### UC-11: Moderate Content & Manage Catalogue

| Field | Description |
| :--- | :--- |
| **Use Case ID** | UC-11 |
| **Use Case Name** | Moderate Content & Manage Catalogue |
| **Primary Actor** | Platform Administrator (AC-3) |
| **Description** | Keep community standards and the global course catalogue accurate. |
| **Preconditions** | Admin authenticated with admin role. |
| **Postconditions** | Reported items warned/hidden/suspended; course codes added, corrected, or retired. |
| **Trigger** | Report received or catalogue maintenance scheduled. |

**Main Flow (Basic Success Scenario)**

| Step | Actor Action | System Response |
| :---: | :--- | :--- |
| 1 | Admin opens the reports queue. | Reported profiles/resources listed with context. |
| 2 | Admin issues a warning, hides the item, or suspends the account. | Action logged; owner notified; UI updated. |
| 3 | Admin edits the course catalogue (code, name, department). | Search facets and mentor course links refreshed. |

**Extensions**
- **1a. No reports:** Queue shows an empty state.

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
