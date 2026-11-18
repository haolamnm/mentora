# Software Development Plan
Performed: Van Phu Duc, Nguyen Pham Tuan Dat, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex
## Mentora — PA3 revised project plan
Performed: Van Phu Duc, Nguyen Pham Tuan Dat, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

**Course:** CSC13002, class 24C04 · **Group:** 09
**Source authors:** Van Phu Duc, Nguyen Pham Tuan Dat, Hao Lam and the contributors recorded in Git history
**Version:** 3.0 · **Revision date:** 2026-11-14
**Baseline:** PA2 plan retained in Git; current scope and schedule below supersede its forecasts.
**Review status:** current independent review and human approval are recorded separately; historical review labels are not current approval.

## 1. Objective and scope
Performed: Van Phu Duc, Nguyen Pham Tuan Dat, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Mentora connects learners across secondary school, high school and university with peer mentors. The human mentor teaches and manages availability. The intended product combines discovery, conflict-free booking, private text/whiteboard collaboration, bounded study assistance and revision resources. AI must not solve homework or exams or replace the mentor.

The PA3 implemented increment is **Session Booking & Availability**, centered on UC-03. It uses React/Next.js with Bun, Python FastAPI and PostgreSQL. It includes mentor availability publication, ten-minute learner holds, transactional confirmation, participant-only booking history, cancellation and ICS download. Synthetic demo sessions are a local authentication substitute; Google OAuth, hosted Supabase, Meet generation, external calendar sync and product AI inference are not delivered in this increment.

The broader product scope remains nine functional groups. Native mobile apps, payments, custom video-conferencing infrastructure, enterprise analytics and training a custom foundation model remain out of scope. Authentication is planned production work, not the completed PA3 functional group.

### 1.1 Account and role policy
Performed: Van Phu Duc, Nguyen Pham Tuan Dat, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Learners and mentors may use any valid Google account, personal or school-issued, in the target product. A university email domain is not required: that would exclude the stated school-age audience. Account verification does not itself verify mentor qualifications. Mentor credentials use a separate approval workflow; administrator privileges are assigned explicitly. PA3 uses labeled synthetic accounts and does not claim Google identity verification. Consent, retention and safeguarding rules for minors must be reviewed before any public pilot.

### 1.2 Canonical functional groups and work breakdown
Performed: Van Phu Duc, Nguyen Pham Tuan Dat, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

| Group | Vision section | Scope and principal use cases | Delivery state / next increment |
| --- | --- | --- | --- |
| FG1 Authentication and role access | 5.1 | Google sign-in, learner/mentor onboarding, role checks; admin access and credential permissions (UC-01, UC-06, UC-10, UC-11) | Demo session/role checks only; production authentication planned for PA4 |
| FG2 Mentor discovery and matching | 5.2 | Public profile, subjects, filters, availability and compatibility explanations (UC-02, UC-06) | Prototype; planned PA4 functional group |
| FG3 Booking and availability | 5.3 | Availability, holds, confirm, history, cancellation and calendar export (UC-03) | Implemented local PA3 group; rescheduling, external sync and workspace provisioning remain extensions |
| FG4 Private study workspace | 5.4 | Participant-only notes and whiteboard with explicit save/synchronization behavior (UC-04) | Prototype; future increment |
| FG5 Meowtor study booster | 5.5 | Bounded diagnostic brief, formatting and lifecycle assistance; human teaching boundary | Prototype; future increment |
| FG6 Revision assets | 5.6 | Notes-based summaries, study plan, quizzes and flashcards (UC-05) | Prototype; future increment |
| FG7 Reviews and reputation | 5.7 | Clarity/patience/punctuality ratings, qualitative feedback and reputation (UC-08) | Prototype; reward values require a recorded decision |
| FG8 Progress analytics | 5.8 | Study hours, completed sessions and learning-progress views (UC-09) | Prototype; future increment |
| FG9 Course resources | 5.9 | Authorized upload, tagging, preview, download and moderation (UC-07, UC-11) | Implemented in PA4 (PR #85): `features/resources/*`, `009_resources.sql`, `/resources`, `/admin/resources`; local-disk storage is not production-durable |

Admin verification/moderation are cross-cutting use cases within these nine groups, not a tenth independent group. Diagnostic intake and quiz generation are work packages within FG5/FG6. Documentation, testing and release are delivery work, not additional functional groups. This resolves the older nine-versus-ten count without deleting product capabilities.

## 2. Team responsibilities and workflow
Performed: Van Phu Duc, Nguyen Pham Tuan Dat, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

All members contribute across the stack, following the team contract. Focus areas do not establish who independently wrote or reviewed an artifact.

| Member | Focus / responsibility | Review responsibility |
| --- | --- | --- |
| Hao Lam | Technical coordination, architecture, integration, AI boundaries and acceptance evidence | Verify scope and cross-component behavior |
| Nguyen Minh Duc | Use cases and API/frontend feature integration | Review workflow and error behavior |
| Le Nguyen Anh Tri | UI, prototypes and product-flow integration | Review screens against use-case steps |
| Nguyen Pham Tuan Dat | Database, Jira evidence and testing | Verify persistence, access and contention |
| Van Phu Duc | Plan, risks, reports and packaging | Verify document consistency and release contents |

Each issue needs one implementation owner and a distinct reviewer. Changes use a branch and peer-reviewed PR; source author identity and actual review are recorded separately. The current document reconciliation is on `docs/pa3-plan-vision-reconciliation`. Earlier direct commits are historical evidence, not proof that the contract's PR gate was satisfied. Do not rewrite their history to manufacture compliance.

AI-assisted component author attribution was requested by Hao Lam and is disclosed in the AI usage log. Independent Codex document review is distinct from student peer approval. A human peer must perform and record any approval required by the team contract.

## 3. Schedule baseline and authority
Performed: Van Phu Duc, Nguyen Pham Tuan Dat, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

### 3.1 Date reconciliation
Performed: Van Phu Duc, Nguyen Pham Tuan Dat, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

The course briefs define deliverables; the course portal determines the official cutoff. The user directed submission tonight, **2026-11-14**; this is the current delivery target, not an independently verified portal timestamp. The old plan's 2026-11-27 PA3 forecast is superseded. Do not use the obsolete forecast as the current submission date.

The live Jira sprint remains configured as **PA3 - Use Cases & Auth FG**, active, with dates 2026-11-05 to 2026-11-12 and an Authentication goal. This is an observed stale tracking baseline, not proof of the current delivered scope or official deadline. The read-only snapshot has two To Do and eight In Review issues. Jira has not been edited as part of this document reconciliation. The team must explicitly reconcile its sprint goal and status with the booking increment.

### 3.2 Five-sprint schedule
Performed: Van Phu Duc, Nguyen Pham Tuan Dat, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

| Sprint / assignment | Date basis | Deliverables / scope | Status and next scheduling decision |
| --- | --- | --- | --- |
| Sprint 1 / PA1 | Historical planning window 2026-10-01–2026-10-16 | Proposal, survey, team contract and initial documents | Historical artifacts retained; no new claim of a portal receipt |
| Sprint 2 / PA2 | Historical planning window 2026-10-17–2026-11-06 | Plan, vision, Spec Kit initialization and process reports | Repository acceptance record dated 2026-10-31; planning dates and actual acceptance are different facts |
| Sprint 3 / PA3 | Jira configured 2026-11-05–2026-11-12; current delivery target 2026-11-14 | Revised plan/vision, Changes, 11 use cases and prototypes, one booking group, narrated demo and reports | Booking is locally verified; document/coverage/process gates below remain explicit |
| Sprint 4 / PA4 | Next sprint after PA3 review, planned duration 2–3 weeks; calendar dates require course/team confirmation | C4/deployment views and two further groups: Authentication and Mentor Discovery; integrate them with existing booking | Planning sequence defined; official deadline, capacity and exact dates not yet evidenced |
| Sprint 5 / PA5 | Following sprint, planned duration 2–3 weeks; calendar dates require course/team confirmation | Complete remaining six groups and admin workflows, execute required test campaign, deploy and rehearse final demo | Capacity must be checked before promising all scope; dates follow verified course schedule |

The older PA4/PA5 calendar dates were forecasts and are not repeated as confirmed commitments. At each planning meeting, record the actual course deadline, team availability, scope and a 24–48-hour internal buffer where possible. That buffer cannot be claimed retroactively for the current urgent PA3 delivery.

### 3.3 Build and integration checkpoints
Performed: Van Phu Duc, Nguyen Pham Tuan Dat, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

| Build | Timing / dependency | Acceptance evidence |
| --- | --- | --- |
| B0 — PA2 baseline | Historical baseline | Repository scaffold, constitution and Spec Kit templates |
| B1 — PA3 booking | Implemented and rehearsed on 2026-11-14 | Python API/PostgreSQL/Next.js booking; 17 database tests; browser flow; restart persistence; narrated video |
| B1.1 — PA3 document correction | Before the current final ZIP | Consistent plan/vision/account policy; immediate section attribution; independent review; matching rendered PDFs |
| B2 — PA4 auth/discovery | After course dates, credentials and acceptance contracts are confirmed | Google sign-in and role onboarding plus real mentor search; integration with the existing booking group |
| B3 — PA5 feature completion | After PA4 acceptance and capacity check | Six remaining groups and integrated admin paths; real data/permission checks |
| B4 — final candidate | After defects are resolved and deployment is rehearsed | Required test execution, live smoke results, every-member demo rehearsal and release archive |

There is no second claim that booking will first become complete in PA4. PA4 may extend booking with rescheduling/provider integration, but existing PA3 delivery and the two planned PA4 groups are counted separately.

## 4. Current PA3 backlog and exit criteria
Performed: Van Phu Duc, Nguyen Pham Tuan Dat, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

### 4.1 Verified deliverables and remaining work
Performed: Van Phu Duc, Nguyen Pham Tuan Dat, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Each row has one accountable owner and one assigned human reviewer. These are coordination assignments, not claims that review or independent manual implementation is complete. The due dates are the current user-directed delivery target, not a verified portal cutoff.

| Work package | Owner | Assigned reviewer | Target | Current evidence / remaining action |
| --- | --- | --- | --- | --- |
| Plan and schedule | Van Phu Duc | Hao Lam | 2026-11-14 | Reconciled draft; independent review and human approval separately recorded |
| Vision and account policy | Le Nguyen Anh Tri | Nguyen Minh Duc | 2026-11-14 | Nine groups and open-account rule aligned; verify remaining acceptance questions |
| Use-case model/specifications | Nguyen Minh Duc | Le Nguyen Anh Tri | 2026-11-14 | 11 cases and Mermaid model; detailed prototype coverage still needs repair |
| Prototype coverage | Le Nguyen Anh Tri | Nguyen Minh Duc | 2026-11-14 | 20 prototype/six booking captures; add missing alternatives and three-rating UI |
| Booking integration | Hao Lam | Nguyen Minh Duc | 2026-11-14 | Local UI/API/database behavior verified; record new defects honestly |
| Database and verification | Nguyen Pham Tuan Dat | Van Phu Duc | 2026-11-14 | RLS/constraints, 17 integration cases, browser and restart evidence |
| Demo | Van Phu Duc | Le Nguyen Anh Tri | 2026-11-14 | 1:47 Adam narration and Unlisted URL; human viewing approval separate |
| AI/process/Jira evidence | Nguyen Pham Tuan Dat | Hao Lam | 2026-11-14 | Current screenshot/API/report draft; actual meeting details still required |
| Package and portal delivery | Hao Lam | Van Phu Duc | 2026-11-14 | Rebuild after commits below 20,000,000 bytes; obtain real portal receipt |

### 4.2 Remaining sequence for the current delivery
Performed: Van Phu Duc, Nguyen Pham Tuan Dat, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

1. Finish this plan/vision and attribution correction; check the new source and independent review findings.
2. Obtain actual PA2 TA comments, if available, and map each requested correction. Their absence is not evidence of approval or full feedback compliance.
3. Address the most important prototype coverage gaps. A complete field checklist is not exhaustive UI-flow coverage.
4. Complete real meeting records and peer review using actual participants' evidence; do not backdate minutes.
5. Regenerate affected PDFs, inspect diagrams/pages and rebuild `PA3-Group09.zip` below 20,000,000 bytes.
6. Verify the actual portal cutoff and upload limit; submit and retain its receipt. A valid ZIP is not a submission receipt.

### 4.3 Scrum records and Definition of Done
Performed: Van Phu Duc, Nguyen Pham Tuan Dat, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Sprint Planning records the goal, capacity, selected backlog, owners, dates and decisions. Scrum records actual member updates, blockers and decisions. Sprint Review records the demonstrated increment, feedback, accepted work and remaining defects. Use the separate course WeeklyReports instructions when available. Current meeting dates and attendance are not established by Git or Jira timestamps.

For an implemented increment, require specified behavior, UI/API/database integration, relevant checks, documented defects, setup instructions and a distinct peer review. For the PA3 submission, also require every mandated document, prototype coverage, Changes, AI/process evidence, narrated YouTube link, clean source archive and the actual receipt. Current local booking checks pass; human peer approval, complete process evidence and exhaustive prototype coverage remain open until completed.

## 5. PA4 and PA5 work plan
Performed: Van Phu Duc, Nguyen Pham Tuan Dat, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

### 5.1 PA4 — architecture and two further groups
Performed: Van Phu Duc, Nguyen Pham Tuan Dat, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

- Reconcile current architecture with the actual Next.js/FastAPI/PostgreSQL implementation; draw the required C4/deployment views in Mermaid and include Markdown/PDF.
- Implement Authentication and role onboarding with the open-account policy, credential verification boundaries, suspension handling and authorized routes.
- Implement Mentor Discovery and Matching with stored profiles, course filters, visible verification states and an honest non-AI fallback.
- Integrate both with existing booking; test separate accounts, invalid states and provider failures. Do not label local demo selection as Google OAuth.
- Follow the PA4 Spec Kit/test-review/demo requirements in its own brief. Record current AI usage, actual meetings, Jira and changes.

### 5.2 PA5 — completion and final quality campaign
Performed: Van Phu Duc, Nguyen Pham Tuan Dat, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Complete FG4–FG9 and the cross-cutting admin paths, using the prior prototypes as design input rather than backend proof. Decide collaboration semantics, reward values, storage/provider policies and retention before dependent work. If capacity does not fit, record the risk and obtain an explicit scope/schedule decision rather than silently deleting requirements.

Execute the PA5 brief's required test campaign: at least five use cases and ten cases per selected use case, actual execution records and reproducible bugs. Rehearse the required final demo with every member, verify deployment from a clean setup, prepare the reflection and package the complete source and documents. Exact dates are assigned after the actual course schedule and team capacity are checked.

## 6. Deliverables and dependencies
Performed: Van Phu Duc, Nguyen Pham Tuan Dat, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

| Assignment | Required delivery | Acceptance / recipient |
| --- | --- | --- |
| PA1/PA2 | Historical document sets and Spec Kit baseline | Retained as evidence; prior labels do not prove new acceptance |
| PA3 | Revised plan/vision and one Changes file; use-case model/specs/prototypes; one implemented group with source/Spec Kit artifacts/narrated YouTube demo; AI/weekly/Jira evidence; Markdown/PDF and Git log | TA/portal requirements; current delivery target 2026-11-14, exact cutoff to verify |
| PA4 | Architecture/deployment views, revised cases/Changes, two further functional groups, required reviewed tests and demo/process evidence | Exact PA4 brief and verified deadline |
| PA5 | Completed scope, executed test/bug records, deployment, final demo/reflection and full package | Exact PA5 brief and verified deadline |

The local setup needs Bun, uv/Python, Docker and unused loopback ports 3039, 8039 and 55439. Versions are pinned in the frontend package/Bun lock and backend pyproject/uv lock. Product hosting, Google OAuth, storage and inference depend on actual credentials, service access and reviewed quotas. No historical free-tier capacity or price is a current guarantee. ElevenLabs is a demo-production tool and is not the product's study-assistant implementation.

## 7. Assumptions and risk management
Performed: Van Phu Duc, Nguyen Pham Tuan Dat, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

### 7.1 Assumptions to verify
Performed: Van Phu Duc, Nguyen Pham Tuan Dat, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

| Assumption | Current evidence / verification | Owner focus |
| --- | --- | --- |
| Official deadlines and portal limit | User's tonight target and local 20-MB packaging guard; verify portal before upload | Hao Lam |
| Team availability and reviews | Contract provides cadence; actual availability/review records still needed | Whole team |
| Production provider access and cost | Local rehearsal verified; hosting/OAuth/storage/inference access and quotas not yet verified | Hao Lam, Dat Nguyen |
| TA feedback available | Not supplied in this session; obtain actual comments and map changes | Document owners |
| Scope and Jira remain aligned | Snapshot proves stale Authentication goal; explicit team reconciliation needed | Team coordinator |
| AI use is permitted under course rules | Usage is declared; check the actual separate guidelines before release | Van Phu Duc |

### 7.2 Risk register
Performed: Van Phu Duc, Nguyen Pham Tuan Dat, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Likelihood/impact are qualitative planning judgments, not measured probabilities. Review them at planning and when a trigger occurs. Each active response needs an issue owner and reviewer.

| Risk | Likelihood / impact | Trigger | Response / owner focus |
| --- | --- | --- | --- |
| Deadline or size failure | High / high | Portal differs from assumed target or ZIP rejected | Verify portal; keep validated package and receipt / Hao Lam |
| Incomplete alternate-flow evidence | High / high | Specified flow has no matching UI state | Maintain step-to-screen coverage; prioritize distinct errors / Tri Le, Duc Nguyen |
| Missing process or feedback evidence | High / high | No actual minutes, TA comments or peer review | Obtain authentic records; disclose missing evidence / Duc Van, Dat Nguyen |
| Scope/count/calendar drift | High / high | Documents/Jira disagree with delivered group | Use nine-group baseline and current schedule; record decision / Hao Lam |
| Booking correctness defect | Low / high after local checks | Two winners, private record exposed or lost persistence | Stop release, reproduce at database/API level and retest / Duc Nguyen, Dat Nguyen |
| Authentication/permission integration | Medium / high | Provider or account role differs from prototype | Verify real OAuth/role boundaries before PA4 acceptance / Hao Lam |
| Collaboration complexity | Medium / high | Lost notes or undefined concurrent updates | Decide save/conflict protocol and run two-account tests / Duc Nguyen |
| AI privacy/academic integrity | Medium / high | Sensitive input or homework answer produced | Review provider/data policy, guardrails and output failures / Hao Lam |
| Cost/quota/storage failure | Medium / high | Unverified quota, billable use or rejected request | Monitor actual limits; use bounded/local fallback; no new spending without authorization / Dat Nguyen |
| Final scope exceeds capacity | High / high | Required group misses acceptance checkpoint | Re-plan with team and reserve integration time; do not conceal omissions / Whole team |

## 8. Provenance and unresolved external evidence
Performed: Van Phu Duc, Nguyen Pham Tuan Dat, Hao Lam (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

This revision replaces contradictory current forecasts and scope statements; Git preserves the PA2 version. It does not change the signed team contract or assert that Jira has been edited. Current plan implementation decisions were authorized by Hao Lam in this work session; independent review is recorded when performed. Actual student peer approval, original TA feedback, complete meeting evidence and portal confirmation remain separate facts requiring their own records.
