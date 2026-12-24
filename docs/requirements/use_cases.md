# User Descriptions & Use Cases
Performed: Nguyen Minh Duc | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

## Mentora - Actors, Profiles, Tasks & Workflows
Performed: Nguyen Minh Duc | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

**Course:** CSC13002 - Introduction to Software Engineering (24C04)
**Version:** 4.0 (PA5) · **Date:** 2026-12-24
**Basis:** every flow, limit and message below is taken from the merged source on `main` (backend `mentora/features/*`, frontend `src/app/*`, `backend/migrations/*`). Anything not built is listed under *Future scope* with a reason.

---

## 1. User Descriptions
Performed: Nguyen Minh Duc | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

### 1.1 Actors Overview

Mentora serves three human actors. Students and peer mentors use the platform for study sessions. The administrator works backstage to keep mentor credentials, course resources and the course catalogue trustworthy. Three external systems support the platform.

```mermaid
flowchart LR
    subgraph External ["Actors"]
        S["Student / Mentee<br>(Primary)"]
        T["Peer Mentor<br>(Primary)"]
        A["Administrator<br>(Secondary)"]
        G["Google via Supabase Auth<br>(Supporting system)"]
        AI["Google Gemini API<br>(Supporting system)"]
        SB["Supabase Storage and Realtime<br>(Supporting system)"]
    end
    S -->|uses| P["Mentora"]
    T -->|uses| P
    A -->|manages| P
    G <-->|Google sign-in| P
    AI <-->|revision suggestions from saved notes| P
    SB <-->|resource files, study-room presence| P
```

| ID | Actor | Type | Summary |
| :--- | :--- | :--- | :--- |
| **AC-1** | Student / Mentee | Primary | A student in grades 10-12 or at university who needs help with a subject or course, books a peer mentor and revises afterwards. |
| **AC-2** | Peer Mentor | Primary | A university student or strong high-school student who publishes a teaching profile and open times, accepts learners and runs sessions. |
| **AC-3** | Administrator | Secondary | A member of the Mentora team who reviews mentor credentials, moderates reported resources and maintains the course catalogue. The role is assigned by the team, never chosen at sign-up. |
| **AC-4** | External services | Supporting | Google sign-in through Supabase Auth; the Gemini API for revision suggestions (called only by the server); Supabase Storage for resource files and Supabase Realtime for study-room presence. |

### 1.2 Persona: Minh Tran — Student / Mentee (AC-1)

| Attribute | Description |
| :--- | :--- |
| **Name / Age** | Minh Tran, 17 |
| **Role** | Grade 12 student at a high school in Ho Chi Minh City |
| **Account** | A personal Google account (the open-account policy accepts personal and school accounts) |
| **Context** | Preparing for the graduation exam in Maths and Physics. Generic AI chatbots gave him finished answers he could not explain afterwards. |
| **Goals** | (1) Find a peer who already mastered the same syllabus, (2) book a time without back-and-forth messages, (3) keep what he learned after the session. |
| **Frustrations** | Expensive tutors who do not know his school's syllabus; group study at the wrong pace; tools that hand over homework solutions. |
| **Technical proficiency** | High. Uses a laptop for study and a phone for checking times. |
| **Success criteria** | Books a suitable mentor in one sitting and leaves the session with a three-day plan, a short quiz and flashcards. |

### 1.3 Persona: An Pham — University Student / Mentee (AC-1)

| Attribute | Description |
| :--- | :--- |
| **Name / Age** | An Pham, 19 |
| **Role** | First-year university student taking introductory programming and calculus |
| **Account** | Personal Google account |
| **Context** | Struggles to connect lectures with assignments and exam topics. |
| **Goals** | Find a mentor who passed the same course (for example CS162), compare several mentors side by side and leave each session with a study plan. |
| **Frustrations** | Tutoring profiles that do not say which course they cover; lecture notes that do not show where understanding breaks down. |
| **Success criteria** | Books a mentor for the right course and can explain a difficult concept alone after the session. |

### 1.4 Persona: Linh Nguyen — Peer Mentor (AC-2)

| Attribute | Description |
| :--- | :--- |
| **Name / Age** | Linh Nguyen, 22 |
| **Role** | Fourth-year computer science student with an A+ in Data Structures; two years of informal tutoring |
| **Account** | Personal Google account, onboarded as a mentor |
| **Context** | Wants a verified record of mentoring for graduate-school and scholarship applications, and wants to help juniors without the overhead of a paid tutoring site. |
| **Goals** | (1) Show checked grades and a clear teaching scope, (2) accept only learners whose need fits, (3) keep a calendar without double bookings, (4) share cheat sheets. |
| **Frustrations** | Vague requests, double-booked slots, students asking for finished homework answers. |
| **Success criteria** | No calendar conflicts, a "Grades checked" badge and a growing record of completed sessions and reviews. |

### 1.5 Persona: Thao Le — Administrator (AC-3)

| Attribute | Description |
| :--- | :--- |
| **Name / Age** | Thao Le, 27, teaching assistant and platform operator |
| **Role** | Administrator responsible for trust and safety |
| **Account** | Administrator role granted by the Mentora team |
| **Goals** | (1) Review mentor credential evidence, (2) act on reported resources, (3) keep course codes correct. |
| **Frustrations** | Mentors who overstate their grades; outdated course codes; reports left open during exam weeks. |
| **Success criteria** | Every decision has a written reason and an audit record; an unreviewed mentor never shows a "Grades checked" badge. |

### 1.6 User Environment

| Dimension | Specification |
| :--- | :--- |
| **Client** | Responsive web application (Next.js 16.4.6, React 19.3.0, TypeScript, Tailwind CSS 4); no install required |
| **Hosting** | Vercel (web and API) with Supabase (PostgreSQL, Auth, Storage, Realtime); see `docs/deployment.md` |
| **Viewports** | Desktop 1280–1920 px and phones down to 390 px wide; the 390 px layout is checked by the browser tests |
| **Accounts** | Google sign-in only; personal and school accounts are both accepted; Mentora stores no passwords |
| **Sessions** | Two-person study room with shared notes and a whiteboard; no audio or video is recorded |
| **AI** | Gemini is called only by the server, only after a completed session and only when both participants agree |
| **Accessibility** | Labelled controls, keyboard operation and visible focus; an axe-core scan of 14 pages finds no serious problem; a full WCAG 2.2 AA audit has not been done |

### 1.7 User Tasks Summary

| ID | Actor | Task | Use case | Priority |
| :--- | :--- | :--- | :--- | :--- |
| T-1 | Student, Mentor | Sign in with Google, choose a role and sign out | UC-01 | Must |
| T-2 | Student | Describe a need and compare mentors | UC-02 | Must |
| T-3 | Student | Ask a mentor to connect | UC-12 | Must |
| T-4 | Mentor | Accept or decline learners | UC-12 | Must |
| T-5 | Mentor | Publish a teaching profile, credentials and open times | UC-06 | Must |
| T-6 | Student | Hold and book an open time, or cancel it | UC-03 | Must |
| T-7 | Student | Tell the mentor what to work on before the session | UC-13 | Should |
| T-8 | Student, Mentor | Write notes and draw together in the study room | UC-04 | Must |
| T-9 | Student, Mentor | End the session | UC-05 | Must |
| T-10 | Student, Mentor | Turn saved notes into a summary, plan, quiz and flashcards | UC-14 | Should |
| T-11 | Student | Rate the mentor | UC-08 | Must |
| T-12 | Student, Mentor | See completed sessions, hours and topics | UC-09 | Should |
| T-13 | Mentor, Student | Share, preview, download and report course resources | UC-07 | Should |
| T-14 | Administrator | Approve or reject mentor credentials | UC-10 | Must |
| T-15 | Administrator | Moderate resources and maintain the course catalogue | UC-11 | Must |
| T-16 | Student, Mentor | Ask, reply and share tips in the study feed | UC-15 | Should |
| T-17 | Administrator | Suspend an account, or restore it | UC-16 | Must |

---

## 2. User Flows
Performed: Nguyen Minh Duc | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

### 2.1 Flow A — Student: Discover, Connect, Book, Learn and Revise

```mermaid
flowchart LR
    A1["Discover<br>Sign in; describe the need;<br>compare mentors"] --> A2["Connect and book<br>Ask to connect; hold a time;<br>confirm with a topic"]
    A2 --> A3["Learn and revise<br>Brief; study room;<br>wrap-up; quiz; review"]
```

### 2.2 Flow B — Mentor: Publish, Accept and Teach

```mermaid
flowchart LR
    B1["Publish<br>Profile; credentials;<br>open times"] --> B2["Accept and teach<br>Accept learners; read the brief;<br>run the study room"]
    B2 --> B3["Reflect and share<br>Wrap-up; reviews;<br>course resources"]
```

### 2.3 Flow C — Administrator: Verify and Moderate

```mermaid
flowchart LR
    C1["Verify mentors<br>Read evidence;<br>approve or reject with a reason"] --> C2["Keep content trustworthy<br>Act on reports;<br>hide, restore or remove"]
    C2 --> C3["Maintain the catalogue<br>Add or rename courses"]
```

---

## 3. Use Case Model
Performed: Nguyen Minh Duc | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

### 3.1 System boundary and actor relationships

Rounded nodes are use cases inside the system boundary. Solid lines link actors to use cases. Dotted labelled edges show `include` and `extend` relationships. Signing in is a precondition for every other use case, so it is not drawn as an `include` on each of them.

```mermaid
flowchart LR
    S["Student (AC-1)"]
    T["Mentor (AC-2)"]
    A["Administrator (AC-3)"]
    G["Google via Supabase Auth"]
    L["Gemini API"]
    R["Supabase Storage / Realtime"]
    subgraph SYS["Mentora system boundary"]
        UC01(["UC-01 Sign in, onboard, sign out"])
        UC02(["UC-02 Discover and compare mentors"])
        UC12(["UC-12 Request and answer a connection"])
        UC03(["UC-03 Book and manage a session"])
        UC13(["UC-13 Write a pre-session brief"])
        UC04(["UC-04 Collaborate in the study room"])
        UC05(["UC-05 End the session"])
        UC14(["UC-14 Generate and use AI revision"])
        UC08(["UC-08 Rate and review the mentor"])
        UC09(["UC-09 Track study progress"])
        UC06(["UC-06 Publish profile, credentials, open times"])
        UC07(["UC-07 Share and access course resources"])
        UC10(["UC-10 Verify mentor credentials"])
        UC11(["UC-11 Moderate resources and catalogue"])
        UC15(["UC-15 Take part in the study feed"])
        UC16(["UC-16 Suspend and restore an account"])
    end
    S --- UC01
    T --- UC01
    A --- UC01
    S --- UC02
    S --- UC12
    T --- UC12
    S --- UC03
    T --- UC03
    S --- UC13
    S --- UC04
    T --- UC04
    S --- UC05
    T --- UC05
    S --- UC14
    T --- UC14
    S --- UC08
    S --- UC09
    T --- UC09
    T --- UC06
    S --- UC07
    T --- UC07
    A --- UC10
    A --- UC11
    S --- UC15
    T --- UC15
    A --- UC16
    G --- UC01
    L --- UC14
    R --- UC07
    R --- UC04
    UC03 -.->|"include: accepted connection"| UC12
    UC12 -.->|"extend: Ask to connect"| UC02
    UC13 -.->|"extend: after booking"| UC03
    UC14 -.->|"extend: from the wrap-up"| UC05
    UC08 -.->|"extend: from the wrap-up"| UC05
```

`UC-03` includes `UC-12`: a learner can see and book a mentor's open times only after the mentor accepted the connection. `UC-12` extends `UC-02` at the "Ask to connect" point. `UC-13`, `UC-14` and `UC-08` are optional extensions; skipping them never blocks booking or completion. One account has exactly one role (learner, mentor or administrator).

### 3.2 Use-case index

| ID | Use case | Primary actors | Functional group | Spec Kit folder | Implemented screen |
| :--- | :--- | :--- | :--- | :--- | :--- |
| UC-01 | Sign in, onboard and sign out | Student, Mentor, Administrator | FG1 | `specs/003-auth-identity/`, `specs/009-connected-discovery-auth-ui/` | `/login`, `/onboarding` |
| UC-02 | Discover and compare mentors | Student | FG2 | `specs/009-connected-discovery-auth-ui/`, `specs/004-mentor-profile/` | `/discover`, `/mentors/{id}` |
| UC-03 | Book and manage a session | Student, Mentor | FG3 | `specs/001-session-booking/` | `/booking` |
| UC-04 | Collaborate in the study room | Student, Mentor | FG4 | `specs/002-learning-core/`, `specs/006-workspace-sync/` | `/study-room` |
| UC-05 | End the session | Student, Mentor | FG4 | `specs/002-learning-core/` | `/study-room`, `/post-session` |
| UC-06 | Publish profile, credentials and open times | Mentor | FG2, FG1, FG3 | `specs/004-mentor-profile/`, `specs/005-credential-review/` | `/profile`, `/credentials`, `/booking` |
| UC-07 | Share and access course resources | Mentor, Student | FG9 | `specs/007-course-resources/` | `/resources` |
| UC-08 | Rate and review the mentor | Student | FG7 | `specs/013-reviews-reputation/` | `/reviews` |
| UC-09 | Track study progress | Student, Mentor | FG8 | `specs/014-progress-analytics/` | `/progress` |
| UC-10 | Verify mentor credentials | Administrator | FG1 | `specs/005-credential-review/` | `/admin` |
| UC-11 | Moderate resources and manage the catalogue | Administrator | FG9 | `specs/007-course-resources/`, `specs/012-resource-review-migration/` | `/admin/resources` |
| UC-12 | Request and answer a mentor connection | Student, Mentor | FG2, FG3 | `specs/008-mentor-connections/` | `/connections`, connect gate on `/booking` |
| UC-13 | Write a pre-session brief | Student (Mentor reads) | FG5 | `specs/002-learning-core/` | `/study-room` |
| UC-14 | Generate and use AI revision | Student, Mentor | FG6, FG5 | `specs/002-learning-core/` | `/post-session` |
| UC-15 | Take part in the study feed | Student, Mentor | FG2 | `specs/011-social-feed/` | `/feed` |
| UC-16 | Suspend and restore an account | Administrator | FG1 | `specs/015-account-suspension/` | `/admin/accounts` |

### 3.3 Future scope

These capabilities are expected of a tutoring marketplace but are not built. Each is listed with the reason, so the use cases above describe only what the code does.

| Capability | Status in the code | Reason / plan |
| :--- | :--- | :--- |
| Password sign-in and password reset | Not applicable | Mentora uses Google sign-in only and stores no passwords, so there is no password to reset. |
| Role changes by an administrator | Not built | Roles are set at onboarding (learner or mentor) and by the team in the database (administrator). Changing a role would leave bookings, reviews and profiles that belong to the old role. Suspension is built (UC-16). |
| Account deletion and personal data export | Not built | Planned before any public pilot with real minors. |
| Reschedule a booking | Not a separate action | A learner cancels and books another open time (UC-03 5a). |
| Reminders and notifications (email, push) | Not built | Sessions can be added to a calendar with the `.ics` file; open times refresh every 10 seconds. |
| No-show and attendance tracking | Not built | Only completion (UC-05) is recorded. |
| Moderation of single feed posts | Not built | An author can delete a post; an administrator can suspend the author, which hides all their posts (UC-16). |
| Mentor-initiated cancellation | Not built | The API allows only the learner to cancel. A mentor who cannot attend asks the learner to cancel. |
| Payments | Out of scope | The pilot is free; see the vision document §2.4 for the business model. |
| Favourite or saved mentors | Not built | Accepted connections (UC-12) serve as the learner's list of mentors. |
| Report or block a user | Not built | Only resources can be reported (UC-07, UC-11). Declining or removing a connection stops contact. |
| Filters by rating, verification status or availability | Not built | Discovery ranks by course, need and availability instead (UC-02). |
| Live co-editing | Not built | The study room saves numbered versions and polls for changes (UC-04). |
| Review moderation and mentor rewards ("Koban") | Not built | No reward values were decided, so none are shown. |
| Progress by period, mastery and export | Not built | The progress page shows all-time totals for the signed-in user only. |
| Meowtor chat, conversation history and rating AI answers | Not built | Meowtor is not a chatbot. It produces revision suggestions from saved notes (UC-14). |

### 3.4 Use-case diagrams per functional group

There are nine functional groups. The diagrams use two relationships:

- **include** is mandatory. The dashed arrow goes from the base use case to the included one.
- **extend** is optional or depends on a condition. The dashed arrow goes from the extension to the base use case.

Nodes with a UC number are specified in section 4. The other nodes are parts of them.

#### FG1 Authentication and roles

```mermaid
flowchart LR
    S["Student"]
    T["Mentor"]
    A["Administrator"]
    S & T & A --- U1(["UC-01 Sign in"])
    A --- U10(["UC-10 Verify credentials"])
    A --- U16(["UC-16 Suspend an account"])
    U1 -.->|include| V(["Verify the Google identity"])
    O(["Create the account and choose a role"]) -.->|"extend: first sign-in"| U1
    U10 -.->|include| R(["Write a reason and record the decision"])
    U16 -.->|include| R
```

Checking the identity always happens. Creating an account happens only once, so it extends signing in. No administrator decision exists without a reason.

#### FG2 Discovery, profiles and feed

```mermaid
flowchart LR
    S["Student"]
    T["Mentor"]
    S --- U2(["UC-02 Discover mentors"])
    T --- U6(["UC-06 Publish a profile"])
    S & T --- U15(["UC-15 Study feed"])
    S & T --- U12(["UC-12 Connection"])
    U2 -.->|include| K(["Rank with reasons"])
    C(["Compare mentors"]) -.->|"extend: two or more chosen"| U2
    U12 -.->|"extend: Ask to connect"| U2
    Y(["Reply or mark as helpful"]) -.->|"extend: a post is open"| U15
```

A search is always ranked. Comparing and asking are the learner's choice.

#### FG3 Booking

```mermaid
flowchart LR
    S["Student"]
    T["Mentor"]
    S & T --- U3(["UC-03 Book a session"])
    T --- P(["Publish open times, part of UC-06"])
    U3 -.->|include| U12(["UC-12 Accepted connection"])
    U3 -.->|include| H(["Hold the time for ten minutes"])
    X(["Cancel the session"]) -.->|"extend: before the start"| U3
    I(["Add to a calendar"]) -.->|"extend: after booking"| U3
```

There is no booking without a connection and a hold. Cancelling and the calendar file are optional.

#### FG4 Study room

```mermaid
flowchart LR
    S["Student"]
    T["Mentor"]
    S & T --- U4(["UC-04 Work in the study room"])
    S & T --- U5(["UC-05 End the session"])
    U4 -.->|include| V(["Save a numbered version"])
    C(["Resolve a save conflict"]) -.->|"extend: the partner saved first"| U4
    H(["Look at an earlier version"]) -.->|"extend: on request"| U4
    U5 -.->|include| L(["Lock notes and booking"])
```

Every save makes a version. A conflict is an exception, so it extends the work in the room.

#### FG5 Meowtor before and after the session

```mermaid
flowchart LR
    S["Student"]
    T["Mentor"]
    S --- U13(["UC-13 Write a brief"])
    T --- D(["Read the brief"])
    S & T --- U14(["UC-14 AI revision"])
    U13 -.->|"extend: optional"| U3(["UC-03 Book a session"])
    U14 -.->|include| K(["Agree, both people"])
    U14 -.->|include| Q(["Check the notes for unsafe requests"])
```

The brief is optional. Consent and the check of the notes are never skipped.

#### FG6 Revision material

```mermaid
flowchart LR
    S["Student"]
    T["Mentor"]
    G["Gemini"]
    S & T --- U14(["UC-14 AI revision"])
    G --- U14
    U14 -.->|include| O(["Check the answer and store it with the note version"])
    U14 -.->|"extend: optional"| U5(["UC-05 End the session"])
    Z(["Practise the quiz and flashcards"]) -.->|"extend: revision exists"| U14
    N(["Study without AI"]) -.->|"extend: no consent or provider down"| U14
```

A learner can always study from the notes, with or without AI.

#### FG7 Reviews

```mermaid
flowchart LR
    S["Student"]
    S --- U8(["UC-08 Rate the mentor"])
    U8 -.->|include| E(["Check the completed session"])
    U8 -.->|include| M(["Update the averages"])
    U8 -.->|"extend: from the wrap-up"| U5(["UC-05 End the session"])
    C(["Add a comment"]) -.->|"extend: optional"| U8
```

Only a completed session can be rated, once.

#### FG8 Progress

```mermaid
flowchart LR
    S["Student"]
    T["Mentor"]
    S & T --- U9(["UC-09 Track progress"])
    U9 -.->|include| C(["Count own completed sessions"])
    R(["Show review averages"]) -.->|"extend: the person is a mentor"| U9
    N(["Suggest a next step"]) -.->|"extend: no session yet"| U9
```

The numbers come from stored sessions of the signed-in person only.

#### FG9 Course resources

```mermaid
flowchart LR
    S["Student"]
    T["Mentor"]
    A["Administrator"]
    S & T --- U7(["UC-07 Share and use resources"])
    A --- U11(["UC-11 Moderate"])
    F(["Upload a file"]) -.->|"extend: the person is a mentor"| U7
    F -.->|include| K(["Check type and size"])
    P(["Report a file"]) -.->|"extend: a problem was found"| U7
    U11 -.->|include| R(["Write a reason and record the action"])
    C(["Add or rename a course"]) -.->|"extend: catalogue changes"| U11
```

Every upload is checked. Reporting is optional and starts the work of the administrator.

### 3.5 User stories

Each story says who wants what and why, and how we know that it works. Stories that are not built are in the product backlog in Jira (label `product-backlog`).

| ID | Group | As a … | I want to … | so that … | Accepted when | Use case |
| --- | --- | --- | --- | --- | --- | --- |
| US-01 | FG1 | learner | sign in with the Google account I already have | I do not need another password | A new account asks for the role once; the next sign-in goes straight to my start page | UC-01 |
| US-02 | FG1 | learner | come back to the page I opened | signing in does not lose my place | The address inside Mentora is kept; an outside address is refused | UC-01 |
| US-03 | FG1 | mentor | send evidence of my grades | learners can trust my profile | One waiting claim per kind; I see the decision with its reason | UC-06, UC-10 |
| US-04 | FG1 | administrator | stop an account with a written reason | people are safe | It works at the next click of that person; future sessions are cancelled; finished work stays | UC-16 |
| US-05 | FG2 | learner | describe my problem in my own words | I do not need to know the right course code | Results show which of my words matched | UC-02 |
| US-06 | FG2 | learner | compare mentors side by side | I can choose by facts | Level, courses, checked grades and completed sessions are shown for each | UC-02 |
| US-07 | FG2 | mentor | decide when my profile is visible | I can prepare it first | A hidden profile is not found by search or by address | UC-06 |
| US-08 | FG2 | mentor | accept or decline each learner | I help with topics I know | Only after accepting are my times visible to that learner | UC-12 |
| US-09 | FG2 | learner | ask a small question to everyone | I get help without a session | Others can reply and mark the post as helpful; I can delete my post | UC-15 |
| US-10 | FG3 | mentor | offer several times in one step | my week is ready quickly | Times in the past and overlapping times are refused | UC-06 |
| US-11 | FG3 | learner | hold a time while I write my topic | nobody takes it from me | The hold lasts ten minutes; others see that somebody is booking | UC-03 |
| US-12 | FG3 | learner | cancel before the start | the mentor can help someone else | The time is open again; the record stays in the history | UC-03 |
| US-13 | FG4 | learner | write and draw together with my mentor | we see the same solution | My partner sees a save without reloading | UC-04 |
| US-14 | FG4 | mentor | keep my text when my partner saved first | no work is lost | I see both versions and choose | UC-04 |
| US-15 | FG4 | learner | end the session | the notes stay as we left them | Nobody can change them afterwards | UC-05 |
| US-16 | FG5 | learner | tell my mentor where I am stuck | we use the hour well | The mentor reads it before the session; no AI is involved | UC-13 |
| US-17 | FG5 | learner | decide whether my notes go to an AI | I stay in control | Nothing is sent before both of us agree; I can take it back | UC-14 |
| US-18 | FG6 | learner | get a plan and a quiz from our notes | I can revise the next days | A three-day plan, three to five questions, flashcards, marked as suggestions | UC-14 |
| US-19 | FG6 | learner | study when the AI does not work | my evening is not lost | The notes stay readable and I can try again | UC-14 |
| US-20 | FG7 | learner | rate clarity, patience and punctuality | others can choose better | Once per finished session, 1 to 5 | UC-08 |
| US-21 | FG7 | mentor | see my averages | I know what to improve | Averages of all reviews, two decimals | UC-08, UC-09 |
| US-22 | FG8 | learner | see my sessions, hours and topics | I notice that I am moving | Only finished sessions count; nobody else sees them | UC-09 |
| US-23 | FG9 | mentor | share a PDF for a course and week | my learners find it | PDF up to 50 MB; a Vietnamese file name works | UC-07 |
| US-24 | FG9 | learner | report a wrong or copied file | others are not misled | One report per person and file, with a reason | UC-07 |
| US-25 | FG9 | administrator | hide, restore or remove a reported file | the library stays useful | Every action needs a reason and is recorded; a removal is final | UC-11 |

## 4. Detailed Use-Case Specifications
Performed: Nguyen Minh Duc | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

Each specification lists every alternative and exception flow that the code handles, with the HTTP status and the message the user sees. Screenshots were captured on 2026-11-28 from the running application with local demo accounts. Each caption says what the screen shows. The revision screens in UC-14 use the deterministic test provider of the browser rehearsal, not Gemini; the test provider also simulates one Gemini outage.

### UC-01: Sign in, onboard and sign out

| Field | Specification |
| :--- | :--- |
| **Use-case ID** | UC-01 |
| **Use-case name** | Sign in, onboard and sign out |
| **Actor(s)** | Student (AC-1), Mentor (AC-2), Administrator (AC-3) |
| **Supporting actors** | Google, through Supabase Auth |
| **Description** | Authenticate with Google, create the Mentora account on first sign-in with the role the person chooses, open the right home page, and end the session on request. |
| **Preconditions** | The person has a personal or school Google account. The server has Google sign-in configured. |
| **Trigger** | The person opens Mentora and chooses **Continue with Google**, or opens any protected page while signed out. |
| **Related use cases** | Precondition of every other use case. UC-16 can end the access. |
| **Postconditions — success** | The server knows the user and the role; learners land on `/discover` and mentors on `/booking`, or on the page they first asked for. After sign-out no session remains. |
| **Postconditions — failure** | No account, role or session is created; the sign-in page explains what happened and offers to try again. |

**Basic flow / main success scenario**

| Step | Actor action | System response |
| :---: | :--- | :--- |
| 1 | Choose **Continue with Google**. | Redirect to Google through Supabase Auth. If the Supabase project has Google disabled, the server's own OAuth flow is used, protected by a single-use state value. |
| 2 | Pick a Google account and allow access. | Return to Mentora. The server checks the access token with Supabase on every request; it never trusts a user ID or email sent by the browser. |
| 3 | First sign-in only: choose **I'm stuck on something** (learner) or **I can help someone** (mentor), enter a display name, then describe the need (learner) or the topics you can help with (mentor). | Create the account with the chosen role and link it to the Google identity. Administrator cannot be chosen here. |
| 4 | Continue. | Open the role's home page, or the page requested before sign-in. |
| 5 | Later, choose **Sign out** in the top bar. | End the Supabase session and delete the server session cookie; show the sign-in page. |

![UC-01 main flow: the sign-in card. Google sign-in is not configured on the local rehearsal server, so only the labelled demo accounts are offered.](../analysis-and-design/screenshots/pa4/uc-01-main-sign-in.png)

*Figure UC-01-1. Sign-in card on the local rehearsal server.*

![UC-01 step 3: a first-time user chooses learner or mentor; administrator is not offered.](../analysis-and-design/screenshots/pa4/uc-01-3-onboarding-role.png)

*Figure UC-01-2. Onboarding step 1: the role choice. The left card previews what other people will see.*

![UC-01 step 3: the display name other people will see.](../analysis-and-design/screenshots/pa4/uc-01-3-onboarding-profile.png)

*Figure UC-01-3. Onboarding step 2: the display name.*

![UC-01 step 3 (learner): the need written in the learner's own words, with an optional course code.](../analysis-and-design/screenshots/pa4/uc-01-3-onboarding-need.png)

*Figure UC-01-4. Onboarding step 3 for a learner.*

![UC-01 step 3 (mentor): topics the mentor can help with, entered as tags.](../analysis-and-design/screenshots/pa4/uc-01-3-onboarding-mentor.png)

*Figure UC-01-5. Onboarding step 3 for a mentor.*

**Alternative and exception flows**

- **1a. Google sign-in is not configured on this server.** The card shows "Google sign-in is not set up on this server yet." Demo accounts appear only when the server runs with `MENTORA_DEMO_AUTH=1` for local rehearsal (Figure UC-01-1).
- **2a. The person cancels at Google or refuses consent.** Mentora returns to `/login?error=access_denied` and shows "You cancelled Google sign-in or did not grant consent. Nothing was saved — try again when you are ready." No account is created.

![UC-01 alternative 2a: consent refused at Google.](../analysis-and-design/screenshots/pa4/uc-01-2a-consent-denied.png)

*Figure UC-01-6. Alternative 2a: the person cancelled at Google.*

- **2b. The sign-in attempt expired or was already used.** The single-use state does not match (HTTP 401 `invalid_state`), or the provider exchange fails. Mentora returns to the sign-in page. A reused or expired attempt shows "This sign-in attempt expired or was already used. Start again."; other provider failures show "Google sign-in could not be completed. Please try again."

![UC-01 alternative 2b: an expired or reused sign-in attempt.](../analysis-and-design/screenshots/pa4/uc-01-2b-attempt-expired.png)

*Figure UC-01-7. Alternative 2b: the attempt could not be completed.*

- **2c. The email already belongs to an account linked to a different Google sign-in.** HTTP 409 `account_exists`: "This email is already linked to another sign-in." An unconfirmed email is never used to link accounts, so a stranger cannot take over an existing account by registering its address.
- **3a. Display name missing.** The step does not advance and shows "Enter the name other people will see."

![UC-01 alternative 3a: the display name is required.](../analysis-and-design/screenshots/pa4/uc-01-3a-missing-name.png)

*Figure UC-01-8. Alternative 3a: missing display name.*

- **3b. The sign-up ticket expired or was already used.** HTTP 409 `ticket_invalid`: "This sign-up expired or was already used. Sign in again." Entered values stay on screen.

![UC-01 alternative 3b: an expired sign-up ticket.](../analysis-and-design/screenshots/pa4/uc-01-3b-signup-expired.png)

*Figure UC-01-9. Alternative 3b: the sign-up expired before it was finished.*

- **3c. A request asks for a role other than learner or mentor.** HTTP 403 `role_not_allowed`: "Choose learner or mentor to continue." Administrator accounts are created only by the Mentora team.
- **3d. The account is already set up.** HTTP 409 `already_onboarded`; the user is sent to the home page instead.
- **4a. Returning user.** Steps 3 is skipped and the saved role decides the home page.
- **4b. The session expired.** Any protected request returns HTTP 401 and the page sends the user to `/login?reason=expired`, which shows "Your session expired. Sign in again to continue where you left off." The original page is kept as the return target.

![UC-01 alternative 4b: the session expired.](../analysis-and-design/screenshots/pa4/uc-01-4b-session-expired.png)

*Figure UC-01-10. Alternative 4b: sign in again to continue.*

- **4c. Signed in with Google but onboarding not finished.** Every API except onboarding, `/api/me` and sign-out answers HTTP 403 "Finish onboarding before using Mentora."

**Special requirements**

- Google sign-in only. Mentora stores no passwords, so there is no password reset flow.
- The local rehearsal session is a random token in an `HttpOnly`, `SameSite=Strict` cookie, marked `Secure` on HTTPS; the database stores only its SHA-256 hash. Hosted users present a Supabase access token that the server verifies with Supabase.
- Sign-in return targets are limited to same-site paths, so the `next` parameter cannot redirect to another site.

- **4d. The account is suspended (UC-16).** Every way to sign in returns to `/login?error=suspended` with "This account is suspended. Contact the Mentora team if you think this is a mistake." No session is opened.

**Future scope:** role changes by an administrator, account deletion and data export (§3.3).

---

### UC-02: Discover and compare mentors

| Field | Specification |
| :--- | :--- |
| **Use-case ID** | UC-02 |
| **Use-case name** | Discover and compare mentors |
| **Actor(s)** | Student (AC-1) |
| **Supporting actors** | None. Ranking is deterministic and never calls an AI service. |
| **Description** | The learner describes what they are stuck on in their own words, sees published mentors ranked by fit with the reasons shown, compares them and opens a profile. |
| **Preconditions** | The learner is signed in. At least one mentor has a published profile. |
| **Trigger** | The learner opens **Find a mentor** or arrives from the landing page with a need. |
| **Related use cases** | Extended by UC-12 (**Ask to connect**). Uses what UC-06 publishes and the state decided in UC-10. |
| **Postconditions — success** | Ranked mentor cards are shown; the learner can open a profile or ask a mentor to connect (UC-12). |
| **Postconditions — failure** | The search terms stay on screen; no unpublished profile and no unchecked "verified" claim is shown. |

**Basic flow / main success scenario**

| Step | Actor action | System response |
| :---: | :--- | :--- |
| 1 | Describe the need (for example "AVL tree rotations before my midterm"), optionally add subject, course code and level, and choose **Show my mentors**. | `GET /api/mentors` with `goal`, `subject`, `course`, `level`. Only published profiles are searched. |
| 2 | Read the results. | Rank with the `stored-profile-v1` strategy: up to 60 points when the mentor teaches the course, up to 30 for words of the need found in the profile, and 10 when the mentor has open times. Each card shows the fit score, the reasons in plain words, the credential status and the courses. Twenty cards load at a time; the next page loads before the learner reaches the end. |
| 3 | Switch between **Compare** (grid, the default) and **One at a time** (a card deck). | Keep the choice for this browser. |
| 4 | Choose **Profile**. | Open `/mentors/{id}`: headline, experience, languages, what the mentor helps with and does not help with, completed sessions and review averages. Open times stay locked until the mentor accepts the learner. |
| 5 | Choose **Ask to connect**. | Continue with UC-12. |

![UC-02 main flow: ranked mentors in the Compare grid with fit scores and reasons.](../analysis-and-design/screenshots/pa4/uc-02-main-results.png)

*Figure UC-02-1. Results for "AVL tree rotations before my midterm" in course CS162. The second mentor shows "Grades not checked yet".*

![UC-02 step 3: the One at a time deck.](../analysis-and-design/screenshots/pa4/uc-02-3-one-at-a-time.png)

*Figure UC-02-2. The same results as a card deck.*

![UC-02 step 4: a mentor's public profile.](../analysis-and-design/screenshots/pa4/uc-02-4-mentor-profile.png)

*Figure UC-02-3. Public profile with teaching scope, track record and locked open times.*

![UC-02 step 5: Ask to connect from the profile.](../analysis-and-design/screenshots/pa4/uc-02-5-ask-to-connect.png)

*Figure UC-02-4. Step 5: the learner asks the mentor to connect, with an optional message.*

**Alternative and exception flows**

- **1a. The learner is not signed in.** The page sends them to sign-in and returns to the same search afterwards.

![UC-02 alternative 1a: signed-out visitors are sent to sign-in.](../analysis-and-design/screenshots/pa4/uc-02-1a-signed-out.png)

*Figure UC-02-5. Alternative 1a: sign-in before browsing mentors.*

- **1b. A field is longer than allowed.** The API rejects a need over 500 characters, or a course or subject over 100, with HTTP 422.
- **2a. No mentor fits.** The page shows "No mentor fits this yet" and keeps the text so the learner can change it or choose **Start over**.

![UC-02 alternative 2a: no mentor fits the need.](../analysis-and-design/screenshots/pa4/uc-02-2a-no-results.png)

*Figure UC-02-6. Alternative 2a: empty result with the search kept.*

- **2b. The search fails** (network or server error). An alert shows "Mentor search is unavailable." with **Try again**. Results already loaded stay visible when only the next page fails.
- **2c. The mentor's credentials are not approved.** The card shows "Grades not checked yet"; only an administrator's approval (UC-10) turns it into "Grades checked" (Figure UC-02-1).
- **4a. The profile does not exist or is unpublished.** HTTP 404 `mentor_not_found`; the page says the profile is not available and links back to the search.

![UC-02 alternative 4a: the profile is not available.](../analysis-and-design/screenshots/pa4/uc-02-4a-profile-missing.png)

*Figure UC-02-7. Alternative 4a: unknown or unpublished mentor.*

- **5a. The learner already asked or is already connected.** The card shows the current state instead of a second request (UC-12 alternative 1a).

**Special requirements**

- The score is labelled "Profile relevance points (not a success probability)". It never claims checked credentials; that status comes only from UC-10.
- Browsing needs sign-in. Profiles describe students, including high-school students, so only members of the community can see them, and anonymous scraping is not possible. This is a deliberate difference from public tutoring catalogues.

**Future scope:** filters by rating, credential status and availability; saving favourite mentors (§3.3).

---

### UC-03: Book and manage a session

| Field | Specification |
| :--- | :--- |
| **Use-case ID** | UC-03 |
| **Use-case name** | Book and manage a session |
| **Actor(s)** | Student (AC-1), Mentor (AC-2) |
| **Supporting actors** | None. Holds and bookings are decided by PostgreSQL locks and constraints. |
| **Description** | A mentor publishes open times. A connected learner holds one for ten minutes, adds a topic and confirms; both participants then see the session and its private study room. The learner can cancel before it starts. |
| **Preconditions** | The learner is signed in and has an accepted connection with the mentor (UC-12, included). The mentor has published at least one future time. |
| **Trigger** | The mentor publishes availability, or the learner opens **Sessions** for a mentor. |
| **Related use cases** | Includes UC-12: an accepted connection is always needed. Extended by UC-13. Followed by UC-04. |
| **Postconditions — success** | Exactly one confirmed booking exists for the time; it has one study room; only its learner and mentor can see it. A cancellation keeps the record and frees the time. |
| **Postconditions — failure** | No double booking and no booking for an outsider is saved; the learner's topic text is kept for another attempt. |

**Basic flow / main success scenario**

| Step | Actor action | System response |
| :---: | :--- | :--- |
| 1 | Mentor paints open times on the week grid, or types a start time (Vietnam time) and a length of 30, 60, 90 or 120 minutes. | Check the mentor role, a future time with a time zone, and no overlap with the mentor's other times; save the slots. |
| 2 | Learner picks an open time. | Lock the slot row, check the connection and create a hold that ends after 10 minutes of database time. Show a countdown. |
| 3 | Learner enters a topic (3–160 characters) and optional questions (up to 2,000). | Keep the draft in the form. |
| 4 | Learner chooses **Confirm booking**. | In one transaction, recheck the hold owner and expiry, the connection and that the time is still free; save the booking and create its study room. |
| 5 | Either participant opens **Sessions**. | List the participant's own bookings; offer **Open the study room** and **Add to calendar (.ics)**. |

![UC-03 step 1: the mentor's week grid and the publish form.](../analysis-and-design/screenshots/pa4/uc-03-1-mentor-availability.png)

*Figure UC-03-1. Mentor view of open times.*

![UC-03 steps 2–3: a held time with its countdown and the topic form.](../analysis-and-design/screenshots/pa4/uc-03-2-slot-held.png)

*Figure UC-03-2. Learner view: the time is held for 10 minutes while the topic is entered.*

![UC-03 step 4: the confirmed session.](../analysis-and-design/screenshots/pa4/uc-03-4-confirmed.png)

*Figure UC-03-3. Confirmation with links to the study room and the calendar file.*

![UC-03 step 5: the learner's bookings.](../analysis-and-design/screenshots/pa4/uc-03-5-my-bookings.png)

*Figure UC-03-4. "Your bookings": two upcoming sessions, and a cancelled one under History.*

**Alternative and exception flows**

- **1a. A learner tries to publish a time.** HTTP 403; only mentors publish.
- **1b. The time is in the past or has no time zone.** HTTP 422 "Choose a future time including a timezone."
- **1c. The time overlaps another open time of the same mentor.** HTTP 409 "This time overlaps your existing availability." The form keeps its values.

![UC-03 alternative 1c: overlapping availability is rejected.](../analysis-and-design/screenshots/pa4/uc-03-1b-overlap-rejected.png)

*Figure UC-03-5. Alternative 1c: the overlap message under the publish form.*

- **2a. The learner is not connected with this mentor.** The mentor's times are not listed, and a direct hold request returns HTTP 404 "This slot is unavailable." The page shows the connect gate instead (UC-12, Figure UC-12-1).
- **2b. Another learner is holding the time.** It is shown as taken; a hold request returns HTTP 409 "Another learner is holding this slot. Choose another time."

![UC-03 alternative 2b: a time held by another learner appears as taken.](../analysis-and-design/screenshots/pa4/uc-03-2a-held-by-another.png)

*Figure UC-03-6. Alternative 2b: a second learner's view while the first learner holds 14:00.*

- **2c. The time was just booked.** HTTP 409 "This slot was just booked. Choose another time."
- **2d. The time has started.** HTTP 404 "This slot is unavailable."
- **3a. The topic is shorter than 3 characters.** **Confirm booking** stays disabled; the API also rejects it with "Enter a topic of at least 3 characters."

![UC-03 alternative 3a: a too-short topic keeps Confirm disabled.](../analysis-and-design/screenshots/pa4/uc-03-3a-topic-too-short.png)

*Figure UC-03-7. Alternative 3a: topic "ab" is too short.*

- **4a. The hold expired.** HTTP 409 "Your hold expired or is not yours. Select the slot again." The panel shows "Your hold ended" with **Hold this time again**, keeping the topic and questions.
- **4b. The mentor removed the connection during the hold.** HTTP 404 "Slot not found."; the connect gate returns.
- **4c. Two learners confirm at the same moment.** The row lock and the unique confirmed-booking constraint let exactly one succeed; the other receives HTTP 409 "This slot was just booked."
- **5a. The learner cancels a future session.** **Cancel booking** asks "Cancel this session?"; **Yes, cancel** saves the status *cancelled*, keeps the record and frees the time. **Keep session** changes nothing.

![UC-03 alternative 5a: the cancel confirmation.](../analysis-and-design/screenshots/pa4/uc-03-5c-cancel-confirm.png)

*Figure UC-03-8. Alternative 5a: the learner is asked to confirm the cancellation.*

- **5b. The session has started or was completed.** HTTP 409 "Past sessions cannot be cancelled." or "Completed sessions cannot be cancelled." The list still shows **Cancel booking** on a completed session until its start time passes; the server refuses the request.
- **5c. Someone else's booking ID is used.** HTTP 404 "Booking not found."; nothing is read, cancelled or exported.
- **5d. The calendar file of a cancelled booking is requested.** HTTP 404 "Confirmed booking not found."
- **5e. The connection is removed after confirmation.** The confirmed booking stays; new holds with that mentor are refused.

**Special requirements**

- All times are shown in Vietnam time (UTC+7). Open times refresh every 10 seconds, and the server checks again on confirmation.
- Bookings are protected by row-level security: only the learner and the mentor can read a booking.
- The session is a free peer session; no payment is taken and no meeting link or email is sent.

**Future scope:** a single *reschedule* action (today: cancel and book again), reminders, mentor cancellation, no-show tracking and an advance-booking limit (mentors control how far ahead they publish) (§3.3).

---

### UC-04: Collaborate in the study room

| Field | Specification |
| :--- | :--- |
| **Use-case ID** | UC-04 |
| **Use-case name** | Collaborate in the study room |
| **Actor(s)** | Student (AC-1), Mentor (AC-2) |
| **Supporting actors** | Supabase Realtime, for presence only |
| **Description** | The two participants of a confirmed booking write shared notes and draw on a whiteboard. Each save creates a numbered version; nothing is overwritten silently. |
| **Preconditions** | The user is the learner or the mentor of a confirmed booking. |
| **Trigger** | A participant chooses **Open the study room**. |
| **Related use cases** | Follows UC-03. Followed by UC-05. |
| **Postconditions — success** | Notes and board are saved as version *n*, visible to both participants and kept for UC-05 and UC-14. |
| **Postconditions — failure** | Outsiders see nothing; a participant's unsaved draft is never discarded by the other participant's save. |

**Basic flow / main success scenario**

| Step | Actor action | System response |
| :---: | :--- | :--- |
| 1 | Open the room. | Check that the user is a participant and the booking is confirmed; show the topic, notes, whiteboard and whether the partner is in the room. |
| 2 | Write notes (up to 12,000 characters) and draw. | The whiteboard offers pen, highlighter, eraser, line, arrow, rectangle, ellipse, text and sticky notes (up to 200 elements), undo and redo, and per-user zoom. |
| 3 | Choose **Save**. | Save version *n + 1* only if the user edited version *n*; show "Saved as version *n + 1*." |
| 4 | Keep working. | Poll for newer versions and load them when the user has no unsaved changes; list every saved version in **Version history**. |
| 5 | Optionally choose **Follow** the partner. | Move the view with the partner's view (Supabase Realtime presence). |

![UC-04 main flow: shared notes, whiteboard and presence.](../analysis-and-design/screenshots/pa4/uc-04-main-study-room.png)

*Figure UC-04-1. The study room after the learner saved version 1.*

![UC-04 step 4: version history.](../analysis-and-design/screenshots/pa4/uc-04-4-version-history.png)

*Figure UC-04-2. Every saved version is kept with its author and time.*

**Alternative and exception flows**

- **1a. The user is not a participant.** HTTP 404 "Workspace not found." No topic, notes or brief is revealed.

![UC-04 alternative 1a: an outsider cannot open the room.](../analysis-and-design/screenshots/pa4/uc-04-1a-outsider-denied.png)

*Figure UC-04-3. Alternative 1a: another learner opens the room link.*

- **1b. The booking was cancelled.** HTTP 409 "The booking was cancelled; workspace access is closed."

![UC-04 alternative 1b: the room of a cancelled booking is closed.](../analysis-and-design/screenshots/pa4/uc-04-1b-cancelled-room.png)

*Figure UC-04-4. Alternative 1b: cancelled booking.*

- **1c. The partner has not opened the room.** The presence line says "*Name* hasn't opened the room yet"; the user can still write.
- **3a. A newer version was saved while the user has unsaved changes.** A banner says "A newer version (v*n*) was saved… You have unsaved changes, so it was not loaded." with **Load it**.

![UC-04 alternative 3a: a newer version is waiting.](../analysis-and-design/screenshots/pa4/uc-04-3a-newer-version.png)

*Figure UC-04-5. Alternative 3a: the mentor saved version 2 while the learner was typing.*

- **3b. The user saves on top of an older version.** HTTP 409 `stale_notes`. The conflict panel keeps the draft and offers **Load their version** or **Save mine as the next version**; both versions stay in history.

![UC-04 alternative 3b: the save conflict panel.](../analysis-and-design/screenshots/pa4/uc-04-3b-save-conflict.png)

*Figure UC-04-6. Alternative 3b: resolving a conflicting save without losing either text.*

- **3c. The board data is invalid** (more than 200 elements, coordinates outside the board, notes over 12,000 characters). HTTP 422; nothing is saved.
- **4a. Version history cannot be loaded.** The panel shows "Version history is unavailable right now."; notes still work.
- **5a. The session was ended (UC-05).** Notes and board are read-only, **Save** is hidden and the API answers HTTP 409 "Completed notes are read-only."

![UC-04 alternative 5a: read-only room after completion.](../analysis-and-design/screenshots/pa4/uc-04-5a-read-only-after-completion.png)

*Figure UC-04-7. Alternative 5a: the completed session's notes are read-only.*

**Special requirements:** no audio or video is recorded. Presence works through Supabase Realtime when configured and between tabs of the same browser otherwise.

**Future scope:** simultaneous character-by-character co-editing; AI formatting and `#quiz` tags inside the notes (§3.3).

---

### UC-05: End the session

| Field | Specification |
| :--- | :--- |
| **Use-case ID** | UC-05 |
| **Use-case name** | End the session |
| **Actor(s)** | Student (AC-1), Mentor (AC-2) |
| **Supporting actors** | None |
| **Description** | Either participant ends the session. The saved notes become read-only and both participants move to the wrap-up page, where they can generate revision (UC-14) and the learner can rate the mentor (UC-08). |
| **Preconditions** | A participant of a confirmed booking whose room has at least one saved version and no unsaved changes. |
| **Trigger** | A participant chooses **End session** in the study room. |
| **Related use cases** | Follows UC-04. Extended by UC-14 and UC-08. |
| **Postconditions — success** | The session has a completion time; the notes are final. |
| **Postconditions — failure** | The session stays open and no notes are lost. |

**Basic flow / main success scenario**

| Step | Actor action | System response |
| :---: | :--- | :--- |
| 1 | Choose **End session**. | Ask "End this session for both of you? Notes and the board become read-only, and you go to the wrap-up." |
| 2 | Confirm. | Record the completion time (a second request keeps the first time) and open `/post-session`, which shows "Completed". |
| 3 | Choose what to do next. | Offer revision (UC-14) and **Rate this session** (UC-08). |

![UC-05 step 1: the end-session confirmation.](../analysis-and-design/screenshots/pa4/uc-05-main-end-confirm.png)

*Figure UC-05-1. The participant confirms that the notes become read-only.*

![UC-05 step 2: the wrap-up page after completion.](../analysis-and-design/screenshots/pa4/uc-05-2-wrap-up-completed.png)

*Figure UC-05-2. Wrap-up: completed session, consent for revision and the rating link.*

**Alternative and exception flows**

- **1a. Nothing has been saved yet.** The prompt says "Save some notes first. The wrap-up is built from the saved notes." and offers only **Keep working**; the API would answer HTTP 409 `notes_required`.

![UC-05 alternative 1a: no saved notes yet.](../analysis-and-design/screenshots/pa4/uc-05-1a-no-saved-notes.png)

*Figure UC-05-3. Alternative 1a: the session cannot end before a first save.*

- **1b. There are unsaved changes.** The prompt says "Save your changes first." and offers only **Keep working**.
- **1c. The booking was cancelled.** HTTP 409 "The booking was cancelled; workspace access is closed."
- **2a. Both participants end the session.** The first completion time is kept; no error is shown.
- **2b. Changes after completion.** Editing notes, the pre-session brief or cancelling the booking returns HTTP 409.

**Future scope:** separate mentor wrap-up notes, attendance and no-show recording (§3.3).

---

### UC-06: Publish mentor profile, credentials and open times

| Field | Specification |
| :--- | :--- |
| **Use-case ID** | UC-06 |
| **Use-case name** | Publish mentor profile, credentials and open times |
| **Actor(s)** | Mentor (AC-2) |
| **Supporting actors** | Administrator (decides credentials in UC-10) |
| **Description** | A mentor writes a teaching profile, publishes it so learners can find it, submits evidence of grades or qualifications for review, and publishes open times (UC-03 step 1). |
| **Preconditions** | The user is signed in with the mentor role. |
| **Trigger** | The mentor opens **Profile**, **Credentials** or **Sessions**. |
| **Related use cases** | Its credential claim is decided in UC-10. Its open times are booked in UC-03. |
| **Postconditions — success** | A published profile appears in discovery (UC-02); submitted credentials wait for review; open times can be booked by connected learners. |
| **Postconditions — failure** | Unpublished profiles stay hidden; no credential status changes without an administrator. |

**Basic flow / main success scenario**

| Step | Actor action | System response |
| :---: | :--- | :--- |
| 1 | Fill in headline (up to 120 characters), experience (up to 1,000), languages (up to 10), biography (up to 2,000), courses and subjects (up to 20 tags of 1–100 characters), school level, what you help with and what you do not, then tick **Published** and save. | `PUT /api/mentors/me/profile` saves the profile; a published profile becomes searchable at once. |
| 2 | On **Credentials**, choose a kind (degree, certificate, licence or experience), describe the evidence (3–1,000 characters) and submit. | Save the claim as *pending* and list it under "Your claims". Public cards show "Grades not checked yet" until approval. |
| 3 | Publish open times. | See UC-03 step 1. |

![UC-06 step 1: the mentor profile editor.](../analysis-and-design/screenshots/pa4/uc-06-main-profile-editor.png)

*Figure UC-06-1. Profile editor with scope fields and the Published switch.*

![UC-06 step 2: a pending credential claim.](../analysis-and-design/screenshots/pa4/uc-06-2-credential-pending.png)

*Figure UC-06-2. The submitted certificate waits for an administrator.*

**Alternative and exception flows**

- **1a. A learner calls the profile API.** HTTP 403 "Only mentors can publish a teaching profile."
- **1b. A field is too long or a tag is empty.** HTTP 422, for example "Tags must contain 1–100 characters." Nothing is saved.
- **1c. The mentor unticks Published.** The profile disappears from discovery; existing bookings are kept.
- **2a. A claim of the same kind is already pending.** HTTP 409 `credential_pending`: "That credential type is already awaiting review." A rejected kind may be submitted again.

![UC-06 alternative 2a: a second claim of the same kind while one is pending.](../analysis-and-design/screenshots/pa4/uc-06-2a-duplicate-pending.png)

*Figure UC-06-3. Alternative 2a: duplicate pending claim refused.*

- **2b. A learner submits a credential.** HTTP 403 "Only mentors can submit credentials."
- **3a. The open time overlaps or is in the past.** See UC-03 alternatives 1b and 1c.

**Special requirements:** evidence is described in text; no document upload is stored for credentials, so no identity documents of minors are kept.

---

### UC-07: Share and access course resources

| Field | Specification |
| :--- | :--- |
| **Use-case ID** | UC-07 |
| **Use-case name** | Share and access course resources |
| **Actor(s)** | Mentor (AC-2) uploads; Student (AC-1) and Mentor read and report |
| **Supporting actors** | Supabase Storage (hosted) or a local folder (rehearsal) |
| **Description** | A mentor uploads a PDF study resource for a catalogue course and week. Signed-in users browse by course, preview, download and report a problem file. |
| **Preconditions** | The uploader is a mentor with a published profile; the course exists in the catalogue (UC-11). |
| **Trigger** | The user opens **Resources**. |
| **Related use cases** | A report is decided in UC-11. |
| **Postconditions — success** | The file is stored under an opaque name; its metadata is listed for every signed-in user until it is hidden or removed. |
| **Postconditions — failure** | No partial file or orphan record is kept; the form keeps its values. |

**Basic flow / main success scenario**

| Step | Actor action | System response |
| :---: | :--- | :--- |
| 1 | Mentor chooses a course, enters title (up to 200 characters), topic (up to 200) and week (1–52), picks a PDF and chooses **Upload resource**. | Check the role, the published profile and the course; check the file name, the PDF type and signature, that it is not empty and that it is at most 50 MB; store the file, then the record. |
| 2 | A user browses resources, optionally by course. | List visible resources with course, week, topic, uploader and size. |
| 3 | Choose **Preview** or **Download**. | Stream the file with the stored PDF type. |
| 4 | Choose **Report**, explain the problem (3–1,000 characters) and submit. | Save an open report for the administrator (UC-11). |
| 5 | The uploader removes their own resource. | Mark it removed and delete the stored file. |

![UC-07 step 1: the upload form.](../analysis-and-design/screenshots/pa4/uc-07-main-upload-form.png)

*Figure UC-07-1. Mentor upload form with course, title, topic, week and file.*

![UC-07 step 2: the resource library seen by a learner.](../analysis-and-design/screenshots/pa4/uc-07-2-learner-library.png)

*Figure UC-07-2. A learner browses resources by course.*

![UC-07 step 4: reporting a file.](../analysis-and-design/screenshots/pa4/uc-07-4-report-form.png)

*Figure UC-07-3. The report form asks why the file is a problem.*

**Alternative and exception flows**

- **1a. A learner tries to upload.** The form is not offered; the API answers HTTP 403 "Only mentors can manage course resources."
- **1b. The mentor's profile is not published.** HTTP 409 `profile_required`: "Publish your mentor profile before uploading."
- **1c. The file is not a PDF, is empty or is over 50 MB.** HTTP 422 `invalid_resource` with "Only PDF files are accepted.", "The file is not a PDF.", "The file is empty." or "The file exceeds 50 MB."
- **1d. The course is not in the catalogue.** HTTP 422 "Select a course from the catalogue."
- **2a. No resource matches the course.** The list shows an empty state.
- **3a. The resource was hidden or removed.** HTTP 404 "Resource not found."
- **4a. The user already reported this resource.** HTTP 409 "You have already reported this resource."

![UC-07 alternative 4a: a second report of the same file.](../analysis-and-design/screenshots/pa4/uc-07-4a-already-reported.png)

*Figure UC-07-4. Alternative 4a: duplicate report refused.*

- **5a. Someone other than the uploader tries to remove it.** HTTP 404 "Resource not found."

![UC-07 step 5: the mentor's own uploads with Remove.](../analysis-and-design/screenshots/pa4/uc-07-5-mentor-own-resources.png)

*Figure UC-07-5. A mentor's own resources after one was hidden by moderation.*

**Future scope:** formats other than PDF, virus scanning, ratings of resources (§3.3).

---

### UC-08: Rate and review the mentor

| Field | Specification |
| :--- | :--- |
| **Use-case ID** | UC-08 |
| **Use-case name** | Rate and review the mentor |
| **Actor(s)** | Student (AC-1) |
| **Supporting actors** | None |
| **Description** | After a completed session, the learner rates clarity, patience and punctuality from 1 to 5 and may add a comment. The averages appear on the mentor's profile and progress page. |
| **Preconditions** | The learner owns a completed, not cancelled booking without a review. |
| **Trigger** | The learner chooses **Rate this session** on the wrap-up or opens **Reviews**. |
| **Related use cases** | Extends UC-05. Its averages are shown in UC-02 and UC-09. |
| **Postconditions — success** | One review per booking is saved; the mentor's averages include it. |
| **Postconditions — failure** | No review is saved; the ratings stay in the form. |

**Basic flow / main success scenario**

| Step | Actor action | System response |
| :---: | :--- | :--- |
| 1 | Open **Reviews**. | List the learner's completed sessions that wait for a review. |
| 2 | Choose 1–5 for clarity, patience and punctuality and optionally write a comment (up to 2,000 characters). | Keep the draft. |
| 3 | Submit. | Save the review and show "Review saved for *topic*". |

![UC-08 step 2: the review form.](../analysis-and-design/screenshots/pa4/uc-08-main-review-form.png)

*Figure UC-08-1. Three ratings and an optional comment.*

![UC-08 step 3: the review is saved.](../analysis-and-design/screenshots/pa4/uc-08-3-review-saved.png)

*Figure UC-08-2. Confirmation after saving.*

**Alternative and exception flows**

- **1a. Nothing is waiting for a review.** "Nothing waiting for a review. When you end a session in the study room, it appears here so you can rate it."

![UC-08 alternative 1a: no session to review.](../analysis-and-design/screenshots/pa4/uc-08-1a-nothing-to-review.png)

*Figure UC-08-3. Alternative 1a: empty list.*

- **1b. The session already has a review.** HTTP 409 `review_exists`: "This session already has a review." The page says "This session can't be reviewed right now."

![UC-08 alternative 1b: the session was already reviewed.](../analysis-and-design/screenshots/pa4/uc-08-1b-already-reviewed.png)

*Figure UC-08-4. Alternative 1b: a second review of the same session.*

- **1c. A mentor opens Reviews.** HTTP 403 "Only learners can review a session." The page explains that learners write reviews and links to the mentor's averages.

![UC-08 alternative 1c: mentors do not write reviews.](../analysis-and-design/screenshots/pa4/uc-08-1c-mentor-cannot-review.png)

*Figure UC-08-5. Alternative 1c: the mentor's view.*

- **1d. The session was cancelled or not ended.** HTTP 409 "A cancelled session cannot be reviewed." or "Complete the study session before leaving a review."
- **1e. Another learner's booking ID is used.** HTTP 404 "Booking not found."
- **2a. A rating outside 1–5 or a comment over 2,000 characters.** HTTP 422.

**Future scope:** editing or deleting a review, reporting an abusive review, moderation of review text and mentor rewards (§3.3).

---

### UC-09: Track study progress

| Field | Specification |
| :--- | :--- |
| **Use-case ID** | UC-09 |
| **Use-case name** | Track study progress |
| **Actor(s)** | Student (AC-1), Mentor (AC-2) |
| **Supporting actors** | None |
| **Description** | Show the signed-in user's own completed sessions, study hours, topics covered and revision sets; mentors also see their review averages. |
| **Preconditions** | The user is signed in. |
| **Trigger** | The user opens **Progress**. |
| **Related use cases** | Reads the results of UC-05, UC-08 and UC-14. |
| **Postconditions — success** | Totals computed from the user's own records are shown. |
| **Postconditions — failure** | Nothing from other users is shown. |

**Basic flow / main success scenario**

| Step | Actor action | System response |
| :---: | :--- | :--- |
| 1 | Open **Progress**. | `GET /api/progress` counts completed sessions, study hours, distinct topics and revision sets for this user only. |
| 2 | Read the page. | Show the totals, the completed sessions with links to their notes and revision, the topics, and for mentors the review averages. The page states "It shows effort, not how much you have mastered." |

![UC-09 main flow (learner).](../analysis-and-design/screenshots/pa4/uc-09-main-learner-progress.png)

*Figure UC-09-1. A learner's progress after one completed session.*

![UC-09 main flow (mentor).](../analysis-and-design/screenshots/pa4/uc-09-main-mentor-progress.png)

*Figure UC-09-2. A mentor's progress with review averages.*

**Alternative and exception flows**

- **1a. No completed session yet.** "Nothing completed yet" with a link to find a mentor.

![UC-09 alternative 1a: no history.](../analysis-and-design/screenshots/pa4/uc-09-1a-no-history.png)

*Figure UC-09-3. Alternative 1a: empty progress.*

- **1b. The progress request fails.** An error message with **Try again**; no figures are guessed.
- **1c. Signed out.** HTTP 401; sign-in as in UC-01 alternative 4b.

**Future scope:** filtering by period or course, mastery estimates and export (§3.3).

---

### UC-10: Verify mentor credentials

| Field | Specification |
| :--- | :--- |
| **Use-case ID** | UC-10 |
| **Use-case name** | Verify mentor credentials |
| **Actor(s)** | Administrator (AC-3) |
| **Supporting actors** | None |
| **Description** | The administrator reads each pending credential claim and approves or rejects it with a written reason. Approval is what turns a mentor's card into "Grades checked". |
| **Preconditions** | The user has the administrator role. |
| **Trigger** | The administrator opens **Admin**. |
| **Related use cases** | Decides a claim from UC-06. Its result is shown in UC-02. |
| **Postconditions — success** | The claim is approved or rejected once; the decision, the reason, the administrator and the time are stored as an audit record. |
| **Postconditions — failure** | The claim stays pending; decisions are never overwritten. |

**Basic flow / main success scenario**

| Step | Actor action | System response |
| :---: | :--- | :--- |
| 1 | Open the credential queue. | List pending claims with mentor, kind, evidence and submission time. |
| 2 | Write a reason (3–1,000 characters) and choose **Approve** or **Reject**. | Lock the claim, save the decision and an audit record in one transaction. |
| 3 | The mentor opens **Credentials**. | Show the decision and the reason; on approval, discovery shows "Grades checked". |

![UC-10 step 1: the credential queue.](../analysis-and-design/screenshots/pa4/uc-10-main-credential-queue.png)

*Figure UC-10-1. Pending claims with their evidence.*

![UC-10 step 2: a decision with its reason.](../analysis-and-design/screenshots/pa4/uc-10-2-decision-with-reason.png)

*Figure UC-10-2. The reason is required before approving or rejecting.*

![UC-10 step 3: the mentor sees the decision.](../analysis-and-design/screenshots/pa4/uc-10-3-mentor-sees-approval.png)

*Figure UC-10-3. The mentor's claim list after approval.*

**Alternative and exception flows**

- **1a. No pending claims.** The queue shows "No claims with this status."

![UC-10 alternative 1a: an empty queue.](../analysis-and-design/screenshots/pa4/uc-10-1a-queue-empty.png)

*Figure UC-10-4. Alternative 1a: nothing waiting for a decision.*
- **1b. A non-administrator opens the page.** HTTP 403 "Only administrators can review credentials." The page explains that the area is for administrators.

![UC-10 alternative 1b: a learner opens the admin page.](../analysis-and-design/screenshots/pa4/uc-10-1b-non-admin-denied.png)

*Figure UC-10-5. Alternative 1b: access refused.*

- **2a. The reason is missing or shorter than 3 characters.** The row shows "Write a reason of at least 3 characters."; the API answers HTTP 422.
- **2b. Another administrator decided first.** HTTP 409 `already_decided`: "This credential was already reviewed; decisions are not overwritten."
- **2c. The claim does not exist.** HTTP 404 "Credential not found."

**Future scope:** uploading evidence files and revoking an approval (§3.3).

---

### UC-11: Moderate resources and manage the course catalogue

| Field | Specification |
| :--- | :--- |
| **Use-case ID** | UC-11 |
| **Use-case name** | Moderate resources and manage the course catalogue |
| **Actor(s)** | Administrator (AC-3) |
| **Supporting actors** | Supabase Storage (file removal) |
| **Description** | The administrator acts on reported resources (dismiss the report, hide, restore or remove the file), each with a written reason, and adds or renames catalogue courses. |
| **Preconditions** | The user has the administrator role. |
| **Trigger** | The administrator opens **Admin → Resources**. |
| **Related use cases** | Decides a report from UC-07. |
| **Postconditions — success** | The report is resolved and the resource state changes as chosen; catalogue changes appear in upload and search forms. |
| **Postconditions — failure** | Nothing changes; the reason stays in the form. |

**Basic flow / main success scenario**

| Step | Actor action | System response |
| :---: | :--- | :--- |
| 1 | Open the **Reports** tab. | List open reports with the resource, the reporter's reason and the time. |
| 2 | Write a reason (3–1,000 characters) and choose **Dismiss report**, **Hide resource**, **Restore** or **Remove**. | Save the action, the reason and the administrator; resolve the report. |
| 3 | Learners open **Resources**. | Hidden and removed resources are no longer listed or downloadable. |
| 4 | Open the **Catalogue** tab and add a course (code, name, level) or rename one. | Save the course; the code is fixed once created. |

![UC-11 step 1–2: the report queue with a reason entered.](../analysis-and-design/screenshots/pa4/uc-11-main-report-queue.png)

*Figure UC-11-1. An open report and the moderation actions.*

![UC-11 step 3: the hidden resource is no longer listed for learners.](../analysis-and-design/screenshots/pa4/uc-11-3-hidden-from-learners.png)

*Figure UC-11-2. The learner's library no longer lists the hidden file.*

![UC-11 step 4: a new course in the catalogue.](../analysis-and-design/screenshots/pa4/uc-11-4-course-added.png)

*Figure UC-11-3. The catalogue after adding PHY101.*

**Alternative and exception flows**

- **1a. A non-administrator opens the page.** HTTP 403 "Only administrators can manage resources."
- **2a. The report was already resolved.** HTTP 409 "This report is no longer open."
- **2b. Restoring or hiding a removed resource.** HTTP 409 "Removed resources cannot be hidden or restored."
- **2c. Dismissing without a report.** HTTP 422 "Dismissal requires a report."
- **4a. The course code or name already exists.** HTTP 409 "That course code or name already exists."

![UC-11 alternative 4a: a duplicate course code.](../analysis-and-design/screenshots/pa4/uc-11-4a-duplicate-course.png)

*Figure UC-11-4. Alternative 4a: CS162 already exists.*

- **4b. Changing the code of an existing course.** HTTP 422 "Course code cannot be changed."

**Future scope:** moderation of reviews, and bulk actions (§3.3).

---

### UC-12: Request and answer a mentor connection

| Field | Specification |
| :--- | :--- |
| **Use-case ID** | UC-12 |
| **Use-case name** | Request and answer a mentor connection |
| **Actor(s)** | Student (AC-1) asks; Mentor (AC-2) answers |
| **Supporting actors** | None |
| **Description** | A learner asks a mentor to connect, with an optional message and course. The mentor accepts or declines. Only an accepted connection unlocks the mentor's open times (UC-03). Either side can end the connection. |
| **Preconditions** | The learner is signed in; the mentor's profile is published. |
| **Trigger** | The learner chooses **Ask to connect** on a mentor card or profile, or on the connect gate of `/booking`. |
| **Related use cases** | Included by UC-03. Extends UC-02. |
| **Postconditions — success** | One live connection exists for the pair with status *pending* or *accepted*; an accepted connection lets the learner book. |
| **Postconditions — failure** | No duplicate request is created and no open times are revealed. |

**Basic flow / main success scenario**

| Step | Actor action | System response |
| :---: | :--- | :--- |
| 1 | Learner opens the mentor's booking page while not connected. | Show the connect gate instead of the calendar. |
| 2 | Learner writes an optional message (up to 500 characters) and course (up to 100) and chooses **Ask to connect**. | Save a *pending* request; the learner's **Network** page lists it. |
| 3 | Mentor opens **Network** and chooses **Accept** or **Decline**. | Save the answer. On acceptance, the learner's booking page shows the open times. |

![UC-12 step 1: the connect gate on the booking page.](../analysis-and-design/screenshots/pa4/uc-12-1-not-connected-gate.png)

*Figure UC-12-1. Open times stay hidden until the mentor accepts.*

![UC-12 step 2: the pending request.](../analysis-and-design/screenshots/pa4/uc-12-2-request-pending.png)

*Figure UC-12-2. The request is waiting for the mentor.*

![UC-12 step 2: the learner's network page.](../analysis-and-design/screenshots/pa4/uc-12-2-learner-network.png)

*Figure UC-12-3. The learner sees pending and accepted mentors.*

![UC-12 step 3: the mentor's incoming requests.](../analysis-and-design/screenshots/pa4/uc-12-3-mentor-inbox.png)

*Figure UC-12-4. The mentor's inbox with Accept and Decline.*

![UC-12 step 3: an accepted learner.](../analysis-and-design/screenshots/pa4/uc-12-3-accepted-mentor.png)

*Figure UC-12-5. The mentor's network after accepting.*

**Alternative and exception flows**

- **1a. A live request or connection already exists.** The existing one is returned; no duplicate is created.
- **1b. A mentor or administrator asks to connect.** HTTP 403 "Only learners can ask mentors to connect."
- **1c. The mentor is unpublished, does not exist or is the learner.** HTTP 404 "Mentor not found."
- **3a. The mentor declines.** The learner sees the request as declined and may ask again later; the old declined request is replaced by a new one.

![UC-12 alternative 3a: a declined request.](../analysis-and-design/screenshots/pa4/uc-12-3a-declined.png)

*Figure UC-12-6. Alternative 3a: the learner's view after the mentor declined.*

- **3b. The request was already answered** (for example in another tab). HTTP 409 `not_pending`: "This connection request has already been answered."
- **4a. The learner withdraws a pending or accepted connection, or the mentor removes an accepted one.** The connection is deleted; new holds with that mentor are refused, but confirmed bookings stay (UC-03 alternative 5e).
- **4b. Someone outside the pair answers or deletes it.** HTTP 404 "Connection not found."

**Future scope:** blocking a user and notifications about new requests (§3.3).

---

### UC-13: Write a pre-session brief

| Field | Specification |
| :--- | :--- |
| **Use-case ID** | UC-13 |
| **Use-case name** | Write a pre-session brief |
| **Actor(s)** | Student (AC-1) writes; Mentor (AC-2) reads |
| **Supporting actors** | None. Saving a brief never calls an AI service. |
| **Description** | Before the session, the learner tells the mentor the goal, what they already know and where they get stuck, so the mentor can prepare. The brief is the first part of the Meowtor lifecycle (FG5). |
| **Preconditions** | A confirmed booking that is not completed. |
| **Trigger** | The learner opens the study room and fills in **Pre-session brief**. |
| **Related use cases** | Extends UC-03: optional, after booking. |
| **Postconditions — success** | The brief is saved for the booking; the mentor sees it read-only. |
| **Postconditions — failure** | The draft stays in the form. |

**Basic flow / main success scenario**

| Step | Actor action | System response |
| :---: | :--- | :--- |
| 1 | Open **Pre-session brief** in the study room. | Show the panel with the note "Your mentor sees this before the session. Saving never calls AI." |
| 2 | Enter the goal (1–500 characters), what you already know (up to 1,000) and where you are stuck (up to 1,000), then save. | Save the brief and show "Pre-session brief saved." |
| 3 | The mentor opens the same room. | Show the brief read-only, labelled with the learner's goal, "Already knows" and the stuck points. |

![UC-13 step 2: the learner writes the brief.](../analysis-and-design/screenshots/pa4/uc-13-main-learner-brief.png)

*Figure UC-13-1. The learner's brief panel.*

![UC-13 step 3: the mentor reads the brief.](../analysis-and-design/screenshots/pa4/uc-13-3-mentor-reads-brief.png)

*Figure UC-13-2. The mentor's read-only view.*

**Alternative and exception flows**

- **1a. The learner has not written a brief.** The mentor sees "The learner has not written a brief for this session."; the API returns HTTP 404 "No pre-session brief yet."
- **2a. The goal is empty or a field is too long.** HTTP 422; nothing is saved.
- **2b. The mentor tries to edit.** HTTP 403 "Only the learner can edit the brief."
- **2c. The booking was cancelled or the session completed.** HTTP 409 `booking_cancelled` or `workspace_completed`; the panel becomes read-only.
- **2d. An outsider requests the brief.** HTTP 404, as in UC-04 alternative 1a.

**Future scope:** an AI-drafted brief or AI-suggested questions for the mentor (§3.3).

---

### UC-14: Generate and use AI revision

| Field | Specification |
| :--- | :--- |
| **Use-case ID** | UC-14 |
| **Use-case name** | Generate and use AI revision |
| **Actor(s)** | Student (AC-1), Mentor (AC-2) |
| **Supporting actors** | Google Gemini API (called only by the server) |
| **Description** | After the session ends and both participants agree, Meowtor turns the saved notes into a short summary, a three-day plan, a quiz and flashcards. The output is labelled as suggestions to review with the mentor. |
| **Preconditions** | The session is completed (UC-05) with saved notes. |
| **Trigger** | A participant opens the wrap-up page. |
| **Related use cases** | Extends UC-05: optional, needs the consent of both people. |
| **Postconditions — success** | A revision set is stored for the workspace, linked to the note version it came from. Earlier sets stay available. |
| **Postconditions — failure** | Notes and completion are unchanged; the failed attempt is recorded; the saved notes remain available without AI. |

**Basic flow / main success scenario**

| Step | Actor action | System response |
| :---: | :--- | :--- |
| 1 | Each participant ticks **I agree to send the saved notes to Meowtor**. | Record each consent; the page shows who has agreed. |
| 2 | Choose **Generate revision**. | Check completion, both consents and the current note version; check the notes for unsafe requests; send only the saved notes to Gemini from the server with a 20-second timeout and at most 4,096 output tokens. |
| 3 | Read the result. | Validate the output (1–8 summary points, days 1–3, 3–5 quiz questions with 4 choices, 3–10 flashcards) and store it. Show it under "Revision suggestions — Suggestions to review with your mentor, not a measure of what you have mastered." |
| 4 | Answer the quiz and flip the flashcards. | Show whether each answer is right with the explanation; flip cards. |

![UC-14 step 1: both participants agreed.](../analysis-and-design/screenshots/pa4/uc-14-1-both-agreed.png)

*Figure UC-14-1. Consent panel after both participants agreed; only saved notes version 3 is sent.*

![UC-14 step 3: the generated revision.](../analysis-and-design/screenshots/pa4/uc-14-main-revision.png)

*Figure UC-14-2. Summary, three-day plan and the disclaimer. Generated by the test provider.*

![UC-14 step 4: quiz feedback.](../analysis-and-design/screenshots/pa4/uc-14-4-quiz-feedback.png)

*Figure UC-14-3. A quiz answer with its explanation.*

![UC-14 step 4: a flashcard.](../analysis-and-design/screenshots/pa4/uc-14-4-flashcard.png)

*Figure UC-14-4. A flashcard turned over.*

**Alternative and exception flows**

- **1a. Only one participant has agreed.** **Generate revision** stays disabled with "Waiting for *name*'s agreement." The API answers HTTP 403 `consent_required`: "Both participants must consent before notes are sent to AI."
- **1b. The session is not completed.** HTTP 409 `complete_first`: "Complete the session before generating revision assets." The page shows "End the session in the study room first."
- **2a. The provider fails** (timeout, outage, missing key: HTTP 503 `provider_unavailable`; refusal: HTTP 422 `provider_refused`; output that fails validation: HTTP 502 `invalid_provider_output`). The page shows "Meowtor could not finish this revision" with **Try again**, and "Study without AI: your saved notes — This is your own text, not AI output."

![UC-14 alternative 2a: the provider failed and the notes are shown without AI.](../analysis-and-design/screenshots/pa4/uc-14-2a-provider-failed.png)

*Figure UC-14-5. Alternative 2a: a simulated provider outage and the no-AI fallback.*

- **2b. The notes are empty or ask for homework or exam answers, or try to override the instructions.** HTTP 422 `empty_notes` or `unsafe_source`: "Revision is unavailable. Saved notes and completion are unchanged." Nothing is sent to Gemini.
- **2c. A generation is already running for this room.** HTTP 409 "Revision generation is already running for this workspace."
- **2d. More than 3 attempts in 60 seconds.** HTTP 429 `revision_rate_limit`: "Wait a minute before requesting more revision attempts."
- **2e. A newer note version exists.** HTTP 409 `stale_source`: "Select the current saved note version."
- **2f. A consent is withdrawn or the notes change during the call.** The output is discarded: HTTP 409 "Source or consent changed during generation. Output was discarded."
- **2g. The same request is sent twice.** The stored result is returned; a reused request ID with different input gets HTTP 409 `request_key_conflict`.
- **3a. The suggestion is wrong.** The disclaimer tells the learner to check it with the mentor, the source notes stay available, and the learner can book the same mentor again through UC-03.
- **3b. Generate again.** A new set is stored; earlier sets stay under "Earlier suggestions".

**Special requirements**

- The Gemini key lives only on the server. The browser never calls Gemini.
- Cost control: one request in flight per room, at most 3 attempts per minute, a 20-second timeout (configurable 1–45 s) and 4,096 output tokens. AI is off unless `MENTORA_AI_PROVIDER=gemini` is set.
- Only the saved notes are sent; names, emails and the brief are not.

**Future scope:** a direct "ask your mentor" button on each suggestion, rating suggestions, a chat history with Meowtor and a daily quota per user (§3.3).

---

### UC-15: Take part in the study feed

| Field | Specification |
| :--- | :--- |
| **Use-case ID** | UC-15 |
| **Use-case name** | Take part in the study feed |
| **Actor(s)** | Student (AC-1), Mentor (AC-2) |
| **Supporting actors** | None |
| **Description** | Signed-in people ask questions, share study tips, reply and mark posts as helpful. A mentor can also announce open times. |
| **Preconditions** | The user is signed in and onboarded. |
| **Trigger** | The user opens **Feed**. |
| **Related use cases** | Mentors in the feed open UC-02. UC-16 hides the posts of a suspended person. |
| **Postconditions — success** | The post, reply or Helpful mark is stored and visible to every signed-in user. |
| **Postconditions — failure** | Nothing is stored; the text stays in the form. |

**Basic flow / main success scenario**

| Step | Actor action | System response |
| :---: | :--- | :--- |
| 1 | Open the feed. | Show the newest 20 posts with author, role, kind, tags, Helpful count and reply count. A mentor's open-times post shows the next free time, read at that moment. |
| 2 | Write a post of 1–2,000 characters with up to 5 tags and choose **Post**. | Store it and show it first. Learners post questions; mentors post questions, open times and study tips. |
| 3 | Mark a post **Helpful** or write a reply of 1–1,000 characters. | Count one mark per person; show replies from oldest to newest. |
| 4 | Choose **Show older posts**. | Add the next 20 posts below. |

![UC-15 step 2: a new question at the top of the feed.](../test/evidence/PA5/TC-15-01-feed-post.png)

*Figure UC-15-1. The feed after a learner posted a question.*

**Alternative and exception flows**

- **1a. The feed cannot be read.** The page says that the feed is not available and offers **Try again**. No sample posts are shown.
- **1b. There are no posts.** "No posts yet" invites the user to write the first one.
- **2a. The text is empty, too long, or has more than 5 tags.** The form explains the limit; the API answers HTTP 422.
- **2b. A learner sends an open-times or tip post.** HTTP 403 `kind_not_allowed`: "Learners post questions; mentors can also post offers and tips."
- **2c. The text contains HTML.** It is shown as text and never runs.
- **3a. The post was deleted meanwhile.** HTTP 404 "Post not found."
- **3b. Someone else tries to delete a post or reply.** HTTP 404; only the author can delete.

**Special requirements:** the composer warns that everyone on Mentora can read the post. Nobody can see who marked a post as helpful, only the total.

**Future scope:** reporting a post and removal of single posts by an administrator (§3.3).

---

### UC-16: Suspend and restore an account

| Field | Specification |
| :--- | :--- |
| **Use-case ID** | UC-16 |
| **Use-case name** | Suspend and restore an account |
| **Actor(s)** | Administrator (AC-3) |
| **Supporting actors** | None |
| **Description** | The administrator stops a learner or mentor from using Mentora, with a written reason, and can restore the account later. |
| **Preconditions** | The user has the administrator role. |
| **Trigger** | The administrator opens **Admin → Accounts**. |
| **Related use cases** | Ends the access given in UC-01 and hides the person in UC-02, UC-03, UC-12 and UC-15. |
| **Postconditions — success** | The account state changed, and the action, the reason, the administrator and the time are stored as an audit record. |
| **Postconditions — failure** | Nothing changes. |

**Basic flow / main success scenario**

| Step | Actor action | System response |
| :---: | :--- | :--- |
| 1 | Find the account by name or email, or filter by status. | List up to 100 accounts with role, email, status and the last decision. |
| 2 | Choose **Suspend**. | Explain the consequences and ask for a reason. |
| 3 | Write a reason (3–1,000 characters) and choose **Suspend account**. | In one transaction: mark the account, release its holds, cancel its future sessions that are not completed, and store the audit record. Show how many sessions were cancelled. |
| 4 | The suspended person uses Mentora again. | The next request answers HTTP 403 `suspended`, and the browser goes to the sign-in page with an explanation. |
| 5 | Later, choose **Restore**, write a reason and confirm. | The person can sign in again. Cancelled sessions stay cancelled. |

![UC-16 step 2: the consequences and the reason.](../test/evidence/PA5/TC-16-01-suspend-form.png)

*Figure UC-16-1. The administrator sees what a suspension does before confirming.*

![UC-16 step 4: the suspended person at the sign-in page.](../test/evidence/PA5/TC-16-01-suspended-login.png)

*Figure UC-16-2. The suspended person is told why they cannot continue.*

While a mentor is suspended, their profile, open times and posts are hidden, and nobody can ask to connect, hold or confirm a time with them. Completed sessions, notes and reviews stay available to the other participant.

**Alternative and exception flows**

- **1a. No account matches.** The list says "No account matches."
- **1b. A non-administrator opens the page or calls the API.** The page sends them to their home; the API answers HTTP 403 "Only administrators can manage accounts."
- **3a. The reason is shorter than 3 characters.** The form asks for a longer reason; the API answers HTTP 422.
- **3b. The account belongs to an administrator.** The row has no action; the API answers HTTP 403 `admin_protected`.
- **3c. Another administrator changed the account first.** HTTP 409 "This account is already suspended." (or "active").
- **3d. A learner confirms a booking at the same moment.** Either the booking is made first and is then cancelled by the suspension, or the confirmation is refused. No confirmed session with a suspended person remains.

**Special requirements:** the database accepts an audit record only from an administrator, and only administrators can read it.

**Future scope:** role changes, time-limited suspensions, and a message to the other participant (§3.3).

---

## 5. Traceability and completeness check
Performed: Nguyen Minh Duc | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

Every vision functional group maps to at least one use case, a Spec Kit folder and merged tests. Every alternative flow above names the status and message implemented in the code on `main`.

| Vision functional group | Use cases | Spec Kit folder | Backend and tests | Screens |
| :--- | :--- | :--- | :--- | :--- |
| FG1 Authentication and role access | UC-01, UC-10, UC-16 | `specs/003-auth-identity/`, `specs/005-credential-review/`, `specs/009-connected-discovery-auth-ui/`, `specs/015-account-suspension/` | `features/auth/*`, `features/admin/*`, `core/security.py`; `test_auth.py`, `test_supabase_auth.py`, `test_admin.py`, `test_accounts.py` | `/login`, `/onboarding`, `/admin`, `/admin/accounts` |
| FG2 Mentor discovery and matching | UC-02, UC-06, UC-12, UC-15 | `specs/004-mentor-profile/`, `specs/008-mentor-connections/`, `specs/009-connected-discovery-auth-ui/`, `specs/011-social-feed/` | `learning/matching.py`, `features/connections/*`, `features/feed/*`; `test_learning.py`, `test_profiles.py`, `test_connections.py`, `test_feed.py` | `/discover`, `/mentors/{id}`, `/profile`, `/connections`, `/feed` |
| FG3 Booking and calendar | UC-03, UC-12 (gate), UC-06 (open times) | `specs/001-session-booking/` | `features/booking/*`; `test_booking.py` | `/booking` |
| FG4 Shared notes and whiteboard | UC-04, UC-05 | `specs/002-learning-core/`, `specs/006-workspace-sync/` | `test_learning.py`, `test_whiteboard.py`, `test_workspace_sync.py` | `/study-room` |
| FG5 Meowtor lifecycle assistance | UC-13, UC-14 | `specs/002-learning-core/` | `test_brief.py`, `test_learning.py` | `/study-room` brief, `/post-session` |
| FG6 Summary, plan, quiz and flashcards | UC-14 | `specs/002-learning-core/` | `ai/adapter.py`; `test_learning.py` (fake provider) | `/post-session` |
| FG7 Review, rating and reputation | UC-08 | `specs/013-reviews-reputation/` | `features/reviews/*`; `test_reviews_progress.py` | `/reviews` |
| FG8 Progress analytics | UC-09 | `specs/014-progress-analytics/` | `features/progress/*`; `test_reviews_progress.py` | `/progress` |
| FG9 Resource repository | UC-07, UC-11 | `specs/007-course-resources/` | `features/resources/*`; `test_resources.py` | `/resources`, `/admin/resources` |

Browser journeys for UC-01 to UC-14 run in `backend/tests/e2e/`. The PA5 system tests in `docs/test/test_cases.md` cover all 16 use cases.
