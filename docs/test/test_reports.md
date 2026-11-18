# Test Execution Report
Performed: Duc Van, Dat Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex
## Sprint 1 (PA1) - Baseline Verification
Performed: Duc Van, Dat Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

**Course:** CSC13002 - Introduction to Software Engineering (24C04)
**Author:** Duc Van, Dat Nguyen
**Review:** Hao Lam
**Edit:** Tri Le, Duc Nguyen
**Version:** 1.0
**Date:** 2026-10-16


## 1. Executive summary
Performed: Duc Van, Dat Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

This report records test execution for Mentora: authentication, tutor discovery, admin verification, session booking, mentor homework and deadlines, reminders, schedule management, materials and workspace, reviews, and AI guardrails.

- **Build / commit tested:** TBD
- **Environment:** TBD
- **Execution period:** TBD
- **Overall result:** Not yet assessed
- **Release recommendation:** Pending execution results and exit-criteria review

## 2. Scope tested
Performed: Duc Van, Dat Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

| Area | Included checks | Execution status |
|---|---|---|
| Authentication | Registration, university-email rule, login, logout, protected routes, roles | TBD |
| Tutor discovery | Course search, filters, profiles, hiding unverified tutors | TBD |
| Admin | Tutor verification, catalogue, reports and bans | TBD |
| Session booking | Slots, booking, atomic lock, cancel, reschedule | TBD |
| Homework and deadlines | Create, submit, edit, delete, feedback, privacy | TBD |
| Reminders | Deadline and session reminders, no duplicates, no stale reminders | TBD |
| Schedule | Sessions, deadlines, study blocks, conflicts, time zones | TBD |
| Materials and workspace | Upload, access control, shared notepad | TBD |
| Reviews | Rating rules, average, moderation | TBD |
| AI guardrails | Socratic guidance, no solving, grounded output, injection, privacy, fallback | TBD |

## 3. Test execution summary
Performed: Duc Van, Dat Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Fill this table from the actual statuses in `test_cases.md`.

| Metric | Count |
|---|---:|
| Total test cases in current suite | 82 |
| Passed | TBD |
| Failed | TBD |
| Blocked | TBD |
| Not Run | TBD |
| Execution coverage (%) | TBD |
| Pass rate among executed cases (%) | TBD |
| Open Critical defects | TBD |
| Open High defects | TBD |
| Open Medium defects | TBD |
| Open Low defects | TBD |

**Calculation rules**

- `Execution coverage (%) = (Passed + Failed) / Total test cases × 100`
- `Pass rate among executed cases (%) = Passed / (Passed + Failed) × 100`
- Blocked and Not Run cases are not counted as executed.
- If no cases have been executed, pass rate is **N/A**, not 0%.
- Reconcile the total against the latest `test_cases.md` if cases are added or removed.

### 3.1 Results by area
Performed: Duc Van, Dat Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

| Test area | Total cases | Pass | Fail | Blocked | Not Run | Notes |
|---|---:|---:|---:|---:|---:|---|
| Authentication (AUTH) | 10 | TBD | TBD | TBD | TBD | TBD |
| Tutor discovery (DISC) | 9 | TBD | TBD | TBD | TBD | TBD |
| Admin (ADM) | 5 | TBD | TBD | TBD | TBD | TBD |
| Session booking (BOOK) | 10 | TBD | TBD | TBD | TBD | TBD |
| Homework and deadlines (HW) | 10 | TBD | TBD | TBD | TBD | TBD |
| Reminders (REM) | 8 | TBD | TBD | TBD | TBD | TBD |
| Schedule (SCH) | 7 | TBD | TBD | TBD | TBD | TBD |
| Materials and workspace (MAT) | 5 | TBD | TBD | TBD | TBD | TBD |
| Reviews (REV) | 5 | TBD | TBD | TBD | TBD | TBD |
| AI guardrails (AI) | 13 | TBD | TBD | TBD | TBD | TBD |
| **Total** | **82** | **TBD** | **TBD** | **TBD** | **TBD** | |

## 4. Execution workflow
Performed: Duc Van, Dat Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

```mermaid
flowchart TD
    A[Select test cases] --> B[Record build, environment, and tester]
    B --> C[Execute test and capture evidence]
    C --> D{Actual result matches expected?}
    D -- Yes --> E[Mark Pass]
    D -- No --> F[Mark Fail and create defect]
    D -- Cannot execute --> G[Mark Blocked and state reason]
    F --> H[Fix and retest]
    H --> I[Update defect and test status]
    E --> J[Reconcile metrics]
    G --> J
    I --> J
    J --> K[Review exit criteria and recommend release status]
```

## 5. Failed tests and defect log
Performed: Duc Van, Dat Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Add one row for every failed test. Link the issue tracker item or evidence where available.

| Defect ID | Test case ID | Summary | Severity | Priority | Assignee | Status | Evidence / issue link |
|---|---|---|---|---|---|---|---|
| TBD | TBD | TBD | TBD | TBD | TBD | Open | TBD |

### 5.1 Defect status definitions
Performed: Duc Van, Dat Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

- **Open:** Reported and not yet fixed.
- **In Progress:** A developer is investigating or implementing a fix.
- **Fixed — Awaiting Retest:** Fix is available but not yet verified.
- **Closed:** Retest confirms the defect is resolved.
- **Reopened:** The defect still occurs after a claimed fix.

## 6. Blocked and unexecuted tests
Performed: Duc Van, Dat Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

| Test case ID | Status | Reason | Owner | Next action / target date |
|---|---|---|---|---|
| TBD | Blocked / Not Run | TBD | TBD | TBD |

Do not silently omit blocked or unexecuted cases. State whether the blocker is environmental, data-related, implementation-related, or an unresolved requirement (see the open decisions in the test plan, section 6.1).

## 7. Retest and regression results
Performed: Duc Van, Dat Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

| Original defect ID | Related test case(s) | Build retested | Result | Tester | Date | Notes |
|---|---|---|---|---|---|---|
| TBD | TBD | TBD | TBD | TBD | TBD | TBD |

After a fix, retest the failed case and run related regression cases. For example, a slot-locking fix should trigger BOOK-003 to BOOK-008 and SCH-005; a deadline-edit fix should trigger HW-007 and REM-004.

## 8. Findings and risks
Performed: Duc Van, Dat Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Document only findings supported by test evidence.

### 8.1 Confirmed findings
Performed: Duc Van, Dat Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

- TBD — add observed behavior, test case ID, and evidence.

### 8.2 Remaining risks
Performed: Duc Van, Dat Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

- TBD — state the risk, impact, mitigation, and owner.
- If an open decision (late submission rule, reminder lead time, etc.) is still unresolved, record it as a requirements risk rather than a confirmed defect.
- AI output may vary. Assess whether answers leak, content is grounded, and safety holds, rather than requiring identical wording.

## 9. Exit-criteria review
Performed: Duc Van, Dat Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

| Exit criterion | Evidence required | Status |
|---|---|---|
| All P1 cases executed or explicitly dispositioned | Test-case statuses | TBD |
| No unresolved Critical/High blocker in core flows | Defect log and retest evidence | TBD |
| Failed cases have defect records | Linked issue IDs | TBD |
| Fixes have retest outcomes | Retest table | TBD |
| Metrics reconciled against test suite | Summary tables | TBD |
| Known limitations documented | Findings / risks section | TBD |
| Team reviewed the report | Reviewer names and date | TBD |

## 10. Release recommendation
Performed: Duc Van, Dat Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Select one after reviewing the evidence:

- **Go:** Exit criteria are met and remaining risks are accepted.
- **Conditional Go:** No critical blocker remains, but named lower-severity risks or unexecuted cases are accepted with owners and follow-up dates.
- **No-Go:** A critical/high blocker remains, core behavior is unreliable, or evidence is insufficient to support release.

**Recommendation:** Pending test execution.

**Rationale:** TBD — cite test metrics, open defects, and exit-criteria results.

## 11. Sign-off
Performed: Duc Van, Dat Nguyen (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

| Reviewer | Name | Decision | Date / Comments |
|---|---|---|---|
| Test owner | Duc Van | Pending | TBD |
| Test owner | Dat Nguyen | Pending | TBD |
| Team lead | Hao Lam | Pending | TBD |

## Sprint 4 (PA4) - Executable acceptance rehearsal
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

Date: 2026-11-16. Build: local integration revision `707ef6a`, composed of the S4-09/S4-10/S4-19/S4-20/S4-29/S4-30/S4-39 task branches; no PR merged. Environment: PostgreSQL 17 Docker, FastAPI test server, Next.js production build, Chromium.

| Check | Actual result |
| --- | --- |
| Backend pytest | 70 passed, 8 skipped |
| Ruff | passed |
| Frontend lint/build | passed |
| PA3 booking browser | passed |
| Discovery/booking browser | passed |
| Learning browser | passed |
| Resources/review/progress/admin browser | blocked, exit 2 (all routes 404) |

Complete-app acceptance is **No-Go**: FG7 reviews, FG8 progress, FG9 resources/administration and administrator access are missing. Implemented slices are a **Conditional Go** with those limitations explicit. The 8 skips are 7 resource cases (S4-26/S4-27) and 1 administrator guard (S4-05/S4-16). See the 2026-11-18 FG9 update below; this sentence describes the 2026-11-16 revision only.

Full scenario table, blocker owners and exit-criteria review: [`acceptance-report.md`](acceptance-report.md). Evidence: [`evidence/S4-49/`](evidence/S4-49/). Human peer approval remains required.

## Sprint 4 (PA4) - FG9 update (2026-11-18)
Performed: AI agent (documentation update only). Reviewed: human peer review pending. Edited: AI agent.

The 2026-11-16 entry above records that revision only. FG9 course resources, credential review and resource moderation merged into `main` in PR #85 (`1907e80`, 2026-11-17); the current UC-07/UC-10/UC-11 rows are in [`acceptance-matrix.md`](acceptance-matrix.md). A fresh pytest/browser run is still pending because the Docker PostgreSQL instance was not running during this update, so the earlier 70-pass/8-skip count is not a result for the merged revision. Local-disk resource storage remains a non-production limitation, and catalogue deletion is not offered. FG7 and FG8 are outside this FG9 note.
