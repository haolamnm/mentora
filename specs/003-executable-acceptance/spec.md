# Feature specification: executable complete-app acceptance
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

Created 2026-11-16. Sprint 4 acceptance lane: S4-09, S4-10, S4-19, S4-20, S4-29, S4-30, S4-39, S4-49. This specification does not claim that unimplemented teammate features are complete.

## Purpose
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

Provide one executable evidence trail from the nine vision functional groups and eleven use cases to named acceptance scenarios, automated tests, fixtures and recorded results. Separate PA3 booking that works today from connected PA4 slices, local prototypes and missing implementation.

## Stories and acceptance
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

- Every UC-01 to UC-11 has named main and alternative acceptance scenarios with an owner, test seam and evidence path.
- Four fixtures are explicit: learner A, learner B/outsider, mentor and administrator. An unavailable administrator fixture is reported as blocked, not simulated as working.
- Authentication and PA3 booking regressions are repeatable: expired sessions, role and owner denial, hold/confirm/cancel persistence, overlapping availability and simultaneous holds through independent database connections.
- A real browser performs onboarding/sign-in, mentor discovery, hold and confirmation with two accounts; the booking survives reload and the second learner cannot take the slot.
- Workspace and admin boundaries return intended 401/403/404/409 without changing stored data. Cancellation revokes workspace access; stale saves preserve the latest version.
- Notes and completion survive consent denial, hostile input, malformed provider output, timeout, stale source version and retry. No unauthorized content reaches the provider and successful assets link to the saved source version.
- Resource upload/download/removal validates ownership, file type, size, missing content and path traversal; failed uploads leave no usable orphan.
- Browser journeys for resources, reviews, progress, credential review and moderation use distinct real accounts and persisted database state.
- The final rehearsal reports every UC as evidenced, failed or blocked. No critical unresolved defect is accepted as complete, and human peer approval remains mandatory.

## Status truth at specification time
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

| Area | Current truth on 2026-11-16 |
| --- | --- |
| FG1 Authentication | Synthetic demo sessions and server-side role/ownership checks; Google OAuth/onboarding not delivered |
| FG2 Discovery | Stored-profile search/ranking API and `/learn` UI connected; profile editing screens remain prototype |
| FG3 Booking | PA3 hold/confirm/cancel/ICS slice working; rescheduling and external calendar sync remain extensions |
| FG4 Workspace | Participant-only versioned notes, whiteboard snapshots and completion connected; live co-editing not delivered |
| FG5 AI assistance | Deterministic test adapter and safety boundaries; live provider success unverified |
| FG6 Revision assets | Source-linked generation, retry and persistence connected with deterministic adapter |
| FG7 Reviews | Not implemented |
| FG8 Progress | Not implemented |
| FG9 Resources/admin | Resource upload/moderation and administrator credential decisions not implemented in current source |

TA feedback: no TA review record was found in the repository on 2026-11-16. This remains an explicit gap, not an inferred pass.

## Constraints
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

- Preserve the PA3 booking baseline and its tests.
- Use the guarded disposable PostgreSQL databases; never the demo database.
- Fake only the external AI provider. Authentication, HTTP, service, repository and RLS behaviour run as real code.
- Do not implement another owner's feature to turn a blocked test green.
- Do not commit credentials, real personal data, provider output or invented meeting/test records.
- Prototype screens and deterministic provider output are labeled as such. They do not establish real integration or real inference.
