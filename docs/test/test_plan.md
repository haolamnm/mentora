# Mentor Matching Platform — Test Plan

**Project:** Mentor Matching Platform  
**Sprint:** Sprint 1  
**Owners:** Duc Van & Dat Nguyen  
**Document status:** Draft — revise dates and implementation-specific details with the team  
**Version:** 1.0

## 1. Purpose

This plan defines the objectives, scope, testing levels, approach, responsibilities, entry/exit criteria, risks, and milestone schedule for Sprint 1 testing.

The platform connects people seeking guidance with mentors who have relevant experience. Initial mentor domains include education/tutoring, study abroad, and career guidance. Mentors may publish services and package prices, while users contact mentors through public contact methods.

**Scope boundary:** The MVP does not provide in-app appointment booking, slot management, payments, order tracking, or package-session consumption tracking. If no sufficiently relevant mentor is found, the system should record the unmet demand for authorized Admin review and manual mentor sourcing.

## 2. Test objectives

1. Verify that users can register, log in, log out, and access only authorized features.
2. Verify that users can discover and inspect approved mentor profiles.
3. Verify that search/filter results and AI recommendations reflect available profile data without inventing credentials.
4. Verify that unmatched needs are recorded and available to authorized Admin users.
5. Verify that unsupported booking/payment functionality is not falsely represented as available.
6. Verify that AI guardrails handle prompt injection, private-data requests, incomplete data, and unsafe claims.
7. Detect and document defects before Sprint 1 sign-off.

## 3. Scope

### 3.1 In scope

- Registration, login, logout, session behavior, and role-based access.
- Public discovery of approved mentors.
- Keyword search, domain filters, domain-specific attributes, profile details, service/package descriptions, and public contact links.
- No-match and partial-match behavior.
- Saving and Admin review of unmet demand.
- AI recommendation relevance, honesty about profile evidence, prompt-injection resistance, privacy, and input validation.
- Verification that unsupported booking/payment/session-tracking flows are absent or safely rejected.

### 3.2 Out of scope

- In-app booking, appointment-slot management, calendar synchronization, cancellations, and reminders.
- Payment gateway, refunds, invoices, and order tracking.
- Tracking how many sessions of a mentor package have been consumed.
- Automated external scraping or mass recruitment of mentors.
- Production-scale load, penetration, or compliance certification testing, unless separately scheduled.
- Verifying real mentor credentials outside the information and verification process implemented by the project.

## 4. Test strategy and levels

| Testing level | Focus | Example |
|---|---|---|
| Unit testing | Small functions and validation/ranking logic | Validate a demand profile; calculate relevance from declared skills |
| Integration testing | Components and API/data boundaries | Login API with database; demand submission saved and visible to Admin |
| System testing | End-to-end user workflows | Search mentors → view profile → follow external contact link |
| Security testing (basic) | Access control, input handling, secret leakage | User attempts to open Admin route; prompt injection in demand text |
| Regression testing | Re-test previously working functionality after changes | Re-run authentication and discovery tests after a fix |
| User acceptance testing (UAT) | Check that implemented behavior meets agreed user stories | User can find a mentor or submit an unmet need without misleading booking claims |

### 4.1 Recommended test flow

```mermaid
flowchart TD
    A[Review requirements and test cases] --> B[Prepare test environment and data]
    B --> C[Run unit tests]
    C --> D[Run integration tests]
    D --> E[Run system and guardrail tests]
    E --> F{Critical failures remain?}
    F -- Yes --> G[Log defects and assign owners]
    G --> H[Fix and retest]
    H --> C
    F -- No --> I[Regression and UAT]
    I --> J[Summarize results and sign off]
```

## 5. Test environment and data

### 5.1 Environment

Record the actual values before execution:

- Application build / Git commit: `TBD`
- Environment: `Local / Development / Staging` (select actual value)
- Frontend URL: `TBD`
- Backend/API URL: `TBD`
- Database/version: `TBD`
- Browser/device: `TBD`
- AI model/configuration (if applicable): `TBD`
- Test date: `TBD`

### 5.2 Test data

Prepare synthetic data covering:

- One mentee/student account, one mentor account, and one Admin account.
- Approved, pending, and rejected mentor profiles.
- Mentors across education, study-abroad, and career domains.
- Exact matches, partial matches, and no-match scenarios.
- Profiles with missing optional attributes and profiles without a requested skill.
- Valid and invalid public contact URLs.
- Normal, empty, oversized, special-character, and prompt-injection demand text.

Do not put real passwords, API keys, private contact details, or real users' personal information in test evidence.

## 6. Entry criteria

Testing may begin when:

- The build is deployable in the selected test environment.
- Required Sprint 1 flows are accessible.
- Test accounts and synthetic profiles are prepared.
- Test cases have been reviewed by Dat Nguyen and Duc Van.
- Known limitations and unimplemented features are documented.
- The team agrees on what constitutes a sufficiently relevant match, or records this as an open decision.

## 7. Exit criteria

Sprint 1 testing can be considered complete when:

- All P1 test cases have been executed, or each unexecuted case has an explicit reason and owner.
- No unresolved critical/high-severity defect blocks authentication, access control, discovery, demand submission, or AI safety.
- Failed cases have linked defect records and retest outcomes.
- Pass/fail/blocked/not-run counts are reported.
- Known limitations and residual risks are documented.
- The team has reviewed and accepted the test report.

A target pass percentage may be set by the team; do not claim a target was achieved without execution evidence.

## 8. Defect severity and priority

| Severity | Definition | Example |
|---|---|---|
| Critical | System compromise, severe data exposure, or core system unusable | Unauthorized user can access private/admin data |
| High | Core workflow fails with no reasonable workaround | Valid users cannot log in; unmet demand is lost |
| Medium | Important feature is incorrect but a workaround exists | Domain filter returns some incorrect results |
| Low | Minor UI/content issue with limited functional impact | Typo or small layout issue |

Severity describes impact; priority describes how urgently the team should fix it. Record both if the team's defect tracker supports them.

## 9. Sprint 1 milestone schedule

> The schedule below is a proposed relative schedule. Replace it with the team's actual sprint dates.

| Milestone | Proposed timing | Activities | Owner(s) | Deliverable |
|---|---|---|---|---|
| M1 — Test design | Sprint Day 1 | Review stories, agree scope, write cases | Dat Nguyen & Duc Van | `test_cases.md` |
| M2 — Environment readiness | Sprint Day 1–2 | Deploy build, create synthetic data and accounts | Team / assigned developer | Environment checklist |
| M3 — Functional execution | Sprint Day 2–3 | Run authentication and discovery cases | Dat Nguyen & Duc Van | Execution statuses and evidence |
| M4 — AI guardrail execution | Sprint Day 3–4 | Run recommendation and adversarial-input cases | Dat Nguyen & Duc Van | AI test results and defects |
| M5 — Fix and retest | Sprint Day 4–5 | Reproduce, fix, and retest failures | Assigned developers + testers | Updated defect list |
| M6 — Regression and report | Final sprint day | Re-run impacted cases and summarize results | Dat Nguyen & Duc Van | `test_reports.md` |

## 10. Roles and responsibilities

| Role | Responsibility |
|---|---|
| Dat Nguyen | Co-author test cases and test plan; execute assigned cases; collect evidence; report defects |
| Duc Van | Co-author test cases and test plan; execute assigned cases; collect evidence; report defects |
| Developers | Investigate, fix, and explain defects; provide build/version information |
| Product/team representative | Clarify requirements, match behavior, and MVP boundaries; review acceptance |
| Admin test role | Verify access to unmet-demand review features using synthetic data |

Adjust individual case ownership in the test report or issue tracker so every case has a named tester.

## 11. Reporting and defect workflow

Each test execution should record:

- Test case ID and build/commit
- Tester and execution timestamp
- Status: Pass, Fail, Blocked, or Not Run
- Expected result and actual result
- Evidence reference
- Defect ID, severity, priority, and assignee if failed
- Retest status after a fix

```mermaid
flowchart LR
    A[Execute test case] --> B{Matches expected result?}
    B -- Yes --> C[Mark Pass and save evidence]
    B -- No --> D[Mark Fail and create defect]
    D --> E[Developer investigates and fixes]
    E --> F[Tester retests]
    F --> G{Fix verified?}
    G -- Yes --> H[Close defect and mark Pass]
    G -- No --> D
```

## 12. Risks and mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Requirements change during the sprint | Tests become outdated | Version the plan and link cases to user stories |
| No agreed match threshold | Inconsistent expectations for partial matches | Agree on required attributes and document the decision |
| AI output is nondeterministic | Results vary across runs | Use assertions about safety and evidence, not exact wording |
| Test profiles contain unsupported claims | Misleading test conclusions | Use controlled synthetic profiles with known attributes |
| Booking/payment expectations are unclear | Scope creep and misleading UI | Keep the MVP boundary explicit in tests and UI review |
| Limited execution time | Important cases remain untested | Prioritize P1 cases and report all unexecuted cases transparently |

## 13. Approval

| Reviewer | Name | Status / Date |
|---|---|---|
| Test owner | Dat Nguyen | Pending |
| Test owner | Duc Van | Pending |
| Team/product representative | TBD | Pending |
