# Vision Document
Performed: Le Nguyen Anh Tri, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex
## Mentora — Peer Tutoring and Collaborative Study Platform
Performed: Le Nguyen Anh Tri, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

**Course:** CSC13002, class 24C04 · **Group:** 09
**Source authors:** Le Nguyen Anh Tri, Hao Lam and the contributors recorded in the PA2 version
**Version:** 3.0 (PA3 reconciled edition) · **Date:** 2026-11-14
**Scope:** target product requirements with explicit PA3 implementation boundaries; no certification or production deployment claim.

## 1. Introduction
Performed: Le Nguyen Anh Tri, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

### 1.1 Purpose and product boundary
Performed: Le Nguyen Anh Tri, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Mentora helps learners find a peer mentor, agree on a study goal, reserve a session and retain what they learn. The human mentor teaches, reviews work and manages availability. The intended product adds private collaborative notes/whiteboard, bounded AI study assistance, revision assets, reviews and course resources.

This vision defines nine functional groups and their measurable acceptance targets. The current PA3 increment implements Session Booking & Availability locally. Other capabilities remain target requirements or UI prototypes, as explicitly stated below. The project uses five assignment-aligned Scrum sprints; it is not described as five weeks or as five already completed increments.

### 1.2 Audience and account eligibility
Performed: Le Nguyen Anh Tri, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Learners include secondary/high-school students, university students and independent learners seeking course or exam guidance. Mentors are peers whose claimed competence and teaching scope are visible. Administrators verify credentials and moderate the catalogue/content.

**Account policy:** target Google sign-in accepts personal and school-issued Google accounts. University email-domain membership is not required. This follows the open, multi-level audience and removes the contradictory campus-domain gate. A valid account is not proof of mentor qualifications. Mentor verification is separate; administrator privileges cannot be self-selected during onboarding. The local PA3 selector uses synthetic identities only and is not Google authentication.

The public-pilot policy for minors' consent, safeguarding, retention and permitted contact must be reviewed before collecting real minor data. The demo uses synthetic data and does not establish legal-policy compliance.

### 1.3 Human mentor and AI responsibilities
Performed: Le Nguyen Anh Tri, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

| Responsibility | Human mentor | Meowtor target behavior |
| --- | --- | --- |
| Teaching | Explain concepts, guide problem solving and evaluate understanding | Never replace the instructor or solve homework/exams |
| Goals and scheduling | Set teaching boundaries and availability | Suggest brief structure or compatible times; deterministic booking logic enforces reservations |
| Resources | Curate appropriate syllabus/materials | Organize authorized text supplied by participants |
| During a session | Teach and co-author notes/whiteboard | Optional passive formatting and selected revision tags |
| Revision | Review learning needs and recommendations | Generate notes-grounded summaries, short revision plans, quiz questions and flashcards with visible failure handling |

No AI model enforces booking consistency. The implemented database/API performs that work. Gemini remains a planned provider option, not a currently verified deployment or mandatory model version. ElevenLabs Adam is used for the demonstration narration, not for Meowtor's study logic.

## 2. Positioning and problem statement
Performed: Le Nguyen Anh Tri, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

### 2.1 Problem and opportunity
Performed: Le Nguyen Anh Tri, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Students often rely on fragmented group chats, informal availability negotiation and unverifiable peer recommendations. They need a clear mentor scope, dependable reservation, a focused place to study and resources they can revisit. Mentors need manageable availability, context about the learner's question and trustworthy feedback.

| For | Who need | Mentora offers | Intended benefit |
| --- | --- | --- | --- |
| Learners | Affordable, course-grounded peer support | Discovery, visible mentor scope, booking and revision aids | Less scheduling friction and clearer study goals |
| Peer mentors | A credible way to offer help | Profile/credential workflow, availability and participant context | Predictable sessions and relevant feedback |
| Administrators | Accountability and catalogue quality | Role-restricted verification and moderation | Reviewable decisions without exposing private learner records |

### 2.2 Problem statement and product position
Performed: Le Nguyen Anh Tri, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

| Problem-statement element | Description |
| --- | --- |
| The problem of | Finding suitable peer help and coordinating a dependable study session across fragmented channels |
| Affects | School/university learners and peer mentors with limited time and unclear availability |
| The impact of which is | Repeated scheduling messages, mismatched expectations, uncertain mentor scope and lost study context |
| A successful solution would be | Show mentor scope and future availability, persist conflict-free reservations and support a private learning/revision workflow |

| Position-statement element | Description |
| --- | --- |
| For | School/university and independent learners seeking peer academic guidance |
| Who | Need suitable support, clear expectations and manageable session scheduling |
| The product name | Mentora |
| That | Connects peer mentors and learners through discovery, booking, private study and revision resources |
| Unlike | Reliance on fragmented informal chats or independently arranged tutor contacts |
| Our product | Intends to keep mentor scope, session state, authorized written work and revision context connected; PA3 delivers the booking portion |

### 2.3 Alternatives and competitors
Performed: Le Nguyen Anh Tri, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

This comparison is based on the team's PA1 survey and saved screenshots, not a fresh market audit. Current prices and feature availability are not assumed. The original survey is `docs/management/existing_app_survey.md`; its saved evidence is retained in the repository.

| Alternative | Surveyed pattern to learn from | Mentora design response |
| --- | --- | --- |
| Wyzant | Mentor profiles, subject filters and visible review signals | Show mentoring scope and qualification status before booking |
| Preply | Clear scheduling flow and mobile booking cues | Keep time selection, learner brief and confirmation understandable |
| Superprof | Broad tutor discovery and profile comparison | Add explicit course/subject coverage and availability |
| Gia sư Dân Trí | Familiar Vietnamese school-subject and tutor-matching context | Support school levels and local course taxonomy |
| VietTutor | Localized subject/location discovery | Use relevant course/subject tags instead of forcing university-only access |
| Informal chat groups | Familiar communication with fragmented records | Keep session state, authorized notes and resources in one workflow |

The product's intended differentiation is the combined peer-learning loop, private text/whiteboard collaboration and notes-grounded revision. These are target features, not claims that every competitor lacks them or that the whole loop is already implemented. Commercial payments and native mobile apps are outside the initial scope.

## 3. Stakeholders, needs and user environments
Performed: Le Nguyen Anh Tri, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

### 3.1 Stakeholders and roles
Performed: Le Nguyen Anh Tri, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

| Stakeholder | Main need | Authority / boundary |
| --- | --- | --- |
| Learner / mentee | Find suitable support and manage a booking | Own bookings and authorized session resources |
| Peer mentor | Publish scope/availability and prepare for learners | Own profile/availability; access assigned sessions |
| Administrator | Review credentials, reports and course records | Explicit admin role; no self-elevation through onboarding |
| Project team | Deliver reviewable increments and evidence | Follow course brief, team contract and actual review workflow |
| Course evaluator | Inspect source, specifications, prototypes and process evidence | Course requirements determine acceptance, not a generated completion label |

### 3.2 Prioritized needs
Performed: Le Nguyen Anh Tri, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

| Need | Priority | Functional response | Acceptance signal |
| --- | --- | --- | --- |
| Accessible accounts across school levels | Must | FG1 | Personal/school Google accounts follow the same eligibility policy |
| Clear mentor scope and credentials | Must | FG1/FG2 | Pending/verified status and boundaries are visible |
| Search by subject/course | Must | FG2 | Filters and an understandable no-results state |
| Suitable time selection | Must | FG3 | Stored future availability shown in Vietnam time |
| No double booking | Must | FG3 | Exactly one confirmed booking per slot under contention |
| Prepared study goal | Must | FG3/FG5 | Brief saved with booking; manual entry works without AI |
| Private collaboration | Must | FG4 | Only session participants access saved notes/whiteboard |
| Preserve study work during failures | Must | FG4/FG6 | Save/error/retry paths do not silently lose prior data |
| Honest AI assistance | Must | FG5/FG6 | Grounded outputs and explicit unavailable/failure states |
| Revision materials | Should | FG6 | Summary, quiz and flashcards linked to authorized notes |
| Useful feedback and progress | Should | FG7/FG8 | Eligible reviews and defined, data-backed metrics |
| Reusable course resources | Should | FG9 | Authorized upload, preview, download and moderation |

### 3.3 User environments
Performed: Le Nguyen Anh Tri, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

The target is a responsive browser application on laptops, desktops, tablets and phones, including shared library computers and variable-quality campus/mobile networks. Users may study in quiet rooms where text/whiteboard collaboration is useful. Pointer, keyboard and touch interaction must be supported where the relevant feature requires them. No installable PWA/offline capability, stylus device matrix or specific network bandwidth has been verified yet.

The **verified PA3 environment** is a local browser connecting to Next.js on loopback port 3039, FastAPI on 8039 and PostgreSQL in a dedicated Docker service on 55439. Chromium desktop and 390px-wide mobile-layout checks passed. This does not establish support on every browser, operating system or physical tablet.

The **target hosted environment** needs HTTPS, real Google authentication, deployed database/storage controls, reviewed provider data policies and failure handling. Accounts may be personal or school-issued. Hosted provider setup, backups, costs, quotas and school-network compatibility must be verified before a public pilot; no historical free-tier allowance is a guarantee.

## 4. Product overview and dependencies
Performed: Le Nguyen Anh Tri, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

### 4.1 System perspective
Performed: Le Nguyen Anh Tri, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

```mermaid
flowchart LR
    Learner[Learner] --> Web[Responsive Mentora web app]
    Mentor[Peer mentor] --> Web
    Admin[Explicit administrator role] --> Web
    Web --> API[Application API and authorization]
    API --> DB[(PostgreSQL: users, bookings and authorized study data)]
    API -. target production identity .-> Google[Google OAuth: personal or school account]
    API -. target study support .-> AI[Reviewed inference provider]
    API -. target resources .-> Storage[Authorized object storage]
    Web -. target workspace .-> Sync[Notes and whiteboard synchronization]
    API -. target external scheduling .-> Calendar[Calendar or meeting provider]
```

Solid paths describe the application/data boundary. Dotted paths identify target integrations, not completed PA3 services. The actual demo has deterministic Python booking logic, local PostgreSQL and synthetic session cookies.

### 4.2 Assumptions and validation
Performed: Le Nguyen Anh Tri, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

| Assumption | Validation required | Fallback / consequence |
| --- | --- | --- |
| A target user can use a Google account | Test personal and school-issued accounts in real OAuth | Do not silently introduce a domain gate or claim demo selection verifies identity |
| Database can enforce booking integrity | Run actual row-lock/unique-constraint contention tests | Stop confirmation delivery if duplicate winners occur |
| Participant collaboration is usable on intended networks/devices | Two-account synchronization, disconnect and device tests | Define conflict/save behavior; do not claim simultaneous editing from autosave alone |
| Providers fit cost/privacy requirements | Review actual plan, limits, configuration and terms before use | Disable optional provider behavior; retain manual/core flows where possible |
| AI outputs are safe and useful | Review representative outputs and adversarial cases separately from schema tests | Preserve notes; show failure and let the learner retry or continue |
| Schedule and team capacity fit the course | Verify deadlines, available effort and peer review | Re-plan explicitly; do not silently remove a required group |

### 4.3 Technology and implementation boundaries
Performed: Le Nguyen Anh Tri, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

| Layer | PA3 verified implementation | Target / unresolved integration |
| --- | --- | --- |
| Frontend | Next.js 16.4.1, React 19.3.0, TypeScript, Tailwind 4, Reicon; Bun lock | Broader browser/device and accessibility audit |
| API | Python FastAPI/Pydantic; dependency versions in `backend/uv.lock` | Real Google identity, account lifecycle and hosted configuration |
| Persistence | PostgreSQL 17 with booking RLS, transactions and constraints | Hosted Supabase configuration and policies for other data |
| Study workspace | UI prototype | Notes/whiteboard engine and concurrency behavior |
| Meowtor | UI prototype; manual booking brief works | Reviewed inference provider, privacy controls and output evaluation |
| Resources | UI prototype | Storage, file validation and authorized access |
| Demo production | ElevenLabs Adam narration through a local recording tool | Not a user-facing product feature |

The source lockfiles, not historical runtime versions or marketing names, define the reproducible PA3 setup. No claim is made that a standards reference certifies this implementation.

## 5. Functional requirements and workflows
Performed: Le Nguyen Anh Tri, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

### 5.1 Authentication and role-based access — FG1
Performed: Le Nguyen Anh Tri, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

The target product accepts personal and school-issued Google accounts without a university-domain gate, so school-age and university learners can use the same service. First-time users choose learner or mentor and complete the required profile, while administrator privileges are assigned separately. Invalid provider responses, denied consent, suspension and expiry must be handled without privilege escalation, and mentor qualifications remain pending until a separate credential review. This gives learners accessible sign-in and administrators explicit role boundaries. PA3 implements synthetic sessions and server-side role/ownership checks only; related cases are UC-01, UC-06, UC-10 and UC-11.

### 5.2 Mentor discovery and matching — FG2
Performed: Le Nguyen Anh Tri, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Learners search stored public mentor profiles by course, subject, school level, rating and availability, then inspect teaching scope and verification status. Compatibility explanations must show their basis and never imply verified qualifications. Empty searches, removed profiles and unavailable scoring need clear recovery paths, with ordinary stored/filter search continuing when optional AI fails. This helps learners compare suitable mentors before reserving a session. Related cases are UC-02 and UC-06, and PA3 evidence is a prototype.

### 5.3 Session booking and availability — FG3
Performed: Le Nguyen Anh Tri, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Mentors publish nonoverlapping future slots, and learners hold a free slot for ten minutes while entering a topic and optional study questions. Confirmation checks server-owned identity, hold ownership/expiry and availability transactionally; the learner and assigned mentor can then view the saved booking. Learners cancel future sessions through a confirmation step, preserving history and freeing the slot, and the local increment provides an ICS download. These controls reduce scheduling friction for both participants, with PA3 delivering 60-minute sessions, manual briefs and synthetic accounts. Selectable 30/60-minute sessions, rescheduling, notifications, external calendar/meeting integration and workspace provisioning remain target extensions of UC-03, not delivered behavior.

### 5.4 Private study workspace — FG4
Performed: Le Nguyen Anh Tri, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

The target workspace provides participant-only text notes, code/LaTeX formatting and a whiteboard for focused peer study. Concurrent editing, saves, reconnection, conflict resolution and access revocation must be specified and verified before acceptance. This workflow must not record session audio or video, and a saved snapshot does not establish live synchronized editing. Learners and mentors benefit from shared written context that can support later revision. UC-04 is currently represented by a prototype rather than an implemented collaborative backend.

### 5.5 Meowtor study booster — FG5
Performed: Le Nguyen Anh Tri, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

The target assistant helps structure a short diagnostic brief, explains compatibility signals, formats selected written material and marks content for revision. Mentors retain teaching authority, and the assistant must not solve homework/exams or act outside user authorization. Only authorized, consented written content may be processed under a reviewed provider policy, with explicit handling of unsafe input, consent changes, malformed output and unavailable service. This helps learners prepare and organize their work while preserving the human mentor’s role. Related cases are UC-02–UC-05; product AI inference is not implemented in the PA3 booking flow.

### 5.6 Post-session synthesis, quiz and flashcards — FG6
Performed: Le Nguyen Anh Tri, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

After a session, authorized written notes can produce a concept summary, a three-day revision plan, three to five self-assessment questions and flashcards with difficulty ratings. Outputs must link to source notes and remain suggestions requiring user judgment. Empty-note, retry and regeneration paths must preserve saved notes and session completion if synthesis fails. Learners benefit from reusable revision material, while mentors keep the original learning context available. UC-05 is represented by a prototype in PA3, not a verified generation service.

### 5.7 Reviews, ratings and reputation — FG7
Performed: Le Nguyen Anh Tri, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

An eligible learner submits one review after a completed session, with separate clarity, patience and punctuality ratings plus optional text. Duplicate/ineligible submissions, edits according to policy and moderation need defined behavior, and displayed aggregates need explicit calculations. Badge thresholds, Koban values and fraud rules require a recorded decision rather than inference from illustrative numbers. This gives learners relevant feedback and mentors a reviewable reputation record. UC-08 is a prototype whose current single scale still needs repair to meet the three-rating requirement.

### 5.8 Study progress analytics — FG8
Performed: Le Nguyen Anh Tri, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Learners and mentors view authorized completed-session counts, study hours and explicitly defined topic/progress signals. Empty histories and unavailable calculations must be understandable, with metrics traceable to stored events. Self-reported confidence is not proof of mastery, and clearly labeled metrics help learners understand their study history and mentors review teaching activity. UC-09 is represented by a prototype in PA3.

### 5.9 Course resources and moderation — FG9
Performed: Le Nguyen Anh Tri, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Authorized mentors upload course-tagged resources so learners can search, preview and download permitted files. File type/size validation, upload retry, access rights, removal and download behavior must be defined before acceptance. Administrators manage reported resources and catalogue entries through explicit privileges and recorded decisions. This gives learners reusable materials and moderators a reviewable intervention path; credential/account moderation also supports FG1/FG2 rather than forming a tenth group. Related cases are UC-07, UC-10 and UC-11, and PA3 evidence is a prototype.

### 5.10 End-to-end target workflow and PA3 boundary
Performed: Le Nguyen Anh Tri, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

```mermaid
flowchart LR
    A[Sign in and verify role] --> B[Discover mentor and inspect scope]
    B --> C[Select availability and hold]
    C --> D[Write brief and confirm booking]
    D --> E[View booking or cancel]
    D -. future integration .-> F[Private notes and whiteboard session]
    F -. future .-> G[Complete and generate revision assets]
    G -. future .-> H[Review mentor and update defined progress]
    H -. future .-> B
    R[Authorized course resources] -. future .-> F
```

PA3 implements C–E and mentor availability publication, using synthetic authenticated sessions. A/B and F onward are target product capabilities or prototypes; external calendar/Meet/email behavior is not invoked. The specification document contains the basic and exception flows and identifies remaining prototype coverage gaps.

## 6. Non-functional requirements and acceptance evidence
Performed: Le Nguyen Anh Tri, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

### 6.1 Measurable targets
Performed: Le Nguyen Anh Tri, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

All entries below are acceptance targets, not measured production guarantees. Provider terms, quota and pricing are checked at the time of deployment rather than asserted from old notes.

| ID / quality | Target and verification method | PA3 evidence / remaining verification |
| --- | --- | --- |
| NFR-01 Booking integrity | At most one confirmed booking per slot; exercise concurrent holds/confirmation at the actual database | Two-user contention and duplicate-confirmation integration cases pass; broader load remains unmeasured |
| NFR-02 Privacy and authorization | Unauthenticated access denied; only learner/assigned mentor can read a booking; unrelated learner cannot cancel/export it | API cases and direct PostgreSQL RLS isolation pass for the local booking scope |
| NFR-03 Persistence | Confirmed/cancelled state survives refresh and API process restart | Browser rehearsal and real restart comparison passed |
| NFR-04 Accessibility and usability | Labeled controls, keyboard/focus access and 390px layout without horizontal overflow; target WCAG 2.2 AA through a separate audit | Labels/focus and 390px Chromium layout checked; full conformance not certified |
| NFR-05 Performance | Target hosted FCP at most 1.5 s; ordinary search at most 300 ms for a defined 5,000-profile dataset | No hosted or representative search benchmark yet; record runtime, network and percentile distribution before claiming success |
| NFR-06 Collaboration latency | Target at most 100 ms under a specified same-region two-user workload; measure reconnect and conflict behavior separately | Prototype only; no sync latency or bandwidth measurement |
| NFR-07 AI response behavior | Show progress promptly; time out failed requests and preserve source notes; measure full-generation latency on representative inputs | No study-model deployment/evaluation yet; a 1.5 s complete-generation guarantee is not asserted |
| NFR-08 Availability and recovery | Target 99.5% service availability during the agreed pilot; define monitoring, daily backup and tested restore | Local Docker volume exists; no uptime, automated backup or restore guarantee verified |
| NFR-09 Hosted security | HTTPS, secure HTTP-only cookies, CSRF/origin defenses, reviewed role policies, secret isolation and rate limits | Local HTTP demo is loopback-only with opt-in synthetic authentication; public deployment requires its own review |
| NFR-10 AI safety/data handling | Block direct homework/exam solving and unauthorized data processing; review representative/adversarial outputs and provider policy | Requirement/prototype only; software schema checks cannot establish model quality or provider retention behavior |
| NFR-11 Cost | Prefer student/free allowances and a documented zero-out-of-pocket operating target; monitor actual quotas and disable optional work before overrun | No vendor credit amount or free-tier capacity is guaranteed; explicit authorization is needed for new spending |
| NFR-12 Compatibility | Test current Chrome, Safari, Firefox and Edge plus relevant keyboard/touch/stylus devices before claiming support | Chromium desktop/mobile-layout rehearsal only; PWA, offline and physical stylus tests remain future work |

### 6.2 Failure and degradation boundaries
Performed: Le Nguyen Anh Tri, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Booking must remain usable without product AI; a manual topic/brief is supported. Existing notes and completion should survive optional synthesis failures. Search should expose ordinary stored results when scoring fails. External calendar failure must not create duplicate bookings. Collaboration must define save/conflict behavior rather than silently overwriting edits. These are specific acceptance cases to implement and verify within the relevant increment, not claims that every future fallback already exists.

## 7. PA3 delivery and remaining acceptance
Performed: Le Nguyen Anh Tri, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

The local booking group has frontend/API/database integration, Spec Kit feature artifacts, 17 integration tests, a Chromium rehearsal, restart-persistence evidence and a narrated Unlisted demo. See `docs/pa3-submission/verification.md`. Main/alternative prototype screens exist for the other use cases, but current screenshots do not exhaust every exception flow.

The project plan and vision now use the same nine-group decomposition, open Google-account policy and booking-first PA3 scope. The Jira sprint snapshot still contains its old Authentication goal and must be reconciled through an actual team decision. Google OAuth, hosted services, provider privacy controls and the remaining product groups are not implied by the local demo.

Actual PA2 TA comments, real meeting details, student peer approval and the course portal receipt remain external evidence. This document revision resolves the identified internal contradictions; it does not claim feedback-specific approval without the feedback.

## 8. Sources and revision provenance
Performed: Le Nguyen Anh Tri, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Sources are the PA3 course brief, prior PA2 vision and survey artifacts, team contract, current use-case specification, source/lockfiles and the live Jira snapshot supplied/read on 2026-11-14. Standards such as ISO/IEC 25010, WCAG 2.2 and requirements-engineering guidance are design references, not certificates. No exact cloud price, quota, legal-compliance status or provider privacy promise is adopted without current verification.

The PA2 version remains in Git. This revision is authorized by Hao Lam's request to reconcile the plan, schedule, eligibility, requirements, competition and environment sections. It preserves all nine product groups and separates target behavior from verified PA3 behavior. Current independent review and pending human approval are recorded explicitly in section attribution.
