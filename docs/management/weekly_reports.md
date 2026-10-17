# Weekly Scrum Reports & Meeting Minutes
## Sprint 1 (PA1) - Mentora

**Course:** CSC13002 - Introduction to Software Engineering (24C04)  
**Author:** Hao Lam  
**Review:** Dat Nguyen, Duc Van  
**Edit:** Duc Nguyen, Tri Le  
**Process:** Scrum (Sprint 1: 2026-10-01 to 2026-10-18)  
**Version:** 1.0  
**Date:** 2026-10-14  

---

Individual weekly reports and templates are located in `docs/management/weekly_reports/`:
- [`docs/management/weekly_reports/2026-10-07_W1.md`](weekly_reports/2026-10-07_W1.md): Week 1 Report (2026-10-01 to 2026-10-07)
- [`docs/management/weekly_reports/2026-10-14_W2.md`](weekly_reports/2026-10-14_W2.md): Week 2 Report (2026-10-08 to 2026-10-14)
- [`docs/management/weekly_reports/_template.md`](weekly_reports/_template.md): Reusable Weekly Report Template

---

## 1. Sprint 1 Planning Meeting Minutes
*Author: Hao Lam | Review: Dat Nguyen | Edit: Tri Le*  
*Date: 2026-10-02 (20:00 - 21:30) | Channel: Google Meet*  
*Present: Hao Lam, Dat Nguyen, Duc Nguyen, Duc Van, Tri Le | Absent: None*  

### Objectives
1. Finalize project proposal: **Mentora** (Course-grounded peer tutoring with Socratic AI).
2. Clarify PA1 deliverables and establish team roles.
3. Configure Jira Cloud board and private GitHub repository.
4. Decompose PA1 scope into Jira tickets (`MEN-1` through `MEN-9`).

### Initial Allocations
- **Tri Le:** Proposal & Positioning (Vision Doc 1-2).
- **Hao Lam:** 9 Functional Groups, NFRs, Weekly Scrum Reports, Package Gating.
- **Duc Nguyen:** User Descriptions, Personas, Use Case Specs.
- **Dat Nguyen:** Existing App Survey (Wyzant vs Preply), Jira Configuration.
- **Duc Van:** Team Contract, Risk Management Matrix, Git Conventions.

---

## 2. Weekly Scrum Meeting 1 Minutes
*Author: Hao Lam | Review: Duc Van | Edit: Duc Nguyen*  
*Date: 2026-10-07 (19:30 - 20:30) | Channel: Google Meet*  
*Present: Hao Lam, Dat Nguyen, Duc Nguyen, Duc Van, Tri Le | Absent: None*  

### Status Reports

#### Hao Lam (AI Engineer / Tech Lead)
- **Done:** Specified 9 Functional Groups and Non-Functional Requirements in Vision Document.
- **To-do:** Draft Software Development Plan WBS and compile weekly minutes.
- **Blockers:** None.

#### Tri Le (Fullstack Developer & Project Manager)
- **Done:** Completed Vision Document Section 1 (Introduction) and Section 2 (Positioning).
- **To-do:** Review Use Case diagrams with Duc Nguyen.
- **Blockers:** None.

#### Duc Nguyen (Full Stack Engineer)
- **Done:** Defined 3 user personas (Minh Tran, Linh Nguyen, Thao Le) and high-level use case model.
- **To-do:** Complete detailed use case specifications for core workflows (`UC-01` to `UC-05`).
- **Blockers:** None.

#### Dat Nguyen (Data Engineer & Tester)
- **Done:** Completed survey teardown of Wyzant and Preply; configured Jira sprint board.
- **To-do:** Complete comparative matrix and extract adopted UI/UX patterns.
- **Blockers:** None.

#### Duc Van (Data Engineer & Tester)
- **Done:** Drafted Team Contract governance, meeting rules, and SLA.
- **To-do:** Finalize Risk Management Matrix in Project Plan.
- **Blockers:** None.

---

## 3. Weekly Scrum Meeting 2 Minutes
*Author: Hao Lam | Review: Dat Nguyen | Edit: Tri Le*  
*Date: 2026-10-12 (20:00 - 21:00) | Channel: Google Meet*  
*Present: Hao Lam, Dat Nguyen, Duc Nguyen, Duc Van, Tri Le | Absent: None*  

### Status Reports

#### Hao Lam (AI Engineer / Tech Lead)
- **Done:** Reviewed all team deliverables; updated Project Plan with Gantt timeline.
- **To-do:** Lead Sprint Review and verify final PDF export scripts.
- **Blockers:** None.

#### Tri Le (Fullstack Developer & Project Manager)
- **Done:** Finalized Vision Document review with Hao Lam.
- **To-do:** Assist in reviewing team documentation consistency.
- **Blockers:** None.

#### Duc Nguyen (Full Stack Engineer)
- **Done:** Finalized `use_cases.md` with 5 detailed core flows.
- **To-do:** Assist Dat Nguyen on AI Usage Appendix prompt records.
- **Blockers:** None.

#### Dat Nguyen (Data Engineer & Tester)
- **Done:** Completed `existing_app_survey.md` with 4-dimensional comparative matrix.
- **To-do:** Verify all Jira tickets reflect correct completion dates.
- **Blockers:** None.

#### Duc Van (Data Engineer & Tester)
- **Done:** Finalized `team_contract.md` with unanimous agreement.
- **To-do:** Verify Git repository cleanliness and pre-commit checks.
- **Blockers:** None.

---

## 4. Sprint 1 Review & Retrospective Minutes
*Author: Hao Lam | Review: Team (All) | Edit: Hao Lam*  
*Date: 2026-10-14 (17:00 - 18:00) | Location: Campus C, HCMUS*  
*Present: Hao Lam, Dat Nguyen, Duc Nguyen, Duc Van, Tri Le | Absent: None*  

### 4.1 Sprint Review
All deliverables completed on time and verified against rubric:
- Project Proposal (`docs/management/project_proposal.md`)
- Vision Document (`docs/requirements/vision_document.md`)
- User Descriptions & Use Cases (`docs/requirements/use_cases.md`)
- Existing App Survey (`docs/management/existing_app_survey.md`)
- Team Contract (`docs/management/team_contract.md`)
- Project Plan (`docs/management/project_plan.md`)
- Tool & Scrum Setup (`docs/management/tool_and_scrum_setup.md`)
- AI Usage Appendix (`docs/management/ai_usage_appendix.md`)
- Automated build scripts (`scripts/build_docs.sh` & `.ps1`)

### 4.2 Sprint Retrospective
- **Went Well:** Clean task ownership via Jira; Google Meet standups kept everyone aligned; timely consultation with TA Mai Anh Tuan to establish strict human mentor time/deadline management oversight versus LLM study assistant boundaries.
- **Bottlenecks:** Initial debate on mobile vs responsive web resolved early in favor of web.
- **Action for Sprint 2 (PA2):** Kick off Software Architecture Document (SAD) on October 19.
