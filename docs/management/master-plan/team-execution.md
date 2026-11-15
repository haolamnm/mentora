# Team execution and assignment map

**Superseded allocation — 15 November 2026:** The team has locked the [five-day complete-app Sprint 4 plan](../sprint4/README.md). Its 50 assigned atomic Jira tasks and daily acceptance targets replace the proposed A/B allocation below. Preserve this earlier plan as decision history. Dat owns database/integrity work; Van Phu Duc owns executable acceptance; Docker support is Hao alone.

Parent: [Master plan](../MASTER_PLAN.md). This is a proposed delivery allocation, grounded in the [team contract](../team_contract.md#1-team-roles-and-responsibilities) and [project plan](../project_plan.md). It is not a claim that the people have accepted, that Jira has been updated, or that their current availability is known. The contract identifies five full-stack contributors: Hao Lam (architecture and AI), Tri Le (product, frontend and coordination), Nguyen Minh Duc (use cases and workflows), Dat Nguyen (data, Jira and testing), and Duc Van (planning, risk and quality). All contribute implementation and tests; primary ownership gives each task one accountable owner, not an exclusive silo. Confirm the shorthand names against the team before creating issues.

## Ownership and handoffs

| Person | Primary scope | Handoff and reviewer |
| --- | --- | --- |
| Hao Lam | Client–Server architecture, API and integration contracts, Supabase Auth integration decisions, booking transaction, AI adapter, final integration | Dat reviews persistence and booking tests; Duc reviews API/workflow integration; Tri reviews AI experience |
| Tri Le | Product flow, design system, frontend discovery and booking, sprint coordination, vision | Duc reviews behavior/use cases; Duc Van reviews accessibility and evidence; Hao reviews integration |
| Nguyen Minh Duc | Use-case model and specs, onboarding/profile and session workflows across client/server, end-to-end integration | Tri reviews interaction; Hao reviews auth and session architecture; Dat reviews negative test coverage |
| Dat Nguyen | Data model and migrations, availability/booking database invariants, discovery query, test data, Jira and test execution | Hao reviews transaction and security; Duc Van reviews test evidence |
| Duc Van | Delivery plan and risk, design-system quality/accessibility, feature tests, PA changes/traceability, evidence and packaging coordination | Dat reviews data/tests; Tri reviews UI; Hao reviews delivery/integration |

Leads of cross-cutting scopes review interface decisions; each issue below has one implementer and one different reviewer. Assistants can help, but do not replace the named issue owner. Workload is provisional: if one person is unavailable, move complete tasks with explicit handoff and preserve reviewer independence.

## Ready-to-create backlog: first vertical slice

Create issues before starting. Dates and Jira IDs are deliberately blank until planning. Split further if a task cannot be reviewed within a few days; do not create dozens of speculative issues before priorities are agreed.

| ID | Owner | Reviewer | Task and output | Depends / done when |
| --- | --- | --- | --- | --- |
| A01 | Tri | Duc Van | Reconcile product scope, 10 functional groups and PA3 use cases with staff feedback; list discrepancies | Briefs reviewed; each group mapped to a use case and a demo or explicit decision |
| A02 | Duc Van | Dat | Verify sprint dates, create delivery/evidence checklist and log unknown current status | A01; each PA3 evidence item has owner and source |
| A03 | Hao | Duc | Define client/API/auth boundary, development setup and booking API contract | A01; examples for success, expired, conflict and forbidden agreed |
| A04 | Dat | Hao | Model profiles, subjects, slots and bookings; design migration and concurrency constraints | A03; schema reviewed with transaction scenarios |
| A05 | Hao | Dat | Scaffold API, config, health check, migrations and repeatable local setup | A03; teammate can run smoke check without secrets in repo |
| A06 | Duc | Hao | Integrate Supabase Auth and server identity validation; create onboarding/profile flow | A03/A05; sign-in, expiry and own/other access verified |
| A07 | Tri | Duc Van | Select UI tokens, create shared forms, buttons, feedback and navigation; build onboarding views | A03; responsive, keyboard, loading/error states checked |
| A08 | Dat | Duc | Implement subject/profile/availability schema and safe create/list queries | A04/A05; overlap and ownership checks pass |
| A09 | Duc | Dat | Implement mentor profile and availability use cases and endpoints | A06/A08; mentor cannot edit another mentor's slots |
| A10 | Tri | Duc | Connect mentor profile, slot management and discovery UI to real data | A07/A09; empty, loading, error and mobile states work |
| A11 | Dat | Hao | Implement discovery search/filter query and integration tests | A08/A09; only permitted active profiles returned |
| A12 | Hao | Dat | Implement transactional hold, expiry/reclaim and confirmation; server-authoritative clock | A04/A08; competing transactions have one winner and expiry is safe |
| A13 | Tri | Hao | Connect slot selection, brief, countdown, conflict/expiry and confirmation screens | A10/A12; refresh and retries show authoritative server state |
| A14 | Duc | Dat | Integrate learner → discovery → booking across two accounts; record demo setup | A06/A11/A13; no seeded shortcut masquerades as an implemented step |
| A15 | Dat | Duc Van | Execute authorization, concurrency, expiry, timezone and happy-path cases; record actual results | A12/A14; failed tests link to reproducible bugs |
| A16 | Duc Van | Tri | Complete use-case traceability, accessibility walkthrough and PA3 changes/evidence checklist | A01/A14; gaps are owned and evidence linked |
| A17 | Tri | Hao | Facilitate review and record demonstration and meeting decisions | A14/A15; reviewers see actual working flow |
| A18 | Hao | Duc Van | Integrate docs, verify required artifacts and package after team's review | A16/A17; checklist reflects actual evidence and submission format |

The contract's historical PA3 task list was auth-focused. The user chose discovery and booking as the first slice, so A01/A02 must reconcile that change with the brief, dates and existing Jira; do not silently overwrite the prior submission baseline.

## Next slice: session, study aid and review

| ID | Owner / reviewer | Deliverable and acceptance | Key dependency |
| --- | --- | --- | --- |
| B01 | Duc / Tri | Session use case and lifecycle, participant access, save/conflict behavior; explicit decision on simultaneous editing | Booking confirmed and collaboration decision |
| B02 | Dat / Hao | Session and versioned note migration, participant access tests | B01 |
| B03 | Duc / Hao | Session API and notes integration; two participants, unauthorized access and reconnect tested | B02 |
| B04 | Tri / Duc Van | Study-room UI with save, connection, conflict and completion states | B01/B03 contract |
| B05 | Hao / Tri | Meowtor provider adapter, schema, timeouts, source version and labeled output; avoid sending unnecessary data | Notes and provider access/policy |
| B06 | Dat / Duc Van | AI failure/authorization tests and review schema/eligibility tests; record results | B05 and review policy |
| B07 | Tri / Duc | Post-session UI, generated-content review, retry and eligible review submission | B05/B06 contracts |
| B08 | Duc Van / Dat | PA4 C4/deployment diagrams, change record and test/evidence audit reflecting actual implementation | B03–B07 |

## Person-by-person first actions

- **Hao:** host a 30-minute contract review with Duc and Dat; publish auth/booking request-response examples; implement foundation and booking critical section; agree integration points with Tri. Keep AI adapter small until the first slice works.
- **Tri:** align the user journey and functional groups with the PA brief, then settle UI primitives and build the first flow. Schedule interface checkpoints and collect blockers; involve Duc for use-case review.
- **Duc:** refine actors, preconditions, alternative flows and acceptance cases, then build onboarding and mentor workflow; integrate the complete journey and own the session specification next.
- **Dat:** produce ERD and migration proposal, seed synthetic accounts and slots, implement discovery query, and test booking with simultaneous connections. Maintain accurate Jira and test evidence.
- **Duc Van:** verify submission obligations and risks, establish the test/evidence checklist, review UI accessibility and documentation, then coordinate changes and packaging. Implement meaningful tests alongside the owners.

The next action at sprint planning is to confirm people and capacity, create A01–A05, decide the open policies, and schedule integration before the deadline. No dates or completion claims are invented here.
