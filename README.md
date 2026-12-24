# Mentora
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

**Match Minds. Make Progress.**

Connecting students in grades 10-12 and at university with peer mentors by subject or course. Search mentors, book sessions, share notes, and practice with an AI study assistant.

Course project for Introduction to Software Engineering (`CSC13002`, class `24C04`), Faculty of Information Technology, VNU-HCM University of Science.

## Current product (PA5)
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

All nine functional groups now run end to end: a Next.js client (`frontend/`) calls a FastAPI server (`backend/`), which stores data in PostgreSQL with row-level security.

| FG | What works | Route |
| --- | --- | --- |
| FG1 Authentication | Google sign-in through Supabase Auth, onboarding with a learner or mentor role, sign-out, admin role, account suspension | `/login`, `/onboarding`, `/admin/accounts` |
| FG2 Discovery | Need-first mentor search with explainable matching, stored mentor profiles and track record, connect-before-book, study feed | `/discover`, `/mentors/[id]`, `/connections`, `/feed` |
| FG3 Booking | Mentor availability, ten-minute holds, confirmation, cancellation, history, calendar file | `/booking` |
| FG4 Workspace | Shared notes and whiteboard with saved versions, conflict recovery, focus room with live presence | `/study-room` |
| FG5 Meowtor | Structured session brief before the session; Gemini runs server-side only | `/study-room` |
| FG6 Revision | Consented AI summary, quiz and flashcards generated from the session notes | `/post-session` |
| FG7 Reviews | Three ratings and written feedback after a completed session, mentor reputation | `/reviews` |
| FG8 Progress | All-time study hours, completed sessions and session history | `/progress` |
| FG9 Resources | Course resource upload, preview, download, reporting and admin moderation | `/resources`, `/admin/resources` |

The two functional groups graded in PA4 are **FG1 Authentication** (`specs/003-auth-identity/`) and **FG2 Discovery** (`specs/009-connected-discovery-auth-ui/`, `specs/004-mentor-profile/`, `specs/008-mentor-connections/`). The architecture is described in [software_architecture_document.md](docs/analysis-and-design/software_architecture_document.md), and the changes since PA4 are listed in [Changes.md](Changes.md).

PA5 adds a system-test campaign of 130 cases over 16 use cases and twelve non-functional tests: [test plan](docs/test/test_plan.md), [test cases](docs/test/test_cases.md), [results and bug reports](docs/test/test_reports.md).

Run it locally on Windows, macOS or Linux:

```bash
uv run --project backend python scripts/setup.py            # dependencies and local PostgreSQL
uv run --project backend python scripts/dev.py              # API on :8039, web on :3039
```

Open `http://127.0.0.1:3039`. The hosted version is at `https://mentora-vn.vercel.app` ([deployment](docs/deployment.md)).

PA4 demo video (narrated, 2:40): [https://youtu.be/OVj0TGiwtII](https://youtu.be/OVj0TGiwtII). It covers FG1 sign-in, FG2 discovery and connections, and the FG4 shared study room.

## Context
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

- **Actors**: Student (Mentee), Peer Tutor (Mentor), Admin.
- **Core Loop**: Search by school subject or university course -> Pick open slot -> Run session -> AI generates review summary and flashcards.
- **Constraints**: 5-week MVP target before midterms, non-critical web app, decoupled APIs.
- **Process Model**: Scrum (strict 2-3 week sprints, daily standups, sprint planning, review and retro).
- **Communication**: Google Meet (sync meetings) and Facebook Messenger (daily async chat).

## Team (Group 09)
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

| Student ID | Full Name | Role | GitHub account | Email |
| :---: | :--- | :--- | :--- | :--- |
| 24127034 | Lam Chi Hao | Team Lead | `haolamnm` | lchao2420@clc.fitus.edu.vn |
| 24127342 | Nguyen Pham Tuan Dat | Data Engineer & Tester | `tuandatedu` | nptdat2429@clc.fitus.edu.vn |
| 24127345 | Nguyen Minh Duc | Full Stack Engineer | `JohnZ9696` | nmduc2417@clc.fitus.edu.vn |
| 24127346 | Van Phu Duc | Data Engineer & Tester | `Duc21026` (commits as `DBin2102`, `Van Duc`) | vpduc2423@clc.fitus.edu.vn |
| 24127567 | Le Nguyen Anh Tri | Full Stack Engineer | `anhtri2407` | lnatri2431@clc.fitus.edu.vn |

`.mailmap` maps every commit identity to the student's name and ID, so `git log` and `git shortlog -sn` show real names.

## Document Ownership
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

| Document | Location | Author | Reviewer | Scope |
| :--- | :--- | :--- | :--- | :--- |
| `project_proposal.md` | `docs/management/` | Tri Le, Hao Lam | Hao Lam | PA1 Project Proposal: 3 roles, 9 functional groups, Mentor vs LLM boundaries |
| `vision_document.md` | `docs/requirements/` | Tri Le, Hao Lam | Hao Lam | Problem statement, 9 functional groups, non-functional requirements |
| `use_cases.md` | `docs/requirements/` | Duc Nguyen | Hao Lam | 4 user personas, high-level use case model, 5 core specifications at PA1; 16 use cases today |
| `existing_app_survey.md` | `docs/management/` | Dat Nguyen | Hao Lam | Wyzant and Preply teardowns, comparative matrix, adopted UX patterns |
| `project_plan.md` | `docs/management/` | Duc Van, Dat Nguyen | Hao Lam | 4-sprint WBS schedule, Mermaid Gantt timeline, 5-point risk matrix |
| `team_contract.md` | `docs/management/` | Duc Van | Hao Lam | Team governance, 4h SLA, Meet and Messenger comms, conflict tiers |
| `tool_and_scrum_setup.md` | `docs/management/` | Dat Nguyen | Hao Lam | Jira Cloud sprint board (MEN-1 to MEN-9), Git branch and commit rules |
| `weekly_reports.md` | `docs/management/` | Hao Lam | Team (All) | Master meeting minutes + individual logs in `weekly_reports/` (W1, W2, W3, template) |
| `spec_kit_training.md` | `docs/management/` | Dat Nguyen, Hao Lam | Tri Le | PA2 Spec Kit training completion logs, module breakdown, 5-member reflections |
| `ai_usage_appendix.md` | `docs/management/` | Team (All) | Hao Lam | Tool audit log, prompt history, student account verification |
| `software_architecture_document.md` | `docs/analysis-and-design/` | Hao Lam | Dat Nguyen | 3-tier architecture, system layers, PostgreSQL RLS, relational ERD |
| `ui_design.md` | `docs/analysis-and-design/` | Tri Le | Hao Lam | Design tokens, WCAG 2.1 AA palette, 5 screen layout wireframes |
| `test_plan.md` | `docs/test/` | Hao Lam (AI-assisted); PA1 edition: Duc Van, Dat Nguyen | Dat Nguyen | Scope, approach, environment, test data, entry and exit criteria |
| `test_cases.md` | `docs/test/` | Hao Lam (AI-assisted); PA1 edition: Dat Nguyen, Duc Van | Dat Nguyen | 130 system test cases for the 16 use cases; review of the generated tests |
| `test_reports.md` | `docs/test/` | Hao Lam (AI-assisted); PA1 edition: Duc Van, Dat Nguyen | Dat Nguyen | Nine runs, three quality runs, 16 bug reports, earlier defects, remaining risks |

## Developing
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

Contributors (people and AI agents) start with **[AGENTS.md](AGENTS.md)**. It covers setup on Windows, macOS and Fedora, the verify commands CI runs, the backend patterns (Client–Server, Service Layer, Repository, Strategy, Adapter), the ticket → spec → PR workflow and the project skills. Backend internals are in [backend/README.md](backend/README.md).

## Structure
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

- `backend/`: FastAPI application (`mentora/` package: `core/`, `features/<group>/`, `ai/`), SQL `migrations/` and `tests/`.
- `frontend/`: Next.js client (formerly `ui-prototype/`).
- `specs/`: Spec Kit constitution and feature specifications (`NNN-feature/spec.md`, `plan.md`, `tasks.md`); tooling in `.specify/`.
- `docs/`: Requirements, management, architecture, and test specifications.
- `scripts/`: Cross-platform `setup.py`/`dev.py`, plus Markdown-to-PDF and packaging utilities (`build_docs.sh`, `build_docs.ps1`, `md2pdf.py`).
- `.agents/skills/`: Shared AI-agent skills; `.github/`: CI, PR template, Dependabot.
