# Mentora master implementation plan

**Current execution decision — 15 November 2026:** Hao reports the team has locked a five-day, complete-app Sprint 4 (November 15–19). Use the [Sprint 4 plan](sprint4/README.md), [atomic task data](sprint4/plan.json), and [HTML roadmap](../../deliverables/mentora-roadmap.html) for active assignments, dates and acceptance. They supersede the provisional stage/capacity/assignment forecasts below and in linked planning notes. The November 12 implementation statements below are historical: PA3 now has a real booking backend/database, while other flows still need implementation. Course briefs remain authoritative; this target does not establish completion or the portal deadline.

Status: working implementation baseline, 12 November 2026. Owner decisions in this document supersede conflicting *implementation intentions* in older plans; preserve those documents as submission history. Course briefs and staff instructions remain authoritative. Task assignments below are proposals, not claims of acceptance or live Jira status. Confirm dates, current work and team capacity at planning.

## How to use this plan

This document is the canonical index and cross-system baseline. Start here for priorities, decisions, dependencies and the complete system map; use the linked plans for execution details. When a feature changes, update its detailed plan and the relevant summary here, then align the formal PA artifacts and Jira. Course briefs remain authoritative, and historical submission documents are not silently rewritten.

1. [Architecture, database and state machines](master-plan/architecture-and-data.md): client/server responsibilities, proposed schema, transactions, authorization and lifecycle rules.
2. [Subsystems and work packages](master-plan/subsystems-and-work.md): suggested owners and reviewers, implementation tasks, dependencies and acceptance conditions.
3. [Flows and UI design](master-plan/flows-and-ui.md): user journeys, failure states, screen inventory and design-system work.
4. [Delivery and quality](master-plan/delivery-and-quality.md): sprint checkpoints, PA traceability, verification, risks and decision tracking.
5. [Team execution and assignments](master-plan/team-execution.md): person-by-person scope, reviewers, handoffs and an actionable issue backlog.
7. [Three-round review and final-scope map](master-plan/iteration-review.md): changes from each iteration, all ten functional groups, remaining tasks and delivery waves.
6. [Risks and solutions](master-plan/risks-and-solutions.md): three planning passes, researched failure modes, mitigations and checks.

**Planning workflow:** confirm the live board and team capacity; agree the next slice and unresolved decisions; turn each work package into small Jira issues with one owner, a peer reviewer and acceptance criteria; implement against the relevant Spec Kit feature; integrate, test and record evidence. Treat the named people as suggestions until they accept. Decisions and scope changes should be dated and reflected in all affected plans rather than assumed from a prototype.

## 1. Reality and decisions

Mentora is a peer tutoring application: a learner discovers a mentor, books time, collaborates in a session and reviews study material. Human mentors teach; Meowtor assists with study organization. The repository currently contains six prototype screens, shared navigation and a canned copilot, plus requirements and course documentation. It does not contain a functional backend, database migrations or feature specifications. Prototype booking timers and AI labels do not establish actual locking or model integration. Check the live branch and Jira before treating any work as complete.

Hao Lam decided on 12 November: first vertical slice is **discovery and booking** (with authentication as prerequisite); use **Supabase Auth**; collaborative whiteboard and advanced matching are stretch goals. Existing Sprint 3 descriptions disagree; this is the chosen direction, subject to course deadlines. Core MVP is sign-in, profile/availability, discovery, booking, session notes, AI study aid and review. Deliver functional groups required by the briefs, but agree the final list and prioritization with the team; do not count mock screens as working features.

Evidence: [vision](../requirements/vision_document.md), [use cases](../requirements/use_cases.md), [project plan](project_plan.md), [architecture](../analysis-and-design/software_architecture_document.md), [UI design](../analysis-and-design/ui_design.md), [weekly meetings](weekly_reports.md), [PA3](../pa3/pa3-2026.md), [PA4](../pa4/pa4-2026.md), [PA5](../pa5/pa5-2026.md). Sprint 2 review reports readiness, but this is meeting testimony, not proof of submission or current Jira state. Sprint 3–5 meeting evidence and current assignments need checking. Older documents conflict on sprint scope, auth, stack versions, design tokens and accessibility targets; reconcile their current versions as the relevant PA deliverables are updated.

## 2. System model and architecture

**Architecture patterns: Client–Server and Repository.** In Client–Server, the Next.js browser application is the client and the application API is the server responsible for business rules and authorized data access. In the Repository architecture, the shared PostgreSQL database is the central persisted data store used by application subsystems through controlled access paths. Supabase Auth and the AI provider are supporting services. The server is organized as a modular monolith; this is an implementation structure within these patterns. Subsystems must respect a shared schema, ownership and authorization rules; a central database does not grant unrestricted access.

Actors: learner and mentor (one account may have both roles); admin reviews credentials and moderation where implemented. External systems: Supabase Auth/Postgres and an AI provider; deployment and provider quotas remain to be validated. A browser uses Next.js pages and components; authenticated requests reach a single application API, use cases enforce permissions and business rules, repositories persist to Postgres, and adapters integrate auth and AI. Start as a modular monolith. No microservices, queues or abstractions without a concrete need. Proposed API: FastAPI, consistent with the SAD; confirm runtime versions and deployment feasibility before implementation. Never expose service credentials to the browser.

```mermaid
flowchart LR
  L[Learner / mentor] --> UI[Next.js UI]
  A[Admin] --> UI
  UI --> Auth[Supabase Auth]
  UI --> API[Application API]
  API --> UC[Use cases]
  UC --> Repo[Repositories]
  Repo --> DB[(Postgres)]
  UC --> AI[AI adapter]
  AI --> Provider[Model provider]
```

**Data-access implementation: repository classes.** This is distinct from the Repository architecture pattern above: Repositories provide feature-focused access to persisted data and hide query and storage details from use cases. Use cases own business decisions and transaction boundaries; repositories do not decide permissions or state transitions. Implement concrete repositories for the data access each feature needs, without adding a generic abstraction for every table.

Suggested structure: `features/<domain>/{api,schemas,use_cases,repository,models}` in the backend and `features/<domain>/{components,hooks,api}` in the frontend, with shared UI primitives and tokens. Route handlers parse input, identify actor and call one use case. Use cases own decisions and transaction boundaries. Repositories encapsulate queries, not business rules. Services encapsulate reusable domain logic or external integrations; do not create a service for every function. Tasks are small Jira units or asynchronous jobs only when necessary; avoid introducing background workers for synchronous MVP operations. Validate external input, return predictable errors, log failures without secrets, use migrations and keep tests near behavior. Document API contracts before parallel implementation.

## 3. Data model and invariants

Proposed minimum relational model; validate against use cases before migration. UUID primary keys, foreign keys, created/updated timestamps where useful; store instants in UTC and display a user-selected time zone. Avoid storing sensitive notes in logs.

| Entity | Key fields / relationships | Constraints |
| --- | --- | --- |
| Profile | auth user ID, name, role capabilities, bio | one per auth user; user edits own profile |
| Subject, mentor subject | name/code; mentor and subject | unique mentor/subject |
| Availability slot | mentor, start/end, status | end after start; prevent overlapping active slots for a mentor |
| Booking | slot, learner, status, hold expiry, brief | at most one active hold/confirmed booking per slot; learner differs from mentor |
| Session | booking, status, start/end | one per confirmed booking |
| Session note | session, content, version | only participants can read/write; detect conflicting edits |
| AI artifact | session, type, input version, output, status | participants only; identify generated content and failure |
| Review | booking, author, rating, text | one learner-to-mentor review per completed booking |
| Resource (later) | owner, subject, metadata, storage key | access controlled; validate uploads |

Use database-enforced constraints plus a transaction to acquire a hold; lock the slot row, check its current booking and expiry using server time, then insert/update atomically. Expired holds can be reclaimed transactionally, without requiring a scheduled job. Confirmation must reject expired holds. Test simultaneous requests with separate transactions; client countdown is display only. Verify the exact Postgres exclusion/uniqueness strategy in the schema spike, including time overlap and cancellation. Authorization belongs on every server operation; if RLS is used, specify policies and test each actor, never assume its presence alone protects a privileged API.

## 4. Explicit state machines

Invalid transitions return a clear conflict and leave persisted state unchanged. All transitions are server-authoritative, authorized, transactional where needed and safe on retry.

| Object | States and permitted transitions | Invariants / failure |
| --- | --- | --- |
| Profile | draft → active; active → suspended (admin); suspended → active (admin) | only active mentors appear in discovery; sign-in failure does not activate profile |
| Slot | open → held → booked; held → open on expiry/release; booked → open on permitted cancellation | one live hold or booking; time past start cannot be newly held |
| Booking | held → confirmed or expired or cancelled; confirmed → cancelled or completed | confirm only before expiry; only participants can view; define cancellation cutoff before launch |
| Session | scheduled → in_progress → completed; scheduled → cancelled | only booking participants enter; completed notes are retained; reconnect must not silently discard edits |
| AI artifact | requested → generating → ready or failed; failed → requested on explicit retry | show pending/error; never present mock output as generated; validate structured output and retain source version |
| Review | draft → submitted; submitted → edited if policy allows | only the booking learner reviews the mentor after completion; no duplicate review |

Slot and booking state must update together in one transaction. Session completion and review eligibility must be coordinated. A simple notes version check is a possible reduced collaboration scope pending agreement; real-time multi-user editing requires a deliberate conflict-resolution protocol and two-client testing, not last-write-wins disguised as collaboration.

## 5. Subsystems, components and assignable tasks

Names are suggested owners based on existing documentation, not confirmed availability. Each task gets exactly one Jira assignee and a distinct peer reviewer, created and assigned before work; agree dates and links during sprint planning. Multiple people may assist without splitting accountability. Dependencies are intentional; pairs agree interfaces before coding.

| ID | Subsystem / components | Proposed owner / reviewer | Deliverable and acceptance | Depends |
| --- | --- | --- | --- | --- |
| F0 | Foundation: repo layout, local setup, CI, migrations | Hao Lam / Dat Nguyen | one documented startup path, health check, migration and smoke check; no secrets committed | — |
| F1 | Identity: Supabase login, session, profile, roles | Nguyen Minh Duc / Hao Lam | sign in/out, own profile, unauthorized requests denied | F0 |
| F2 | Mentor profile, subjects and availability | Nguyen Minh Duc / Dat Nguyen | mentor manages profile and slots; overlapping/invalid slots rejected | F1 |
| F3 | Discovery: search, filters, mentor card/detail | Tri Le / Nguyen Minh Duc | real persisted data, empty/error states; accessible filters | F2 |
| F4 | Booking: slot hold, confirmation, cancellation, brief | Hao Lam / Dat Nguyen | concurrent holds yield one winner; expiry, retry, permissions and timezone tested | F2 |
| F5 | Session: scheduled entry and notes | Nguyen Minh Duc / Tri Le | both participants access same persisted notes; unauthorized user denied; conflict handled visibly | F4 |
| F6 | Meowtor: study brief and post-session artifact | Hao Lam / Tri Le | real provider integration or explicitly labeled unavailable; structured result, timeout, retry and privacy tests | F5 |
| F7 | Reviews and basic resources | Dat Nguyen / Duc Van | eligible user submits one review; resource access bounded by policy | F5 |
| F8 | UI system and responsive integration | Tri Le / Duc Van | tokens, reusable primitives, six screens and core states; keyboard/mobile review | F1–F4 interfaces |
| F9 | QA, course evidence and release | Duc Van / Hao Lam | traceability, test results, bugs, meeting records, package and demo rehearsal | all |

Break each row into independently reviewable tickets: contract/spec, implementation, UI integration, tests. Keep changes small but land a usable vertical slice. Reviewers check behavior and readability, not just generated code. Rebalance owners after team confirmation. Verification and PA documentation are shared responsibilities, not a substitute for implementation.

## 6. End-to-end flows and UI work

1. **Onboard:** visitor signs in → completes learner/mentor profile → sees role-appropriate home. Handle denied sign-in, incomplete profile and expired session. F0/F1/F8.
2. **Publish and discover:** mentor selects subjects and available slots → learner searches/filters → opens mentor profile. Handle no results, invalid or overlapping slots. F2/F3/F8.
3. **Book:** learner selects slot → server creates ten-minute hold → learner enters brief → confirms → both see booking. Handle competing holds, expiry, refresh, cancellation, timezone and failed network retry. F4/F8. This is PA3's chosen first end-to-end slice; authentication and mentor setup are prerequisites.
4. **Study:** participants open confirmed session → add notes → complete session. Handle unauthorized access, reconnect and concurrent changes. F5/F8.
5. **Retain:** participant requests summary/flashcards → sees generation status → reviews result or retries failure → submits review after completion. Clearly label AI output and permit human checking. F6/F7/F8.
6. **Manage:** mentor edits future availability and participants view/cancel bookings; admin verification and moderation require agreed policy before release. F2/F4/F7.

Six existing routes are feed, discover, profile, booking, study room and post-session. Audit every control and either connect it to a real action, disable with an honest explanation, or remove it. Add sign-in, setup, booking management and admin views as required by the flows. Define a single token source for color, typography, spacing, radius and focus; resolve existing UI-spec/CSS disagreement in a design review. Build buttons, form fields, cards, dialogs, navigation and feedback states once. Specify loading, empty, error, disabled and success states, responsive layouts, keyboard operation, visible focus, contrast and accessible labels. Target WCAG 2.2 AA and verify applicable criteria; do not claim compliance without testing. Prototype claims about AI, live holds and privacy must match actual behavior.

## 7. Delivery and course traceability

- **Now / PA3:** confirm actual schedule and Jira board, reconcile plan and TA feedback; update use-case model/specs and Changes.md; produce Spec Kit artifacts for discovery/booking and deliver one real end-to-end functional group. Record demo and required meetings/evidence.
- **PA4:** second end-to-end group (session and study aid), updated use cases and Changes.md, C4 context/container/component and deployment diagrams matching actual code, generated tests reviewed and narrated demo. Whiteboard and advanced semantic matching are stretch, not blockers for core flow.
- **PA5:** complete agreed features and regression; test plan with at least five use cases and ten cases each; record actual results, link failed cases to reproducible bugs, rehearse the required 15-minute live demo with every member, and package all required artifacts. Confirm actual rubric and deadlines against staff instructions; do not rely on conflicting older 10-minute demo language.
- **Every sprint:** planning, two Scrum meetings and review; log AI usage, create Jira issues before work, record dates and capture complete board evidence as required by the PA briefs. Existing meeting records cover Sprints 1–2; verify later records externally before calling them missing.

Definition of done: acceptance criteria met, spec and relevant diagrams reflect behavior, code reviewed by a peer, appropriate automated tests pass, core flow manually demonstrated, accessibility and failure states checked, Jira/evidence updated, and no secrets committed. For critical booking/authorization use cases include integration tests against a real database and concurrent requests; for AI include schema/error/privacy tests, not claims of model quality based on a passing mock. Record current test commands once the actual application scaffold exists.

## 8. Open decisions and risks

1. Confirm functional-group list, PA deadlines, team capacity and each proposed owner/reviewer against live Jira; this plan does not assert assignments are accepted.
2. Confirm backend/deployment versions, Supabase and AI quotas/costs, and whether real provider access is available. Historical $0 and latency claims are assumptions, not guarantees.
3. Decide cancellation cutoff, mentor approval/verification, session note retention and admin permissions before implementing those transitions.
4. Agree whether notes need real-time concurrent editing for the demo; if yes, choose a synchronization design and test two clients and reconnects. Whiteboard remains stretch.
5. Confirm how minors and user-provided study materials are handled, including consent, retention and provider data sharing, before accepting real user data.
6. Reconcile older PA artifacts and Jira as explicit follow-up work; do not silently rewrite historical submission evidence. Performance targets require a defined workload and measurement, not unverified promises.

## 9. Three-round review outcome

The [iteration review](master-plan/iteration-review.md) records the three additional expand/research/revise/narrow passes. Final scope retains diagnostic intake, quizzes, Koban, resources and admin moderation; deliver them in waves after the first discovery/booking slice. Learner-only mentor reviews are canonical. The review adds cross-mentor learner collision checks, expiry-after-lock tests, AI artifact versioning and restart recovery, explicit final-group owners, and C01–C08 tasks. No implementation or runtime validation is claimed by this planning review.
