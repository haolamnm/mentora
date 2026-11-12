# Subsystems and work packages

Parent: [Master plan](../MASTER_PLAN.md). Proposed owners are starting points for discussion, not confirmed assignments. Create separate Jira issues with one assignee, a different reviewer, dependencies, dates and acceptance criteria before work starts. Check current board and work in progress first.

## F0 Foundation — proposed Hao Lam; review Dat Nguyen

- Agree backend location, runtime, dependency management, environment template, local database and app startup. Write onboarding steps with no secrets.
- Add the minimal app skeleton, health endpoint, migration mechanism, lint/type checks and a smoke test. Document deployment as a later verified step.
- Done when a teammate can start the stack from a clean checkout and run the documented checks. Confirm that mock/seed data are identified.

## F1 Identity and profile — proposed Nguyen Minh Duc; review Hao Lam

- Define sign-in, sign-out, session expiry, profile creation/edit and capabilities for learner and mentor. A single account can hold both capabilities.
- Integrate Supabase Auth, verify server-side identity, protect routes, and create profile data through an idempotent path. Build onboarding and failure states.
- Test unauthenticated, expired, duplicate onboarding, own/other profile and dual-role cases. Done when a fresh user completes onboarding and accesses only authorized data.

## F2 Mentor profile and availability — proposed Nguyen Minh Duc; review Dat Nguyen

- Agree profile fields, subject taxonomy, mentor scope, slot duration and timezone behavior. Create CRUD contracts and constrained schema.
- Build forms and server validation; reject past, inverted and overlapping availability. Specify what happens when editing an already held or booked slot.
- Test boundaries, conflicting submissions and ownership. Done when a mentor publishes a searchable profile and valid future slots without damaging existing bookings.

## F3 Discovery — proposed Tri Le; review Nguyen Minh Duc

- Define search/filter parameters and predictable ordering; expose only active, permitted mentor profiles and availability.
- Build responsive mentor cards, detail, search, empty, loading and error states. Initial matching can use clear filters; do not present an invented AI compatibility score.
- Test no matches, subject filters, pagination/limits if added, and inaccessible profiles. Done when a learner can locate a real mentor and choose a slot.

## F4 Booking — proposed Hao Lam; review Dat Nguyen

- Specify the hold/confirm/cancel contract and state transitions with server time, permissions, retry and expiration. Resolve cancellation policy with the team.
- Implement transactional slot acquisition, ten-minute expiry and booking confirmation; connect the booking UI and study brief. Show countdown as a server-derived aid.
- Test simultaneous holds, boundary expiry, stale release, repeat confirmation, cancellation and timezones. Done when two independent clients cannot book the same slot and both see the authoritative result.

## F5 Session and notes — proposed Nguyen Minh Duc; review Tri Le

- Define eligibility, session lifecycle, note persistence and conflict resolution. Decide whether true concurrent live editing is required; a version check alone is not live collaboration.
- Implement participant-only session access and notes with clear save/conflict/error indicators. If real-time editing is chosen, select a synchronization protocol and verify reconnect and simultaneous edits.
- Test another user being denied, both participants seeing persisted content, save conflicts and session completion. Done when the agreed collaboration level works across two clients.

## F6 Meowtor — proposed Hao Lam; review Tri Le

- Choose a small first output (e.g. structured summary and flashcards) derived from session notes; define output schema, provider settings, prompt boundaries and data minimization.
- Add adapter, timeout and error handling, validate output, record source version and present clear generated-content labeling. Keep a labeled mock only for development.
- Test malformed output, provider failure, timeout, authorization, retry and representative unsuitable requests. Human review remains necessary; prompt rules alone do not establish reliability.

## F7 Reviews and resources — proposed Dat Nguyen; review Duc Van

- Define eligibility, editable/deletable behavior, ownership and resource permissions. Deliver reviews first; defer uploads if resource policy or storage is unresolved.
- Enforce one review per eligible author/booking and render an honest empty state. If uploads are included, limit file types and size and authorize downloads.
- Test nonparticipants, duplicate review, incomplete session and resource access. Done when the agreed review loop is demonstrable without seeded shortcuts.

## F8 UI system — proposed Tri Le; review Duc Van

- Inventory six prototype routes and all interactive controls. Agree tokens and reusable buttons, inputs, cards, dialogs, status feedback and navigation; document component examples.
- Implement common loading, empty, error, success and disabled states; responsive layouts and keyboard/focus behavior. Integrate with F1–F7 rather than duplicating business rules.
- Walk through each flow on narrow and desktop screens, keyboard and screen reader as available. Record findings and fixes; do not claim accessibility conformance solely from a tool score.

## F9 QA and assignment evidence — proposed Duc Van; review Hao Lam

- Build a requirements → use case → feature → test → evidence traceability table. Maintain test cases, execution results and reproducible bugs with owners.
- Coordinate sprint meeting minutes, full Jira evidence, AI usage logs, change records, diagrams, demos and submission packaging with task owners.
- Verify all PA requirements against their original brief. Collect actual evidence; a plan or meeting statement is not proof that a build or submission exists.

For issue-level ownership and handoffs, use [team execution](team-execution.md). For researched failure modes and mitigations, see [risks and solutions](risks-and-solutions.md).

## Integration sequence

Agree F0/F1/F2 data and API contracts first. F3 and F4 can proceed in parallel after F2 contracts, while F8 develops shared UI primitives. Integrate onboarding → profile/slot → search → hold/confirm as the first vertical slice. Then add session/notes, AI and review. F9 follows every slice, not only the final week. Each owner should split the package into spec, implementation, integration and verification issues small enough for review, and surface blocked decisions immediately.
