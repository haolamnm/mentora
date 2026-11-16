# Sprint 4: five-day complete-app build

Prepared: Codex assisting Hao Lam, 2026-11-15. Human peer review pending. The five-day scope is Hao's current instruction reporting the team's locked decision; it is not evidence of implementation or a course deadline.

Build window: **15–19 November 2026, Asia/Ho_Chi_Minh**. Sprint 4 was already active when checked. Its earlier November 22 end and discovery/booking-only goal are replaced by this five-day plan. Previous issue scopes and sprint configuration are retained in [jira-before.json](jira-before.json). Live assignments and all 134 dependency links were read back and verified in [jira-verified.json](jira-verified.json); see [verification](verification.md).

The [HTML roadmap](../../../deliverables/mentora-roadmap.html) and [50 atomic tasks](plan.json) cover all **nine functional groups and eleven use cases** in the current vision/use-case documents. Jira holds shared progress; the HTML's personal checkmarks never imply Jira completion.

| Day | Integrated outcome | Main functional groups |
| --- | --- | --- |
| Nov 15 | Authentication, mentor profile and stored discovery data | FG1, FG2 |
| Nov 16 | Discovery → existing booking → authorized workspace | FG1–FG4 |
| Nov 17 | Notes/whiteboard, revision assets and resource sharing | FG4–FG6, FG9 |
| Nov 18 | Reviews, progress, credential review and content moderation | FG1, FG7–FG9 |
| Nov 19 | Cross-group fixes, independent acceptance, narrated demo and evidence | All nine groups / eleven cases |

Each person owns two 2–3-hour tasks per day: **25 implementation hours each / 125 total**, plus approximately one hour per person per day for review/integration. This is an estimate; availability has not been independently verified. A slipping dependency requires same-day escalation. Integrate at 20:00 GMT+7 every day; do not defer first integration until Day 5.

| Owner | Main responsibility | Independent reviewer |
| --- | --- | --- |
| Hao Lam | Architecture/patterns, matching/AI, integration; any Docker support | Dat Nguyen |
| Tri Le | Connected product UI and demonstration | Nguyen Minh Duc |
| Nguyen Minh Duc | Authentication, mentor/workspace/resource/review/admin services, use-case specs | Tri Le |
| Dat Nguyen | Database/migrations, discovery/progress repositories, integrity and persistence tests | Van Phu Duc |
| Van Phu Duc | Executable acceptance and negative tests, complete-app rehearsal, evidence package | Hao Lam |

Hao confirmed that **Juanedas is Dat Nguyen's Jira account**. Van Phu Duc uses Jira display name Đức Văn Phú; Nguyen Minh Duc uses Đức Nguyễn Minh. These are distinct owners.

## Course scope and implementation truth

Prepared: Codex assisting Hao Lam. Reviewed: human peer review pending. Edited: Codex.

The [PA4 brief](../../pa4/pa4-2026.md) requires C4 Levels 1–3 and a logical deployment diagram. Keep those as higher-level architecture evidence under Hao. No CI/CD or local setup workstream is assigned to teammates; Docker support is Hao's responsibility. These changes remove infrastructure busywork from this build plan, not the course's stated architecture requirements.

PA3 delivered Booking, so PA4's two *further* functional groups are **Authentication and Discovery**. The team's larger objective includes all remaining groups during these same five days. Do not count Booking again as a new group or confuse the course minimum with complete-app acceptance.

Current source baseline: `backend/mentora/features/booking/`, `backend/migrations/001_baseline.sql`, `backend/tests/`, `frontend/src/app/booking/` and `specs/001-session-booking/` implement the PA3 slice. Hao's learning core is in `backend/mentora/features/learning/`; see [AGENTS.md](../../../AGENTS.md) for layout and workflow. Other screens contain prototypes. Reuse the working booking flow and preserve its tests; migrate existing data without loss.

OAuth, persistent resource storage and real AI provider access are dependencies to verify on Day 1. Plan creation authorizes no provider spending. A deterministic test adapter proves failure handling, not real inference. Notes polling and whiteboard snapshots must be labeled accurately; they do not establish simultaneous co-editing. Required behavior that is still missing remains an open acceptance gap rather than being silently removed from the use cases.

Design patterns must have a purpose and source evidence: Client–Server boundaries, Repository queries, Service Layer transactions, Strategy ranking and Adapter provider integration. Day 4 ties each claimed pattern to actual files and consumers; proposed names alone prove nothing.

## Working a task

Prepared: Codex assisting Hao Lam. Reviewed: human peer review pending. Edited: Codex.

Each Jira subtask includes the goal, output, FG/UC mapping, acceptance, dependencies, due date, estimate, reviewer and agent handoff. Read current repository instructions/source, coordinate shared files, and preserve others' edits. Add/update the relevant Spec Kit specification, plan and tasks, alongside assigned code and meaningful tests. Report exact commands, revision and actual results. Use a feature/fix/docs branch. **Team decision 2026-11-16: self-merge is allowed after an AI two-axis review; `backend` and `frontend` must be green.** The reviewer rotation below remains advisory, and human review is still welcome for risky changes.

Dependencies are explicit Jira **blocks** links as well as stable `S4-XX` references. API/interface examples allow frontend and backend work to proceed in parallel; live integration acceptance waits for the dependencies. Jira tasks remain To Do until their owners perform the work. Failed or unrun checks remain visible.

Regenerate the HTML after editing reviewed task data:

```bash
python3 scripts/build_sprint4_roadmap.py
```

The renderer requires only Python's standard library and produces a self-contained HTML file with no external assets or network dependency. Jira issue keys in `plan.json` are links to the actual created tasks. Plan edits do not automatically mutate Jira.

Day 5 requires one integrated revision, independent acceptance across student/mentor/admin flows, real persistence and authorization checks, a narrated demo, accurate use cases/Changes/C4/patterns, Spec Kit artifacts/tests, Markdown/PDF pairs, authentic process/AI records, Jira screenshots and a Git log. No meeting, review, provider access or submission readiness is fabricated. The exact portal deadline, upload limits, TA feedback and student peer approvals remain to be verified when completing the submission.
