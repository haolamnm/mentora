# Mentora
Performed: Mentora team (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

**Match Minds. Make Progress.**

Connecting students in grades 10-12 and at university with peer mentors by subject or course. Search mentors, book sessions, share notes, and practice with an AI study assistant.

Course project for Introduction to Software Engineering (`CSC13002`, class `24C04`), Faculty of Information Technology, VNU-HCM University of Science.

## Sprint 4 learning core
Performed: Codex assisting Hao Lam. Reviewed: human peer review pending. Edited: Codex.

The connected `/learn` route adds real stored-profile discovery, booking-to-workspace handoff, versioned notes/whiteboard snapshots, participant consent and persistent revision assets. Run `uv run --project backend python scripts/setup.py` once, then `uv run --project backend python scripts/dev.py` (Windows, macOS or Linux), and open `http://127.0.0.1:3039/learn`. AI requires explicit project-authorized provider/model/key configuration; it defaults to unavailable. Synthetic login and snapshot collaboration are clearly disclosed.

See [API handoffs](docs/pa4-implementation/api-contracts.md), [architecture](docs/analysis-and-design/software_architecture_document.md), [feature specification](specs/002-learning-core/spec.md) and [verification](docs/pa4-implementation/verification.md). Other team lanes and live-provider/full-app acceptance remain separate; existing prototype screens are not counted as complete.

## PA3 working implementation
Performed: Mentora team (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

**Session Booking and Availability** is implemented with React/Next.js, Bun, Python FastAPI and Supabase PostgreSQL. It supports real ten-minute holds, confirmed/cancelled bookings, participant isolation, calendar-file export and mentor availability.

```bash
uv run --project backend python scripts/setup.py
uv run --project backend python scripts/dev.py
```

Open `http://127.0.0.1:3039/booking`. See [PA3 setup and submission](docs/pa3-submission/README.md), [verification](docs/pa3-submission/verification.md) and [changes from PA2](Changes.md). Local demo accounts are synthetic; Google OAuth, Meet creation and external calendar synchronization remain future integrations. Other screens are UI prototypes. Dependencies: Bun, uv, Python 3.11 or later, and a Supabase session-pooler connection string in `backend/.env` (see [AGENTS.md](AGENTS.md)). Team review and external course evidence are tracked separately.

## Context
Performed: Mentora team (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

- **Actors**: Student (Mentee), Peer Tutor (Mentor), Admin.
- **Core Loop**: Search by school subject or university course -> Pick open slot -> Run session -> AI generates review summary and flashcards.
- **Constraints**: 5-week MVP target before midterms, non-critical web app, decoupled APIs.
- **Process Model**: Scrum (strict 2-3 week sprints, daily standups, sprint planning, review and retro).
- **Communication**: Google Meet (sync meetings) and Facebook Messenger (daily async chat).

## Team (Group 09)
Performed: Mentora team (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

| Student ID | Full Name | Role | Email |
| :---: | :--- | :--- | :--- |
| 24127034 | Lam Chi Hao | Team Lead | lchao2420@clc.fitus.edu.vn |
| 24127342 | Nguyen Pham Tuan Dat | Data Engineer & Tester | nptdat2429@clc.fitus.edu.vn |
| 24127345 | Nguyen Minh Duc | Full Stack Engineer | nmduc2417@clc.fitus.edu.vn |
| 24127346 | Van Phu Duc | Data Engineer & Tester | vpduc2423@clc.fitus.edu.vn |
| 24127567 | Le Nguyen Anh Tri | Full Stack Engineer | lnatri2431@clc.fitus.edu.vn |

## Document Ownership
Performed: Mentora team (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

| Document | Location | Author | Reviewer | Scope |
| :--- | :--- | :--- | :--- | :--- |
| `project_proposal.md` | `docs/management/` | Tri Le, Hao Lam | Hao Lam | PA1 Project Proposal: 3 roles, 9 functional groups, Mentor vs LLM boundaries |
| `vision_document.md` | `docs/requirements/` | Tri Le, Hao Lam | Hao Lam | Problem statement, 9 functional groups, non-functional requirements |
| `use_cases.md` | `docs/requirements/` | Duc Nguyen | Hao Lam | 4 user personas, high-level use case model, 5 core specifications |
| `existing_app_survey.md` | `docs/management/` | Dat Nguyen | Hao Lam | Wyzant and Preply teardowns, comparative matrix, adopted UX patterns |
| `project_plan.md` | `docs/management/` | Duc Van, Dat Nguyen | Hao Lam | 4-sprint WBS schedule, Mermaid Gantt timeline, 5-point risk matrix |
| `team_contract.md` | `docs/management/` | Duc Van | Hao Lam | Team governance, 4h SLA, Meet and Messenger comms, conflict tiers |
| `tool_and_scrum_setup.md` | `docs/management/` | Dat Nguyen | Hao Lam | Jira Cloud sprint board (MEN-1 to MEN-9), Git branch and commit rules |
| `weekly_reports.md` | `docs/management/` | Hao Lam | Team (All) | Master meeting minutes + individual logs in `weekly_reports/` (W1, W2, W3, template) |
| `spec_kit_training.md` | `docs/management/` | Dat Nguyen, Hao Lam | Tri Le | PA2 Spec Kit training completion logs, module breakdown, 5-member reflections |
| `ai_usage_appendix.md` | `docs/management/` | Team (All) | Hao Lam | Tool audit log, prompt history, student account verification |
| `software_architecture_document.md` | `docs/analysis-and-design/` | Hao Lam | Dat Nguyen | 3-tier architecture, system layers, PostgreSQL RLS, relational ERD |
| `ui_design.md` | `docs/analysis-and-design/` | Tri Le | Hao Lam | Design tokens, WCAG 2.1 AA palette, 5 screen layout wireframes |
| `test_plan.md` | `docs/test/` | Duc Van, Dat Nguyen | Hao Lam | Test levels (unit, integration, E2E), schedule, coverage targets |
| `test_cases.md` | `docs/test/` | Dat Nguyen, Duc Van | Hao Lam | Test cases for auth, course search, slot booking, AI prompt guards |
| `test_reports.md` | `docs/test/` | Duc Van, Dat Nguyen | Hao Lam | Sprint 1 execution results, build script benchmarks, zero defects |

## Developing

Contributors (people and AI agents) start with **[AGENTS.md](AGENTS.md)**. It covers setup on Windows, macOS and Fedora, the verify commands CI runs, the backend patterns (Client–Server, Service Layer, Repository, Strategy, Adapter), the ticket → spec → PR workflow and the project skills. Backend internals are in [backend/README.md](backend/README.md).

## Structure
Performed: Mentora team (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex; Claude Code assisting Hao Lam (2026-11-15 restructure)

- `backend/`: FastAPI application (`mentora/` package: `core/`, `features/<group>/`, `ai/`), SQL `migrations/` and `tests/`.
- `frontend/`: Next.js client (formerly `ui-prototype/`).
- `specs/`: Spec Kit constitution and feature specifications (`NNN-feature/spec.md`, `plan.md`, `tasks.md`); tooling in `.specify/`.
- `docs/`: Requirements, management, architecture, and test specifications.
- `scripts/`: Cross-platform `setup.py`/`dev.py`, plus Markdown-to-PDF and packaging utilities (`build_docs.sh`, `build_docs.ps1`, `md2pdf.py`).
- `.agents/skills/`: Shared AI-agent skills; `.github/`: CI, PR template, Dependabot.
