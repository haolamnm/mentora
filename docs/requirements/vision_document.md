# Vision Document
Performed: Le Nguyen Anh Tri, Lam Chi Hao | Reviewed: Nguyen Minh Duc | Edited: Lam Chi Hao (AI-assisted)

## Mentora — Peer Tutoring and Collaborative Study Platform
Performed: Le Nguyen Anh Tri, Lam Chi Hao | Reviewed: Nguyen Minh Duc | Edited: Lam Chi Hao (AI-assisted)

**Course:** CSC13002, class 24C04 · **Group:** 09
**Version:** 5.0 (PA5) · **Date:** 2026-12-24
**Scope:** the product vision, with each functional group mapped to the use cases in `docs/requirements/use_cases.md` and to the merged code. Capabilities that are not built are named as future scope with a reason.

## 1. Introduction
Performed: Le Nguyen Anh Tri, Lam Chi Hao | Reviewed: Nguyen Minh Duc | Edited: Lam Chi Hao (AI-assisted)

### 1.1 Purpose and product boundary

Mentora helps learners find a peer mentor, agree on a study goal, book a session, study together and keep what they learned. The human mentor teaches, reviews work and manages their own availability. The product adds a private study room with shared notes and a whiteboard, AI revision suggestions built only from saved notes, reviews, progress and course resources.

The vision defines nine functional groups (FG1–FG9, §5). All nine have merged backend and frontend paths on `main` and are described by sixteen use cases (UC-01 to UC-16). The project runs in five Scrum sprints aligned with the course assignments.

### 1.2 Audience and account policy

Learners are high-school students (grades 10–12), university students and independent learners who want help with a course or an exam. Mentors are peers whose teaching scope and credential status are visible. Administrators review credentials, moderate resources and maintain the course catalogue.

**Accounts.** Sign-in is Google only, through Supabase Auth. Personal and school Google accounts are both accepted, with no university-domain gate, so the same service works for school and university learners. Mentora stores no passwords and therefore has no password-reset flow. On first sign-in the person chooses learner or mentor; the administrator role is never self-selected and is granted by the team. A Google account is not proof of mentor qualifications; those are checked separately (UC-10).

**Minors.** Some learners are under 18. Before a public pilot with real minors, the team must agree a policy for parental consent, safeguarding, data retention and permitted contact. All rehearsal and demonstration data is synthetic.

### 1.3 Human mentor and AI responsibilities

| Responsibility | Human mentor | Meowtor (AI) |
| --- | --- | --- |
| Teaching | Explains, guides problem solving and judges understanding | Never teaches live and never solves homework or exam questions |
| Preparation | Reads the learner's pre-session brief | None: saving a brief never calls AI (UC-13) |
| Scheduling | Publishes open times and accepts learners | None: booking is decided by database locks and constraints |
| Revision | Checks the suggestions with the learner | After the session and with both participants' consent, suggests a summary, a three-day plan, a quiz and flashcards from the saved notes (UC-14) |
| Correcting mistakes | Final authority; the learner can book the same mentor again | Output is labelled "Suggestions to review with your mentor, not a measure of what you have mastered." |

Mentor ranking in discovery is a deterministic score, not AI (UC-02).

## 2. Positioning and problem statement
Performed: Le Nguyen Anh Tri, Lam Chi Hao | Reviewed: Nguyen Minh Duc | Edited: Lam Chi Hao (AI-assisted)

### 2.1 Problem and opportunity

Students rely on group chats, informal back-and-forth about times and recommendations they cannot check. They need a clear mentor scope, a dependable booking, a focused place to study and material they can revisit. Mentors need manageable availability, context about the learner's question and fair feedback.

| For | Who need | Mentora offers | Benefit |
| --- | --- | --- | --- |
| Learners | Affordable help grounded in their own course | Ranked discovery, visible scope, booking and revision aids | Less scheduling friction and clearer study goals |
| Peer mentors | A credible way to offer help | Profile, checked credentials, open times, learner briefs | Predictable sessions and a verifiable record |
| Administrators | Accountability and catalogue quality | Role-restricted credential review and moderation | Reasoned, audited decisions |

### 2.2 Problem statement and product position

| Problem-statement element | Description |
| --- | --- |
| The problem of | Finding suitable peer help and coordinating a dependable study session across scattered channels |
| Affects | School and university learners and peer mentors with limited time |
| The impact of which is | Repeated scheduling messages, mismatched expectations, uncertain mentor scope and lost study context |
| A successful solution would | Show mentor scope and open times, keep conflict-free bookings and support a private study and revision workflow |

| Position-statement element | Description |
| --- | --- |
| For | School, university and independent learners seeking peer academic help |
| Who | Need suitable support, clear expectations and simple scheduling |
| The product name | Mentora |
| That | Connects peer mentors and learners through discovery, booking, a private study room and revision |
| Unlike | Informal chats or separately arranged tutor contacts |
| Our product | Keeps mentor scope, booking, written work and revision in one place |

### 2.3 Alternatives and competitors

This comparison comes from the team's PA1 survey (`docs/management/existing_app_survey.md`) and its saved screenshots. Prices and features are not re-checked here.

| Alternative | Pattern to learn from | Mentora response |
| --- | --- | --- |
| Wyzant | Profiles, subject filters, visible reviews | Show scope and credential status before booking; three-part reviews (UC-08) |
| Preply | Clear scheduling and mobile booking | Week grid, 10-minute hold and calendar file (UC-03) |
| Superprof | Broad discovery and profile comparison | Compare grid and card deck with fit reasons (UC-02) |
| Gia sư Dân Trí | Vietnamese school subjects and tutor matching | School levels and a local course catalogue (UC-11) |
| VietTutor | Local subject discovery | Course and subject tags without a university-only gate |
| Informal chat groups | Familiar, but records are scattered | Booking, notes and resources in one workflow |

### 2.4 Business model and mentor incentives

The pilot is **free for learners and mentors**; Mentora takes no payment and holds no money, so there is no paid booking state that could disagree with reality. Hosting runs on the free tiers of Vercel and Supabase, and AI is off unless the operator sets a server key, so the pilot has no fixed cost per session.

Mentors are not paid during the pilot. Their incentives are:

- **A verifiable record.** Completed sessions, review averages and an administrator-checked "Grades checked" badge appear on the profile (UC-02, UC-08, UC-10). Mentors can cite this record in scholarship, graduate-school and job applications.
- **Control.** Mentors choose whom to accept (UC-12), publish only the times they want (UC-03) and state what they will not help with (UC-06).
- **Less preparation.** The learner's brief arrives before the session (UC-13), and the notes and revision are produced together.

After the pilot, the sustainable model is **institutional licensing**: a school, faculty or student union pays a per-term fee to run Mentora for its students, which covers hosting and AI costs and keeps sessions free for learners. Paid one-to-one sessions with a platform commission (the Preply and Wyzant model) are a later option; they would need payments, refunds and dispute handling, which are out of scope for this course (see the Future scope table in the use-case document).

### 2.5 Deliberate differences from tutoring marketplaces

| Common marketplace practice | Mentora choice | Reason |
| --- | --- | --- |
| Public tutor catalogue visible without an account | Discovery requires sign-in (UC-02) | Profiles describe students, some under 18. Restricting them to signed-in members prevents anonymous scraping and contact. A public landing page explains the service without exposing profiles. |
| Instant booking with any tutor | A mentor accepts the learner first (UC-12) | Peer mentors are volunteers and must be able to refuse a learner. It also prevents strangers from filling a mentor's calendar. |
| Paid sessions with cancellation fees | Free sessions; learner cancels any time before the start (UC-03) | Without payment there is nothing to refund, and a fee would discourage peer help. |
| Reschedule button | Cancel and book another open time | Same result, one fewer state to keep consistent. A single action is future scope. |
| Bookings far in advance | The mentor decides how far ahead to publish | The calendar shows week by week; the system does not add a separate advance limit. |
| Email and push reminders | Calendar file (`.ics`) after confirmation | The learner's own calendar sends the reminder; email reminders are future scope. |
| No-show penalties | Not tracked | Only completion is recorded (UC-05). Reviews include a punctuality rating, which makes repeated lateness visible. |
| Password accounts | Google sign-in only | No password storage, no reset flow and no weak-hash risk. |

## 3. Stakeholders, needs and user environments
Performed: Le Nguyen Anh Tri, Lam Chi Hao | Reviewed: Nguyen Minh Duc | Edited: Lam Chi Hao (AI-assisted)

### 3.1 Stakeholders and roles

| Stakeholder | Main need | Authority and boundary |
| --- | --- | --- |
| Learner | Find suitable help and manage bookings | Own bookings, briefs, notes and reviews |
| Peer mentor | Publish scope and open times, prepare for learners | Own profile, open times and resources; access to assigned sessions only |
| Administrator | Review credentials, reports and courses | Explicit role; cannot be self-selected |
| Project team | Deliver reviewed increments with evidence | Course brief, team contract and pull-request reviews |
| Course evaluator | Inspect source, specifications, documents and process | Course requirements decide acceptance |

### 3.2 Prioritized needs

| Need | Priority | Functional group | Use cases | Acceptance signal |
| --- | --- | --- | --- | --- |
| Accessible accounts across school levels | Must | FG1 | UC-01 | Personal and school Google accounts follow the same policy |
| Clear mentor scope and credentials | Must | FG1, FG2 | UC-06, UC-10 | "Grades checked" appears only after an administrator approves |
| Search by need, course and subject | Must | FG2 | UC-02 | Ranked results with reasons and a clear no-results state |
| Mentor consent before booking | Must | FG2, FG3 | UC-12 | Open times hidden until the mentor accepts |
| No double booking | Must | FG3 | UC-03 | Exactly one confirmed booking per time under contention |
| Prepared study goal | Should | FG5 | UC-13 | Brief saved and read-only for the mentor |
| Private collaboration | Must | FG4 | UC-04, UC-05 | Only the two participants read the room |
| No silent loss of work | Must | FG4, FG6 | UC-04, UC-14 | Conflicts keep both versions; AI failure keeps notes |
| Honest AI assistance | Must | FG5, FG6 | UC-14 | Consent, disclaimer, failure state and no-AI fallback |
| Revision material | Should | FG6 | UC-14 | Summary, plan, quiz and flashcards linked to a note version |
| Feedback and progress | Should | FG7, FG8 | UC-08, UC-09 | One review per completed session; totals from stored records |
| Reusable course resources | Should | FG9 | UC-07, UC-11 | PDF-only upload, report and moderation with reasons |

### 3.3 User environments

Mentora is a responsive web application for laptops, desktops and phones, including shared library computers and mobile networks. It is hosted on Vercel (web and API) with Supabase (PostgreSQL, Auth, Storage and Realtime presence); see `docs/deployment.md`. Developers run the same code locally with PostgreSQL 17 in Docker. The browser tests check Chromium on desktop and at 390 px width. Safari, Firefox, tablets, stylus input and offline use are not tested.

## 4. Product overview and dependencies
Performed: Le Nguyen Anh Tri, Lam Chi Hao | Reviewed: Nguyen Minh Duc | Edited: Lam Chi Hao (AI-assisted)

### 4.1 System perspective

```mermaid
flowchart LR
    Learner[Learner] --> Web[Next.js web app]
    Mentor[Peer mentor] --> Web
    Admin[Administrator] --> Web
    Web --> API[FastAPI server: identity, rules, transactions]
    API --> DB[(Supabase PostgreSQL with row-level security)]
    Web --> Auth[Supabase Auth: Google sign-in]
    API --> Auth
    API --> Storage[Supabase Storage: resource PDFs]
    API -.->|only with consent, only server-side| AI[Google Gemini API]
    Web --> RT[Supabase Realtime: study-room presence only]
```

The browser talks only to the Mentora API, except for the Google sign-in redirect and the study-room presence channel. The API owns identity checks, authorization, transactions and every call to Gemini.

### 4.2 Assumptions and validation

| Assumption | How it is validated | Fallback |
| --- | --- | --- |
| Users have a Google account | Supabase Google sign-in in the hosted app; demo accounts only on a local rehearsal server | The sign-in page explains a missing provider; no domain gate |
| The database can prevent double booking | Row locks and a unique constraint, tested with two competing learners (`test_booking.py`) | Stop releases if a duplicate winner ever appears |
| Two people can share notes without losing work | Version numbers and conflict tests (`test_workspace_sync.py`, browser journeys) | Conflict panel keeps both versions |
| The AI provider is affordable and reliable enough | Timeout, rate limits and failure tests with a fake provider (`test_ai_failure_paths.py`) | Notes are shown without AI; booking and completion never depend on AI |
| AI output is useful and safe | Output schema checks and an input filter; human review of sample outputs | The disclaimer and the mentor remain the authority |

### 4.3 Technology

| Layer | Implementation |
| --- | --- |
| Frontend | Next.js 16.4.6, React 19.3.0, TypeScript 5, Tailwind CSS 4; Bun |
| API | Python 3.14, FastAPI, Pydantic, psycopg; uv |
| Persistence | PostgreSQL 17 (local) and Supabase PostgreSQL (hosted), with row-level security and idempotent migrations |
| Identity | Supabase Auth with Google; server-side Google OAuth fallback; local demo sessions only when explicitly enabled |
| Files | Supabase Storage (hosted) or a local folder (development) |
| AI | Google Gemini through a server-side adapter; a deterministic fake provider in tests |

## 5. Functional groups
Performed: Le Nguyen Anh Tri, Lam Chi Hao | Reviewed: Nguyen Minh Duc | Edited: Lam Chi Hao (AI-assisted)

Each group lists its use cases. Detailed flows, limits, error messages and screenshots are in `docs/requirements/use_cases.md`.

| Group | Name | Use cases |
| --- | --- | --- |
| FG1 | Authentication and role-based access | UC-01, UC-10, UC-16 |
| FG2 | Mentor discovery and matching | UC-02, UC-06, UC-12, UC-15 |
| FG3 | Session booking and availability | UC-03, UC-12 (booking gate), UC-06 (open times) |
| FG4 | Private study room | UC-04, UC-05 |
| FG5 | Meowtor study assistant | UC-13, UC-14 |
| FG6 | Post-session summary, plan, quiz and flashcards | UC-14 |
| FG7 | Reviews, ratings and reputation | UC-08 |
| FG8 | Study progress | UC-09 |
| FG9 | Course resources and moderation | UC-07, UC-11 |

### 5.1 FG1 — Authentication and role-based access (UC-01, UC-10, UC-16)

Google sign-in through Supabase Auth, with no passwords. First-time users choose learner or mentor and set a display name. Administrators are created by the team. Sign-out ends both the Supabase session and the server cookie. Expired sessions return the user to sign-in with a message and keep the page they wanted. Administrators approve or reject mentor credentials with a written reason, and each decision is audited. They can also suspend and restore accounts; a suspension ends access at once and cancels future sessions.

### 5.2 FG2 — Mentor discovery and matching (UC-02, UC-06, UC-12, UC-15)

Learners describe the need in their own words, optionally with course, subject and level. Published mentors are ranked by a deterministic score: course match (60 points), words of the need in the profile (30) and having open times (10). Each card shows its reasons and the credential status. Learners compare mentors in a grid or a card deck, open profiles and ask to connect. Mentors maintain their profile, including what they do and do not help with, and accept or decline learners. In the study feed, people ask questions, share tips and announce open times.

### 5.3 FG3 — Session booking and availability (UC-03, UC-12, UC-06)

Mentors publish non-overlapping future times of 30, 60, 90 or 120 minutes. A connected learner holds a time for 10 minutes, adds a topic and confirms; the database guarantees one booking per time. Both participants see the booking, a study room is created, and a calendar file is offered. The learner can cancel before the start; the record is kept and the time is freed.

### 5.4 FG4 — Private study room (UC-04, UC-05)

Only the two participants can open the room. Notes (up to 12,000 characters) and a whiteboard (pen, highlighter, shapes, text, sticky notes) are saved as numbered versions. A save over an older version is refused with a conflict panel that keeps both texts. Presence and "follow" use Supabase Realtime. Either participant ends the session, after which the notes are read-only. No audio or video is recorded.

### 5.5 FG5 — Meowtor study assistant (UC-13, UC-14)

Meowtor supports the session lifecycle without replacing the mentor. Before the session the learner writes a structured brief (goal, what they know, where they are stuck) that the mentor reads; saving a brief never calls AI. After the session Meowtor produces revision suggestions (FG6).

### 5.6 FG6 — Summary, plan, quiz and flashcards (UC-14)

After completion and with both participants' consent, the server sends only the saved notes to Gemini. It accepts the result only if it matches the expected shape: 1–8 summary points, a plan for days 1–3, 3–5 multiple-choice questions and 3–10 flashcards. Earlier results stay available, and a failure keeps the notes available without AI.

**AI safety and cost.**

| Concern | Implemented control |
| --- | --- |
| Provider | Google Gemini, called only from the server; the key never reaches the browser. AI is off unless `MENTORA_AI_PROVIDER=gemini` is set. |
| Consent and data | Both participants must agree. Only the saved notes are sent; names, emails and the brief are not. If consent or notes change during the call, the result is discarded. |
| Misuse | An input check refuses empty notes, requests for homework or exam answers, and attempts to override instructions; the model is also instructed not to solve assessments. |
| Wrong answers | The output is labelled as suggestions to check with the mentor. The learner keeps the original notes and can book the mentor again. |
| Failure | 20-second timeout (configurable from 1 to 45 s); failures show a retry and the notes without AI; completion and notes are never lost. |
| Cost and quota | One generation at a time per study room, at most 3 attempts per minute, at most 4,096 output tokens, and repeated requests return the stored result. Spending is capped by the Gemini project quota set by the operator. |
| Future scope | A per-user daily quota, rating suggestions, a chat history and a direct "ask your mentor" link on each suggestion. |

A live Gemini check on 2026-11-15 reached the model but timed out at 20 and 45 seconds (`docs/pa4-implementation/live-gemini-check.json`). The failure path worked as designed: the notes and completion were kept and the failed attempt was recorded. Successful generation is proven with the fake provider in tests and the browser rehearsal. On 2026-12-24 the lighter model `gemini-3.5-flash-lite` answered, and both live test cases passed (`docs/test/test_reports.md`, run 8).

### 5.7 FG7 — Reviews, ratings and reputation (UC-08)

After a completed session the learner gives one review: clarity, patience and punctuality from 1 to 5 and an optional comment. Mentors see their averages on the progress page, and learners see them on the profile. Review editing, moderation and rewards are future scope.

### 5.8 FG8 — Study progress (UC-09)

Each user sees their own completed sessions, study hours, topics and revision sets, and mentors also see review averages. The page says it measures effort, not mastery. Filtering by period and export are future scope.

### 5.9 FG9 — Course resources and moderation (UC-07, UC-11)

Mentors with a published profile upload PDFs (up to 50 MB) tagged with a catalogue course, topic and week. Signed-in users browse, preview, download and report files. Administrators dismiss reports or hide, restore and remove files with a written reason, and maintain the course catalogue.

### 5.10 End-to-end workflow

```mermaid
flowchart LR
    A[Sign in, UC-01] --> B[Discover, UC-02]
    B --> C[Connect, UC-12]
    C --> D[Book, UC-03]
    D --> E[Brief, UC-13]
    E --> F[Study room, UC-04]
    F --> G[End session, UC-05]
    G --> H[AI revision, UC-14]
    G --> I[Review, UC-08]
    H --> J[Progress, UC-09]
    I --> J
    M[Mentor profile and credentials, UC-06] --> B
    K[Admin verifies, UC-10] --> M
    R[Resources, UC-07] -.-> F
    S[Moderation, UC-11] --> R
```

## 6. Non-functional requirements
Performed: Le Nguyen Anh Tri, Lam Chi Hao | Reviewed: Nguyen Minh Duc | Edited: Lam Chi Hao (AI-assisted)

### 6.1 Targets and evidence

| ID / quality | Target | Evidence on `main` |
| --- | --- | --- |
| NFR-01 Booking integrity | At most one confirmed booking per time | `test_booking.py`; random action sequences in `test_properties.py`; NT-04 with 50 learners at once |
| NFR-02 Privacy and authorization | Outsiders get 404; only participants read a booking, room or brief | `test_access_boundaries.py` and row-level security tests |
| NFR-03 Persistence | Bookings, notes and revisions survive refresh and restart | Browser journeys in `backend/tests/e2e/`; NT-07 stops the server while a person is posting |
| NFR-04 Accessibility | Labelled controls, keyboard focus, 390 px layout without horizontal scrolling | `browser_a11y_sweep.py`; NT-09, an axe-core scan of 14 pages; a full WCAG 2.2 AA audit has not been done |
| NFR-05 Performance | Search under 300 ms for 5,000 profiles; first paint under 1.5 s on the hosted app | NT-01 and NT-10 in `docs/test/test_reports.md`, measured on one computer. The hosted app met the first-paint target on 2026-12-24 but not the search target (median 3.8 s, `docs/test/evidence/PA5/hosted.json`); the API now moves next to the database |
| NFR-06 Collaboration | No silent overwrite; partner's save visible within the polling interval | `test_workspace_sync.py` and the save-conflict browser journey |
| NFR-07 AI behaviour | Timeout, retry and preserved notes on failure | `test_ai_failure_paths.py` (fake provider) |
| NFR-08 Availability | 99.5 % during a pilot, with daily backups | NT-11 restores a full backup locally, with identical data and access rules. The hosted database is copied by hand (`docs/deployment.md`); the 99.5 % is a target, not a measurement |
| NFR-09 Security | HTTPS, HttpOnly SameSite cookies, hashed session tokens, no secrets in Git, server-only AI key | `core/security.py`; GitGuardian on every pull request |
| NFR-10 AI safety | Consent, input filter, output validation, disclaimer | `test_learning.py`, `test_ai_failure_paths.py` |
| NFR-11 Cost | No fixed cost per session during the pilot | Free tiers; AI off by default; rate limits in FG6 |
| NFR-12 Compatibility | Current Chrome, Safari, Firefox and Edge | NT-08: Chromium (the engine of Chrome and Edge), Firefox and WebKit (the engine of Safari) |

### 6.2 Degradation

Booking, the study room and completion never depend on AI. If generation fails, the saved notes are shown without AI. If search fails, the page offers a retry and keeps the search terms. If a save conflicts, both versions are kept. If Supabase Realtime is unavailable, presence falls back to tabs of the same browser and the notes still work.

### 6.3 Classification
Performed: Le Nguyen Anh Tri, Lam Chi Hao | Reviewed: Nguyen Minh Duc | Edited: Lam Chi Hao (AI-assisted)

| Class | Requirements | Why it belongs here |
| --- | --- | --- |
| Product | NFR-01 to NFR-07, NFR-12 | They limit how the running product behaves |
| Organisational | NFR-08, NFR-11 | They come from how a student team works: free hosting, no operations staff |
| External | NFR-09, NFR-10 | They come from outside: privacy of minors, academic integrity, the rules of the AI provider |

### 6.4 Ethics
Performed: Le Nguyen Anh Tri, Lam Chi Hao | Reviewed: Nguyen Minh Duc | Edited: Lam Chi Hao (AI-assisted)

| Principle | What it means for Mentora | What the product or the team does |
| --- | --- | --- |
| Public interest | Learners can be minors, and a peer can teach something wrong | A mentor accepts each learner first; checked grades are marked; an administrator can suspend an account |
| Confidentiality | Notes, briefs and evidence are private | Only participants can read a room; the evidence is visible to its owner and to administrators only |
| Academic honesty | A study tool must not do the homework | The AI organises the learner's own notes and refuses homework and exam requests |
| Honest claims | People trust labels | The ranking score is called relevance, not success; the AI text is a suggestion; an unchecked grade is never shown as checked |
| Consent | Notes belong to two people | Both must agree before any note goes to the AI provider, and each can withdraw |
| Competence | The team does not promise what it cannot check | Missing features are listed in *Future scope*, and untested qualities are named as untested |
| Intellectual property | Mentors upload files | Anyone can report a file; an administrator can hide or remove it with a reason |
| Colleagues and the course | Work and AI help must be visible | Each section names who did, reviewed and edited it, and AI use is declared |

### 6.5 Rules for learners under 18
Performed: Le Nguyen Anh Tri, Lam Chi Hao | Reviewed: Nguyen Minh Duc | Edited: Lam Chi Hao (AI-assisted)

The course demo uses invented accounts only. A pilot with real school students may start only when these rules are in force.

| Rule | In the product today | Needed before a pilot |
| --- | --- | --- |
| Consent | — | Written consent of a parent or guardian, collected by the school, and a simple explanation for the student |
| Age | The profile stores school level, not a date of birth | The school confirms who is under 18; Mentora stores no birth dates |
| Mentors | A mentor's grades can be checked; an administrator can suspend an account | Identity check, and a code of conduct signed by each mentor who works with minors |
| Contact | Only an accepted pair can book and share a room. There is no private chat, and no audio or video is recorded | A rule for the outside call: a school account, and a guardian may join |
| Notes | Both people must agree before notes go to the AI | For minors the guardian's consent covers the AI as well; otherwise AI stays off |
| Reports | Course files can be reported; decisions need a reason | A named contact person who answers within one school day |
| Data | Private rooms; hashed session tokens | Deletion on request (SCRUM-137) |

## 7. Sources
Performed: Le Nguyen Anh Tri, Lam Chi Hao | Reviewed: Nguyen Minh Duc | Edited: Lam Chi Hao (AI-assisted)

This edition is based on the PA4 and PA5 course briefs, the PA1 survey, the team contract, `docs/management/feedback-lessons.md`, the use-case document and the source code as of 2026-12-24. Earlier editions remain in Git history. Standards such as ISO/IEC 25010 and WCAG 2.2 are design references, not certifications.
