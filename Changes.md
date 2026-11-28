# PA4 changes from PA3
Performed: Tri Le (assisted by Antigravity), extending Hao Lam's and Nguyen Minh Duc's baselines. Reviewed: human peer review pending. Edited: Tri Le.

Date: 2026-11-28. Baseline: PA3 submission and Sprint 4 increments through `origin/main` (`ac573bf`) plus `feat/scrum-107-connections-gate`. This file records verified code/documentation changes and explicitly keeps remaining team-review and media gates visible.

## 1. Software Architecture (`docs/analysis-and-design/software_architecture_document.md`)
Performed: Tri Le (assisted by Antigravity). Reviewed: human peer review pending (Hao Lam, architecture owner). Edited: Tri Le.

- Upgraded from v2.0 (learning-core baseline) to **v3.0** to eliminate code/documentation drift penalized in PA4 grading:
  - Updated Section 1 coverage matrix from PA3/partial to all **9 functional groups (`FG1`–`FG9`)** matching implemented packages (`auth`, `booking`, `connections`, `learning`, `reviews`, `progress`, `resources`, `admin`).
  - Updated **C4 Level 1 (System Context)**, **C4 Level 2 (Container)**, and **C4 Level 3 (Component)** Mermaid diagrams and tables to match actual dependencies (`Next.js 16.4.6`, `React 19.3.0`, `Tailwind CSS 4`, `FastAPI/psycopg`, `PostgreSQL 17`, `LocalResourceStorage`) and all 8 backend feature modules + migrations `001`–`010`.
  - Expanded Section 6.1 ER diagram to include `connections`, `credentials`, `credential_decisions`, `reviews`, `courses`, `resources`, `resource_reports`, and `moderation_actions`.
  - Updated Section 7 **Deployment Diagram** to depict both verified local logical nodes (`compose.yaml` + `scripts/dev.py`) and the Vercel + Supabase cloud topology from `docs/deployment.md`.

## 2. Spec Kit & Functional Implementation Alignment (`FG1`–`FG9`)
Performed: Tri Le (assisted by Antigravity). Reviewed: human peer review pending (Nguyen Minh Duc). Edited: Tri Le.

- Repaired Spec Kit drift in `specs/008-mentor-connections/` (**SCRUM-107**, addressing TA feedback on features not matching Spec Kit):
  - Updated `specs/008-mentor-connections/spec.md` to reflect full-stack implementation (`backend/migrations/010_connections.sql`, `features/connections/`, `features/booking/` gate, removal of browser `Sample` fallback).
  - Created `specs/008-mentor-connections/plan.md` covering layering, Supabase `users_read` RLS (`connection_party_name(uid)`), `pg_advisory_xact_lock` concurrency protection, and verification.
  - Updated `specs/008-mentor-connections/tasks.md` (T1–T9 checked) and `contracts/connections-api.md`.
- Added cross-group regressions and bug fixes discovered during formal Lean 4 verification and multi-role Playwright E2E (`backend/tests/e2e/browser_complete_journey.py`):
  - Locked `save_brief` after session completion (`409 workspace_completed`) in `features/learning/`.
  - Prevented moderating `hide`/`restore` on `removed` resources (`409 resource_removed`) and deleted stored objects on `remove` in `features/resources/`.
  - Fixed Study-Desk UI/UX polish (`feat/ui-ux-polish`, PR #120) including unified typography, `StudySkeleton` loading states, branded 404 page, and mobile `390px` layout fixes.

## 3. PDF Generation & Formatting Fix (`scripts/md2pdf.py`)
Performed: Tri Le (assisted by Antigravity). Reviewed: human peer review pending. Edited: Tri Le.

- Fixed Markdown-to-PDF conversion issues noted in TA PA2 feedback (unrendered bold and level-4 heading markers in headings):
  - Added level-4 heading handling (`h3_s`) in `scripts/md2pdf.py`.
  - Applied `format_inline(...)` across levels 1–4 headings and `Performed:` metadata lines so bold/inline-code tokens render cleanly in ReportLab PDFs instead of raw Markdown tokens.
  - Protected inline code spans before italics parsing so glob paths like `features/connections/*` never break XML tags.
  - Verified generated PDFs contain valid page counts, embedded Mermaid PNGs, and zero unrendered Markdown markers.

## 4. Open Team Submission Gates (Do Not Fabricate)
Performed: Tri Le (assisted by Antigravity). Reviewed: human peer review pending. Edited: Tri Le.

- **Human peer PR approvals & migration reconciliation:** PR #119, PR #120, PR #121 (`010`–`012` migration alignment + `users_read` RLS fix) and this docs update await human teammate approval before merge.
- **Sprint 4 team meeting & AI logs:** Real Sprint 4 Planning, Scrum, Review minutes, fresh Jira screenshots, and final `git_log.txt` remain to be finalized in `docs/management/` by the team before zip packaging.
- **Use-case & `reviewed:` human sign-offs:** `docs/requirements/use_cases.md` alt-flow counts/prototypes and replacing `human peer approval pending` lines across submitted documents await final teammate review before PA4 PDF export.
- **Narrated PA4 YouTube video (`SCRUM-96`):** To be recorded after all Sprint 4 PRs merge.

---

## Historical record: PA3 changes from PA2
Performed: Mentora team (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Source attribution retained from the prior version: Author: Codex assisting Hao Lam | Reviewer: pending team review | Editor: Codex

Date: 2026-11-14. Baseline: repository PA2 documents and application prototype before this PA3 implementation. This file records actual changes; no TA feedback or team meeting evidence is invented.

### Project plan
Performed: Mentora team (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Added a dated PA3 implementation update to the project plan with actual delivered scope, requested component owners, acceptance evidence, execution order, dependencies and outstanding risks. Historical planning evidence is retained.

### Vision document
Performed: Mentora team (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Added a dated PA3 delivered-increment and environment clarification preserving the nine functional groups while distinguishing local rehearsal from production services.

### Use-case model and specifications
Performed: Mentora team (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Checked the 11 use cases against the nine functional groups, repaired specification completeness, and embedded prototype screenshots alongside each use case.

### Functional implementation, Spec Kit, verification, demo & packaging
Performed: Mentora team (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Implemented PA3 booking (`specs/001-session-booking/`), followed by Sprint 4 learning core (2026-11-15) and FG1–FG9 increments (2026-11-17) traced in `docs/requirements/use_cases.md` §5 and `docs/pa4-implementation/verification.md`. Narrated PA3 demo: `https://youtu.be/tdtqLa71HCs`.
