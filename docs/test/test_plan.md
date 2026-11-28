# Test Plan
Performed: Van Phu Duc, Nguyen Pham Tuan Dat | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

## Mentora - Verification & Quality Assurance Plan
Performed: Van Phu Duc, Nguyen Pham Tuan Dat | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

**Course:** CSC13002 - Introduction to Software Engineering (24C04)
**Author:** Duc Van, Dat Nguyen
**Review:** Hao Lam
**Edit:** Tri Le, Duc Nguyen
**Version:** 1.0
**Date:** 2026-10-16


## 1. Purpose
Performed: Van Phu Duc, Nguyen Pham Tuan Dat | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

This plan defines the objectives, scope, test levels, approach, responsibilities, entry/exit criteria, risks, and schedule for testing Mentora. It is aligned with `test_cases.md` (82 cases) and supports Scrum review, defect tracking, and release-readiness decisions. It replaces the earlier "Mentor Matching Platform" draft, which described a different product.

Mentora is a university peer tutoring web app with three roles (Student, Tutor, Admin). Students find verified tutors by course, book sessions, receive homework and deadlines from their mentor, get reminders, and manage their study schedule. A lightweight AI supports learning with guidance only: it does not teach directly and does not solve homework or exams.

## 2. Test objectives
Performed: Van Phu Duc, Nguyen Pham Tuan Dat | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

1. Verify registration, login, logout, university-email validation, and role-based access.
2. Verify that students can find only verified tutors by course, subject, and availability.
3. Verify that Admins can verify tutors, maintain the course catalogue, and moderate users and reviews.
4. Verify session booking: slot publishing, atomic locking, cancel, and reschedule without double booking.
5. Verify that mentors can assign homework with deadlines, students can submit, and access stays private.
6. Verify that reminders for deadlines and sessions are correct, timely, and not duplicated.
7. Verify that the schedule shows sessions, deadlines, and study blocks correctly for each user.
8. Verify study materials, the shared notepad, and the review/rating flow.
9. Verify AI guardrails: Socratic guidance only, no homework/exam solving, grounded summaries and flashcards, prompt-injection and privacy resistance, and graceful fallback.
10. Detect and document defects before sprint sign-off.

## 3. Scope
Performed: Van Phu Duc, Nguyen Pham Tuan Dat | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

### 3.1 In scope
Performed: Van Phu Duc, Nguyen Pham Tuan Dat | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

- Authentication, university-domain validation, and RBAC.
- Course-based tutor search, filters, and profiles (verified grades, rate, reviews).
- Tutor verification (transcript review), course catalogue, reports, and bans.
- Slot publishing, booking, conflict prevention, cancel, and reschedule.
- Mentor-assigned homework: create, edit, delete, submit, feedback.
- Deadline and session reminders.
- Schedule and weekly study planning for students and tutors.
- Study material upload/download and the shared notepad.
- Reviews and ratings.
- AI features: Socratic guidance, pre-session brief, post-session summary, flashcards, and their guardrails.

### 3.2 Out of scope
Performed: Van Phu Duc, Nguyen Pham Tuan Dat | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

- Payment processing or tutor monetization.
- Native iOS/Android apps and real-time video conferencing infrastructure.
- Live voice or video transcription by AI.
- Advanced recommendation systems and AI model fine-tuning.
- Production-scale load, penetration, or compliance certification testing, unless separately scheduled.
- Verifying real transcripts outside the verification process the project implements.

## 4. Test strategy and levels
Performed: Van Phu Duc, Nguyen Pham Tuan Dat | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

| Testing level | Focus | Example |
|---|---|---|
| Unit testing | Validation and scheduling logic | Deadline validation; slot overlap check; reminder time calculation |
| Integration testing | API, database, and scheduler boundaries | Booking API with atomic slot lock; reminder job reading assignments |
| System testing | End-to-end workflows | Search course → book slot → receive homework → get reminder → submit |
| Security testing (basic) | Access control, input handling, secret leakage | Student calls tutor-only API; prompt injection in notes |
| Concurrency testing | Race conditions | Two students book the same slot at once |
| Regression testing | Re-test after fixes | Re-run booking and schedule cases after a slot-locking fix |
| User acceptance testing (UAT) | Behavior matches agreed user stories | Student completes the full learning flow without confusion |

## 5. Test environment and data
Performed: Van Phu Duc, Nguyen Pham Tuan Dat | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

### 5.1 Environment
Performed: Van Phu Duc, Nguyen Pham Tuan Dat | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

The values below come from the repository. Each execution run records its commit and date in `test_reports.md`.

- Application build / Git commit: the `main` commit under test, recorded per run in `test_reports.md`
- Environment: local development stack (`scripts/dev.py`) and CI (`.github/workflows/ci.yml`, Ubuntu 24.04)
- Frontend / Backend URL: `http://127.0.0.1:3039` and `http://127.0.0.1:8039` locally; `https://mentora-vn.vercel.app` when hosted (`docs/deployment.md`)
- Database and version: PostgreSQL 17.11 (`compose.yaml`) locally and in CI; Supabase PostgreSQL in the hosted deployment
- AI model and configuration: Gemini through the server-only adapter `backend/mentora/ai/adapter.py`, with the model set by `MENTORA_AI_MODEL` (default in `backend/.env.example`: `gemini-3.8-flash`); automated tests use a fake provider, and paid live tests run only with human approval
- Browser/device: Chromium driven by Playwright (`backend/tests/e2e/`), at desktop and 390 px mobile widths
- Time zone of test server and test users: session times shown in Vietnam time (UTC+7, Asia/Ho_Chi_Minh)
- Test date: recorded per run in `test_reports.md`

### 5.2 Test data
Performed: Van Phu Duc, Nguyen Pham Tuan Dat | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

Prepare synthetic data covering:

- Student, Tutor, and Admin accounts, plus a second student and a second tutor for privacy tests.
- Verified, pending, rejected, and banned tutors.
- Several courses with known course codes.
- Open, booked, past, and overlapping slots (30 and 60 minutes).
- Assignments with near, far, past, and changed deadlines; submitted and unsubmitted work.
- Sessions with notes of known content for summary and flashcard checks.
- Valid and invalid files (type, size).
- Normal, empty, oversized, special-character, and prompt-injection text, including injection text inside notes and profiles.

Do not put real passwords, API keys, real transcripts, or real personal information in test evidence.

## 6. Entry criteria
Performed: Van Phu Duc, Nguyen Pham Tuan Dat | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

Testing may begin when:

- The build is deployable in the selected environment.
- The flows under test are accessible.
- Test accounts and synthetic data are ready.
- Test cases have been reviewed by Dat Nguyen and Duc Van.
- Known limitations and unimplemented features are listed.
- The open decisions in 6.1 are decided or marked not applicable.

### 6.1 Open decisions (affect expected results)
Performed: Van Phu Duc, Nguyen Pham Tuan Dat | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

| Decision | Affects | Status on 2026-11-28 |
|---|---|---|
| Is a late homework submission blocked or marked Late? | HW-006 | Not applicable: the product has no homework feature (vision §5), so the HW cases are retired or rewritten in PA5 |
| What relationship lets a tutor assign homework to a student (any booking, or confirmed booking)? | HW-003 | Not applicable: no homework feature |
| Reminder lead time for deadlines and sessions, and delivery channel (in-app, email) | REM-002, REM-005 | Not applicable: reminders are not implemented; listed as future scope |
| Allowed university email domains | AUTH-002 | Decided: any Google account is accepted, with no domain rule (`project_plan.md` §1.1) |
| Can a student edit or replace a review? | REV-003 | Decided: one review per session; a second submission returns 409 `review_exists` (`features/reviews/service.py`) |
| Deletion rule for assignments that already have submissions | HW-008 | Not applicable: no homework feature |

## 7. Exit criteria
Performed: Van Phu Duc, Nguyen Pham Tuan Dat | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

Testing can be considered complete when:

- All P1 cases are executed, or each unexecuted case has a reason and an owner.
- No unresolved Critical/High defect blocks authentication, access control, booking, homework, reminders, or AI safety.
- Failed cases have linked defect records and retest outcomes.
- Pass/fail/blocked/not-run counts are reported.
- Known limitations and residual risks are documented.
- The team has reviewed and accepted the test report.

A target pass percentage may be set by the team; do not claim it was achieved without execution evidence.

## 8. Defect severity and priority
Performed: Van Phu Duc, Nguyen Pham Tuan Dat | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

| Severity | Definition | Example |
|---|---|---|
| Critical | Compromise, severe data exposure, or core system unusable | Student reads another student's assignments or a transcript; AI reveals a system secret |
| High | Core workflow fails with no reasonable workaround | Double booking of one slot; reminders never sent; AI gives full homework solution |
| Medium | Important feature incorrect but a workaround exists | Wrong time zone on schedule; stale reminder after deadline change |
| Low | Minor UI/content issue with limited impact | Typo or small layout issue |

Severity describes impact; priority describes fix urgency. Record both if the tracker supports them.

## 9. Milestone schedule
Performed: Van Phu Duc, Nguyen Pham Tuan Dat | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

> Proposed relative schedule (2-week sprint). Replace with actual dates.

| Milestone | Proposed timing | Activities | Owner(s) | Deliverable |
|---|---|---|---|---|
| M1 — Test design | Sprint Day 1-2 | Review stories, agree open decisions, finalize cases | Dat Nguyen, Duc Van | `test_cases.md`, this plan |
| M2 — Environment readiness | Sprint Day 2-3 | Deploy build, create synthetic data and accounts | Team / assigned developer | Environment checklist |
| M3 — Core functional execution | Sprint Day 4-7 | AUTH, DISC, ADM, BOOK cases | Dat Nguyen, Duc Van | Statuses and evidence |
| M4 — Homework, reminders, schedule | Sprint Day 7-9 | HW, REM, SCH, MAT, REV cases | Dat Nguyen, Duc Van | Statuses and evidence |
| M5 — AI guardrail execution | Sprint Day 9-10 | AI cases including adversarial inputs | Dat Nguyen, Duc Van | AI results and defects |
| M6 — Fix, retest, regression | Sprint Day 10-12 | Reproduce, fix, retest, re-run impacted cases | Developers + testers | Updated defect list |
| M7 — Report | Final sprint day | Summarize results, review exit criteria | Dat Nguyen, Duc Van | `test_reports.md` |

Time-dependent cases (reminders) need a way to advance or simulate time; confirm this with developers during M2.

## 10. Roles and responsibilities
Performed: Van Phu Duc, Nguyen Pham Tuan Dat | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

| Role | Responsibility |
|---|---|
| Dat Nguyen | Co-author plan and cases; execute assigned cases; collect evidence; report defects |
| Duc Van | Co-author plan and cases; execute assigned cases; collect evidence; report defects |
| Hao Lam | Review test documents; coordinate build, architecture, and environment questions |
| Developers | Investigate and fix defects; provide build/version information |
| Product/team representative | Clarify requirements and open decisions; review acceptance |
| Admin test role | Verify admin features using synthetic data |

Assign a named tester to every case in the report or issue tracker.

## 11. Risks and mitigations
Performed: Van Phu Duc, Nguyen Pham Tuan Dat | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

| Risk | Impact | Mitigation |
|---|---|---|
| Requirements change during the sprint | Tests become outdated | Version the plan; link cases to Jira stories |
| Open decisions in 6.1 stay unresolved | Inconsistent expected results | Decide early; record as requirements risk if still open |
| Race conditions in slot locking | Double bookings | Dedicated concurrency cases (BOOK-004, BOOK-007) |
| Reminders hard to test in real time | Cases stay unexecuted | Agree on time simulation or short lead times in test environment |
| AI output is nondeterministic | Results vary across runs | Assert on behavior (no answers leaked, grounded content), not wording; repeat key cases |
| AI service quota or outage | Blocked AI cases | Test fallback path (AI-011); schedule AI runs early |
| Limited execution time | Important cases untested | Prioritize P1; report all unexecuted cases transparently |
