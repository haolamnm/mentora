# Test Execution Report
Performed: Van Phu Duc, Nguyen Pham Tuan Dat | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

## Sprint 1 (PA1) - Baseline Verification
Performed: Van Phu Duc, Nguyen Pham Tuan Dat | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

**Course:** CSC13002 - Introduction to Software Engineering (24C04)
**Author:** Duc Van, Dat Nguyen
**Review:** Hao Lam
**Edit:** Tri Le, Duc Nguyen
**Version:** 1.0
**Date:** 2026-10-16


## 1. Executive summary
Performed: Van Phu Duc, Nguyen Pham Tuan Dat | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

This report records test execution for Mentora: authentication, tutor discovery, admin verification, session booking, mentor homework and deadlines, reminders, schedule management, materials and workspace, reviews, and AI guardrails.

- **Build / commit tested:** none. The 82 manual cases in `test_cases.md` were written in PA1, before the implementation, and none has been executed yet.
- **Environment:** planned in `test_plan.md` §5.1.
- **Execution period:** manual execution is scheduled for Sprint 5 (PA5 section A, `project_plan.md` §5).
- **Overall result:** not assessed, because 0 of 82 manual cases have run. The automated acceptance runs of Sprint 4 are reported in the sections below and in `acceptance-report.md`.
- **Release recommendation:** none for the manual suite until it runs.

## 2. Scope tested
Performed: Van Phu Duc, Nguyen Pham Tuan Dat | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

| Area | Included checks | Execution status |
|---|---|---|
| Authentication | Registration, university-email rule, login, logout, protected routes, roles | Not run. Implemented as Google sign-in; the registration, password and university-email cases do not match the product (any Google account, no passwords) |
| Tutor discovery | Course search, filters, profiles, hiding unverified tutors | Not run. Implemented (`/discover`, `/mentors/[id]`) |
| Admin | Tutor verification, catalogue, reports and bans | Not run. Credential verification and resource moderation are implemented; bans are not |
| Session booking | Slots, booking, atomic lock, cancel, reschedule | Not run. Implemented except rescheduling |
| Homework and deadlines | Create, submit, edit, delete, feedback, privacy | Not run. No homework feature exists |
| Reminders | Deadline and session reminders, no duplicates, no stale reminders | Not run. Reminders are not implemented |
| Schedule | Sessions, deadlines, study blocks, conflicts, time zones | Not run. Only the open-time week grid exists; study blocks are not implemented |
| Materials and workspace | Upload, access control, shared notepad | Not run. Implemented (`/resources`, `/study-room`) |
| Reviews | Rating rules, average, moderation | Not run. Implemented (one review per attended session) |
| AI guardrails | Socratic guidance, no solving, grounded output, injection, privacy, fallback | Not run. Server-side refusal rules, consent and quota are implemented |

## 3. Test execution summary
Performed: Van Phu Duc, Nguyen Pham Tuan Dat | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

These figures are the statuses in `test_cases.md` on 2026-11-28.

| Metric | Count |
|---|---:|
| Total test cases in current suite | 82 |
| Passed | 0 |
| Failed | 0 |
| Blocked | 0 |
| Not Run | 82 |
| Execution coverage (%) | 0 |
| Pass rate among executed cases (%) | N/A (no case executed) |
| Open Critical defects | 0 from this suite |
| Open High defects | 0 from this suite |
| Open Medium defects | 0 from this suite |
| Open Low defects | 0 from this suite |

**Calculation rules**

- `Execution coverage (%) = (Passed + Failed) / Total test cases × 100`
- `Pass rate among executed cases (%) = Passed / (Passed + Failed) × 100`
- Blocked and Not Run cases are not counted as executed.
- If no cases have been executed, pass rate is **N/A**, not 0%.
- Reconcile the total against the latest `test_cases.md` if cases are added or removed.

### 3.1 Results by area
Performed: Van Phu Duc, Nguyen Pham Tuan Dat | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

| Test area | Total cases | Pass | Fail | Blocked | Not Run | Notes |
|---|---:|---:|---:|---:|---:|---|
| Authentication (AUTH) | 10 | 0 | 0 | 0 | 10 | Not executed |
| Tutor discovery (DISC) | 9 | 0 | 0 | 0 | 9 | Not executed |
| Admin (ADM) | 5 | 0 | 0 | 0 | 5 | Not executed |
| Session booking (BOOK) | 10 | 0 | 0 | 0 | 10 | Not executed |
| Homework and deadlines (HW) | 10 | 0 | 0 | 0 | 10 | Not executed |
| Reminders (REM) | 8 | 0 | 0 | 0 | 8 | Not executed |
| Schedule (SCH) | 7 | 0 | 0 | 0 | 7 | Not executed |
| Materials and workspace (MAT) | 5 | 0 | 0 | 0 | 5 | Not executed |
| Reviews (REV) | 5 | 0 | 0 | 0 | 5 | Not executed |
| AI guardrails (AI) | 13 | 0 | 0 | 0 | 13 | Not executed |
| **Total** | **82** | **0** | **0** | **0** | **82** | |

## 4. Execution workflow
Performed: Van Phu Duc, Nguyen Pham Tuan Dat | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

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
Performed: Van Phu Duc, Nguyen Pham Tuan Dat | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

No manual case has run, so this suite has logged no defects. Defects found by the automated Sprint 4 runs are tracked in Jira as `[BUG]` subtasks: SCRUM-103, SCRUM-104 and SCRUM-109 are fixed and in review; SCRUM-105, SCRUM-106 and SCRUM-108 are open. PA5 adds a row here for every failed manual case.

### 5.1 Defect status definitions
Performed: Van Phu Duc, Nguyen Pham Tuan Dat | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

- **Open:** Reported and not yet fixed.
- **In Progress:** A developer is investigating or implementing a fix.
- **Fixed — Awaiting Retest:** Fix is available but not yet verified.
- **Closed:** Retest confirms the defect is resolved.
- **Reopened:** The defect still occurs after a claimed fix.

## 6. Blocked and unexecuted tests
Performed: Van Phu Duc, Nguyen Pham Tuan Dat | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

| Test case IDs | Status | Reason | Owner | Next action |
|---|---|---|---|---|
| HW-001…HW-010, REM-001…REM-008 | Not Run | Implementation-related: no homework or reminder feature | Van Phu Duc, Nguyen Pham Tuan Dat | Retire, or rewrite for implemented features, in Sprint 5 |
| SCH-001…SCH-007 | Not Run | Implementation-related: only the open-time week grid exists | Van Phu Duc, Nguyen Pham Tuan Dat | Rewrite for the booking week grid in Sprint 5 |
| All other cases (52) | Not Run | Suite written before implementation; routes and data need updating | Van Phu Duc, Nguyen Pham Tuan Dat | Update to current routes and execute in Sprint 5 |

Do not silently omit blocked or unexecuted cases. State whether the blocker is environmental, data-related, implementation-related, or an unresolved requirement (see the open decisions in the test plan, section 6.1).

## 7. Retest and regression results
Performed: Van Phu Duc, Nguyen Pham Tuan Dat | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

No manual retests have run yet. Regression coverage for the fixed Sprint 4 bugs is automated: SCRUM-103 in `backend/tests/` migration tests and SCRUM-109 in the cross-page ranking test (PR #96).

After a fix, retest the failed case and run related regression cases. For example, a slot-locking fix should trigger BOOK-003 to BOOK-008 and SCH-005; a deadline-edit fix should trigger HW-007 and REM-004.

## 8. Findings and risks
Performed: Van Phu Duc, Nguyen Pham Tuan Dat | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

Document only findings supported by test evidence.

### 8.1 Confirmed findings
Performed: Van Phu Duc, Nguyen Pham Tuan Dat | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

- None from the manual suite yet. The automated acceptance findings are in `acceptance-report.md`.

### 8.2 Remaining risks
Performed: Van Phu Duc, Nguyen Pham Tuan Dat | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

- The PA1 suite targets an earlier scope (homework, reminders, a schedule), so 25 of its 82 cases cannot run against the product. Impact: the PA5 requirement of at least 50 cases over 5 use cases is not yet met. Mitigation: rewrite the suite from the implemented use cases in Sprint 5. Owners: Van Phu Duc, Nguyen Pham Tuan Dat.
- If an open decision (late submission rule, reminder lead time, etc.) is still unresolved, record it as a requirements risk rather than a confirmed defect.
- AI output may vary. Assess whether answers leak, content is grounded, and safety holds, rather than requiring identical wording.

## 9. Exit-criteria review
Performed: Van Phu Duc, Nguyen Pham Tuan Dat | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

| Exit criterion | Evidence required | Status |
|---|---|---|
| All P1 cases executed or explicitly dispositioned | Test-case statuses | Not met: no case executed |
| No unresolved Critical/High blocker in core flows | Defect log and retest evidence | Not assessed for the manual suite |
| Failed cases have defect records | Linked issue IDs | Not applicable yet: no failures recorded |
| Fixes have retest outcomes | Retest table | Not applicable yet |
| Metrics reconciled against test suite | Summary tables | Met: 82 cases, all Not Run |
| Known limitations documented | Findings / risks section | Met: §6 and §8.2 |
| Team reviewed the report | Reviewer names and date | Recorded by the reviewer named in the attribution line |

## 10. Release recommendation
Performed: Van Phu Duc, Nguyen Pham Tuan Dat | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

Select one after reviewing the evidence:

- **Go:** Exit criteria are met and remaining risks are accepted.
- **Conditional Go:** No critical blocker remains, but named lower-severity risks or unexecuted cases are accepted with owners and follow-up dates.
- **No-Go:** A critical/high blocker remains, core behavior is unreliable, or evidence is insufficient to support release.

**Recommendation:** No-Go for the manual suite, because it has not run.

**Rationale:** 0 of 82 cases executed, and 25 cases target features the product does not have.

## 11. Sign-off
Performed: Van Phu Duc, Nguyen Pham Tuan Dat | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

Sign-off rows are added when the suite runs in Sprint 5. Each row then names the tester, the reviewer and the date.

## Sprint 4 (PA4) - Executable acceptance rehearsal
Performed: Van Phu Duc (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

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
Performed: Van Phu Duc (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

The 2026-11-16 entry above records that revision only. FG9 course resources, credential review and resource moderation merged into `main` in PR #85 (`1907e80`, 2026-11-17); the current UC-07/UC-10/UC-11 rows are in [`acceptance-matrix.md`](acceptance-matrix.md). A fresh pytest/browser run is still pending because the Docker PostgreSQL instance was not running during this update, so the earlier 70-pass/8-skip count is not a result for the merged revision. Local-disk resource storage remains a non-production limitation, and catalogue deletion is not offered. FG7 and FG8 are outside this FG9 note.
