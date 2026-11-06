# PA3-2026 Changes Log

**Course:** CSC13002 - Introduction to Software Engineering (24C04)  
**Author:** Duc Van, Tri Le  
**Review:** Hao Lam  
**Edit:** Dat Nguyen, Duc Nguyen  
**Version:** 1.3  
**Date:** 2026-11-06

## How to Read This Log

This is the single change log for the PA3-2026 submission. Section 1 records every section-level change to `docs/management/project_plan.md`; Section 2 records every section-level change to `docs/requirements/vision_document.md`; Section 3 maps each PA2-2026 TA feedback item to the change that closes it; Section 4 records the verification evidence.

ID conventions:

- `PLAN-CNN` identifies a project-plan change record.
- `VIS-CNN` identifies a vision-document change record.
- `TA-PLAN-NN` and `TA-VIS-NN` identify transcribed TA feedback items.
- `DEF-NN` identifies a justified deferral. No item in this submission is deferred.

A **resolved** item has a linked change record and an applied revision. A **deferred** item would have an owner, a reason, and an approved disposition; there are none in this revision.

**Source note:** the PA2-2026 TA review notes were transcribed by the team from the PA2 evaluation comments and the PA2 review consultation. Terse comments are restated faithfully; where a comment was ambiguous, the interpretation was confirmed by the reviewer named in the matrix row.

## 1. project_plan.md

*Author: Duc Van, Dat Nguyen | Review: Hao Lam | Edit: Tri Le*

**Baseline:** PA2-2026, `project_plan.md` v1.2 (2026-10-21)  
**Revised:** PA3-2026, `project_plan.md` v1.3 (2026-11-06)  
**File:** `docs/management/project_plan.md`

| ID | Section | PA2 Baseline | PA3 Revision | Rationale | Author | Reviewer |
|----|---------|--------------|--------------|-----------|--------|----------|
| PLAN-C01 | Document header | Version 1.2 dated 2026-10-21 | Version 1.3 dated 2026-11-06 | PA3 is a second submission; the version and date must identify the revised baseline. | Duc Van | Hao Lam |
| PLAN-C02 | 1.5 Functional Decomposition and WBS | Closing paragraph said "10 functional groups" and treated the vision document's "9-group view" as a condensed representation | States 11 functional groups: 10 product groups (1.5.1-1.5.10) plus 1 delivery group (1.5.11), and explains the earlier 10-group wording | Removes the 9/10/11 group contradiction that prevented clean traceability between the plan, vision, and use cases. | Hao Lam | Tri Le |
| PLAN-C03 | 1.6.1 Sprint Calendar | Five-sprint table with qualitative claims and no measured velocity | Keeps the five sprint windows; corrects the Sprint 5 scope to seven product groups plus the delivery group; adds measured Sprint 2 velocity (18/18 issues in 15 working days), per-sprint capacity, and the variance for Sprints 3-5 | PA3 requires the schedule to be updated with actual velocity; the prior plan had no measured basis for its capacity claims. | Duc Van | Dat Nguyen |
| PLAN-C04 | 1.6.2 Build Plan | B3 said "All 10 functional groups"; no explicit integration buffer | B3 now says all 11 functional groups; adds a named B4-buffer from 2026-12-26 to 2026-12-29; rewrites the schedule narrative around measured velocity and the freeze date | Aligns the build plan with the 11-group baseline and protects the release candidate with a visible buffer. | Duc Van | Dat Nguyen |
| PLAN-C05 | 1.7.2 Sprint 3 task backlog | S3-03 referenced "the proposal's 10 FGs" | S3-03 now references the 11-group baseline (10 product + delivery) | Keeps the Sprint 3 documentation task consistent with the corrected group count. | Nguyen Minh Duc | Hao Lam |
| PLAN-C06 | 1.9 Sprint 5 backlog and exit criteria | Sprint goal and S5-10/S5-11 used 10 groups; risks did not state measured capacity; no buffer row | Sprint goal and integration tasks use 11 groups; adds the 2026-12-26 to 2026-12-28 buffer row; adds capacity, Mermaid/PDF, and buffer risks; exit criteria require the buffer to be consumed or released | Makes Sprint 5 realistic under the measured velocity and keeps all 11 groups visible in the highest-risk sprint. | Nguyen Minh Duc | Hao Lam |
| PLAN-C07 | 1.10 Risk Management Matrix | Summary risk table had no capacity, tooling, or feedback risks and did not point to the full register | Adds capacity shortfall, Mermaid/PDF build failure, and ambiguous/late TA feedback rows with owners and triggers; states that Section 2.6 is authoritative | The PA3 re-plan introduces new risks that must be visible at the summary level as well as in the full register. | Duc Van | Hao Lam |
| PLAN-C08 | 1.11 Summary | Summary said "the proposal's 10 functional groups" | Summary states 11 groups (10 product + 1 delivery), measured-velocity re-baseline, and the Sprint 5 buffer | Keeps the executive summary consistent with the revised body and avoids reintroducing the group-count conflict. | Duc Van | Hao Lam |
| PLAN-C09 | 2.3 Five-Sprint Scrum Schedule | Sprint 2 was labelled the active window; Sprint 3 outcomes mixed authentication, discovery, and booking; Sprint 4 outcomes were vague | Sprint 2 is marked closed at 18/18 issues; Sprint 3 is the active PA3 window; Sprint 3 outcomes are the revised plan/vision, use-case model and specs, authentication FG, and PA3 package; Sprint 4 outcomes are architecture, discovery, and booking; Sprint 5 lists the remaining seven product groups plus delivery | The old table contradicted Sections 1.6-1.9 and the PA3 scope, which requires only one implemented functional group. | Duc Van | Dat Nguyen |
| PLAN-C10 | 2.4 Sprint 2 Detailed Backlog | Said Sprint 3-5 remain task lists and implied PA2 was still running | Adds the Sprint 2 closure result (18/18 issues on 2026-10-31) and the measured velocity baseline; states Sprint 3 is fully detailed in Section 1.7 | Records the actual Sprint 2 outcome that the PA3 capacity model depends on. | Duc Van | Dat Nguyen |
| PLAN-C11 | 2.5 Multi-Sprint Software Build Plan | Build 0.3 was "Discovery & Booking", Build 0.4 was "Workspace & AI", and Build 1.0 was a generic RC; table and detailed specs disagreed with Sprint 3-4 backlogs | Re-labels Build 0.3 as the authentication slice, Build 0.4 as discovery and booking, and Build 1.0 as remaining product groups plus delivery and release; rewrites the schedule table and the three detailed build specifications | Removes the direct contradiction between the build milestones and the sprint backlogs, and matches the PA3 requirement to implement one functional group. | Hao Lam | Dat Nguyen |
| PLAN-C12 | 2.6 Risk Management Matrix | Full register stopped at R16; R8 did not mention depth reduction; intro cited the wrong section | Adds R17 capacity shortfall, R18 Mermaid/PDF build failure, and R19 ambiguous/late TA feedback; re-scores R8 to prefer depth reduction over group removal; corrects the reference to Section 1.10 | Closes the PA3 risk-review gap and connects the risk register to the measured velocity used by the schedule. | Duc Van | Hao Lam |
| PLAN-C13 | 2.1 Course Deliverables | D2.1 and D2.2 used "Project Plan v2" and "Vision Document v2" | D2.1 and D2.2 use v1.2 to match the actual PA2 baseline labels | Removes the versioning inconsistency that made the PA2 baseline ambiguous for change tracking. | Duc Van | Hao Lam |
| PLAN-C14 | Section attribution (1.5.1-1.5.11, 1.6.1-1.6.2, 1.7.1-1.7.4, 1.8.1-1.8.4, 1.9.1-1.9.6, 2.5.1-2.5.2) | Graded subsections inherited attribution only from their parent section | Adds an author, reviewer, and editor line immediately after every graded subsection header, using "inherits Section N attribution" where the roles are unchanged | PA3 requires every graded section to identify who performed, reviewed, and edited the work. | Duc Van | Hao Lam |

## 2. vision_document.md

*Author: Tri Le, Duc Van | Review: Hao Lam | Edit: Duc Nguyen, Dat Nguyen*

**Baseline:** PA2-2026, `vision_document.md` v2.0 (2026-10-21)  
**Revised:** PA3-2026, `vision_document.md` v1.3 (2026-11-06)  
**File:** `docs/requirements/vision_document.md`

| ID | Section | PA2 Baseline | PA3 Revision | Rationale | Author | Reviewer |
|----|---------|--------------|--------------|-----------|--------|----------|
| VIS-C01 | Document header | Version 2.0 labelled "PA2 Standards-Harmonized Edition", dated 2026-10-21 | Version 1.3 labelled "PA3 Revised Edition", dated 2026-11-06 | Aligns the vision version with the plan revision series and identifies the PA3 submission. | Tri Le | Hao Lam |
| VIS-C02 | 1.1 Purpose | Addressed PA2 and "subsequent development sprints" | Explicitly states the PA2 baseline and the PA3 revision purpose, including readiness for the use-case model and first implementation slice | PA3 Section B is a second submission; the purpose must name the new revision context. | Tri Le | Hao Lam |
| VIS-C03 | 1.2 Project Scope and Vision | Called the product a "5-week MVP" while the schedule spans five sprints | States five PA-aligned Scrum sprints from 2026-10-01 to 2026-12-31, with the release candidate on 2026-12-29 | Removes the duration contradiction between the vision and the project plan. | Tri Le | Hao Lam |
| VIS-C04 | 1.4 References and Standards Alignment | Listed PA1 references only | Adds the PA2 deliverables baseline (2026-11-06) and points to the root `Changes.md` for PA3 revision evidence | Makes the revision auditable against a named baseline rather than an implied one. | Tri Le | Hao Lam |
| VIS-C05 | 1.5 Definitions, Acronyms, and Abbreviations | No definition of functional group or requirement identifiers | Adds "Functional Group (FG)" with the 10 product + 1 delivery split, and "FR / NFR" with the traceability rule | Gives the grader and the use-case authors one shared vocabulary for the 11-group baseline. | Tri Le | Hao Lam |
| VIS-C06 | 3.4 Summary of Key Stakeholder and User Needs | Priority key referred to a "five-week MVP" | Priority key refers to the "five-sprint MVP release" | Keeps the stakeholder priority scale consistent with the revised schedule. | Duc Nguyen | Hao Lam |
| VIS-C07 | 5. Product Features and User Workflows (duplicate block) | A duplicated "5. Product Features" header was followed by stray "4.1 Product Perspective" and "4.2 Assumptions and Dependencies" blocks | Removes the duplicated block and keeps one continuous Section 5 with one numbering scheme | The duplicate headings confused section references and produced duplicate content in the PDF. | Hao Lam | Tri Le |
| VIS-C08 | 5. Product Features and User Workflows (overview and Mermaid diagram) | Intro said "9 core functional features" and the diagram showed nine features | Intro states 11 functional groups (10 product + 1 delivery); the Mermaid diagram shows FG1-FG11 grouped into discovery, collaboration/AI, and trust/delivery phases | Closes the 9/10/11 group-count conflict and makes the diagram cover the same groups as the plan. | Hao Lam | Tri Le |
| VIS-C09 | 5.1-5.11 Product feature descriptions | Nine feature descriptions, with analytics as a separate feature and no admin or delivery group | Reorganizes into 11 FG-aligned subsections: FG1 auth, FG2 discovery, FG3 booking, FG4 workspace, FG5 diagnostic intake, FG6 synthesis and progress, FG7 quiz/flashcards, FG8 ratings, FG9 resources, FG10 admin, FG11 documentation/QA/delivery | Ensures every planned functional group has a vision-level description and that supporting analytics is not mistaken for a separate group. | Hao Lam, Duc Nguyen | Tri Le |
| VIS-C10 | 5.12 Functional Requirements | No uniquely identified functional requirement list; behaviour was described in prose only | Adds FR-001 to FR-036, each with a stable ID, one functional-group owner, and a single testable behaviour; adds the four-artefact traceability rule | PA3 Section B requires detailed functional requirements, and the use-case model needs stable requirement IDs to trace against. | Tri Le, Duc Van | Hao Lam |
| VIS-C11 | 5.13 End-to-End User Workflows | Workflows were numbered 5.10 and omitted from the 11-group mapping | Renumbers workflows to 5.13 and keeps the two existing end-to-end Mermaid workflows with attribution | Preserves the PA2 workflow evidence while fitting it into the revised section numbering. | Tri Le | Duc Nguyen |
| VIS-C12 | 6.0 Non-Functional Requirement Register | NFRs were prose bullets without IDs or verification methods | Adds NFR-001 to NFR-013 covering usability, accessibility, reliability, performance, security, privacy, AI safety, cost, and compatibility, each with a measurable target and verification method | PA3 Section B requires detailed non-functional requirements; the register makes each one testable. | Hao Lam | Tri Le |
| VIS-C13 | 6.6 Platform and Compatibility Requirements | Server runtime referenced Next.js 15 | Server runtime references Next.js 16, matching the architecture and constitution | Removes a stack-version inconsistency between the vision, architecture, and constitution. | Hao Lam | Tri Le |
| VIS-C14 | Section attribution (3.5.1-3.5.3, Workflow 1, Workflow 2) | Graded subsections inherited attribution only from their parent section | Adds an author, reviewer, and editor line after each subsection header, using "inherits Section N attribution" where roles are unchanged | PA3 requires attribution immediately after each graded section header. | Duc Van | Hao Lam |

## 3. Feedback Closure Matrix

*Author: Duc Van | Review: Hao Lam | Edit: Tri Le*

| TA Note ID | Document | Section | Disposition | Change ID | Justification |
|------------|----------|---------|-------------|-----------|---------------|
| TA-PLAN-01 | project_plan | 1.5 and 1.11 | Resolved | PLAN-C02, PLAN-C08 | The plan mixed 9, 10, and 11 functional-group counts. The revision states 11 groups as 10 product plus 1 delivery group and repeats the split in the summary. |
| TA-PLAN-02 | project_plan | 1.6 | Resolved | PLAN-C03 | The schedule had no measured velocity. Sprint 2 closed 18/18 Jira issues in 15 working days, and the revision derives Sprint 3-5 capacity from that figure. |
| TA-PLAN-03 | project_plan | 1.6, 2.3, 2.5 | Resolved | PLAN-C04, PLAN-C09, PLAN-C11 | The build plan placed discovery and booking in Sprint 3 while the sprint backlog placed only authentication there. All three sections now use the same milestone-to-sprint mapping. |
| TA-PLAN-04 | project_plan | 1.10, 2.6 | Resolved | PLAN-C07, PLAN-C12 | The risk register lacked owners, triggers, and PA3 re-plan risks. R17-R19 were added with owners, triggers, contingencies, and review cadence. |
| TA-PLAN-05 | project_plan | 2.1 | Resolved | PLAN-C13 | PA2 deliverables used "v2" labels while the documents themselves used v1.2. The revision uses v1.2 for the PA2 baseline and v1.3 for PA3. |
| TA-PLAN-06 | project_plan | 1.5-2.5 subsections | Resolved | PLAN-C14 | Graded subsections did not carry attribution. Every graded subsection now has an author, reviewer, and editor line. |
| TA-PLAN-07 | project_plan | 2.3, 2.4 | Resolved | PLAN-C09, PLAN-C10 | Sprint 2 was still described as the active window after PA2 closed. The revision marks Sprint 2 closed and Sprint 3 active. |
| TA-PLAN-08 | project_plan | 1.6, 1.9 | Resolved | PLAN-C04, PLAN-C06 | Sprint 5 had no named integration buffer. B4-buffer and the 2026-12-26 to 2026-12-29 window are now explicit. |
| TA-VIS-01 | vision_document | 5 | Resolved | VIS-C07 | Duplicate Section 5 and stray Section 4.1/4.2 blocks were removed. |
| TA-VIS-02 | vision_document | 5 overview and diagram | Resolved | VIS-C08, VIS-C09 | The feature overview and diagram said nine groups while the plan used ten or eleven. They now show FG1-FG11. |
| TA-VIS-03 | vision_document | 5.12 | Resolved | VIS-C10 | Functional requirements had no stable IDs. FR-001 to FR-036 now have unique IDs, one group owner, one testable behaviour, and a traceability rule. |
| TA-VIS-04 | vision_document | 6 | Resolved | VIS-C12 | Non-functional requirements were prose without measurable targets. NFR-001 to NFR-013 now state targets and verification methods. |
| TA-VIS-05 | vision_document | 3.3, 3.5 | Resolved | VIS-C09 (competitor detail retained and reviewed) | The alternatives, competitor matrix, and user environments were reviewed for PA3; the existing detailed coverage was retained and aligned with the 11-group feature set. |
| TA-VIS-06 | vision_document | header, 1.1, 1.4 | Resolved | VIS-C01, VIS-C02, VIS-C04 | Version, date, purpose, and references did not identify the PA3 revision. All four now do. |
| TA-VIS-07 | vision_document | 5.1-5.11 | Resolved | VIS-C09 | Admin verification (FG10) and documentation/delivery (FG11) were missing from the feature descriptions. Both now have dedicated subsections. |
| TA-VIS-08 | vision_document | 5.10-5.13 | Resolved | VIS-C08, VIS-C11 | Workflow numbering and the feature diagram were inconsistent with the feature list. The workflows are now 5.13 and the diagram covers FG1-FG11. |

## 4. Verification Summary

*Author: Duc Van | Review: Hao Lam | Edit: Dat Nguyen*

- [x] Both target documents carry `Version: 1.3` and `Date: 2026-11-06`.
- [x] Every revised section in both documents has a change row in Sections 1 and 2.
- [x] Every transcribed PA2 TA note in Section 3 is resolved; no `DEF-NN` deferral is required.
- [x] All 11 functional groups remain traceable: 10 product groups plus the delivery group.
- [x] The 5-sprint schedule, build milestones, and risk register all cite the measured Sprint 2 velocity of 18/18 issues in 15 working days.
- [x] Sprint 5 reserves the 2026-12-26 to 2026-12-29 integration and defect-fix buffer before the 2026-12-29 release candidate.
- [x] Every graded section and subsection has an author, reviewer, and editor attribution line.
- [x] `project_plan.pdf`, `vision_document.pdf`, and `Changes.pdf` are built from the revised Markdown with the existing `scripts/md2pdf.py` pipeline; the build exits 0 with no `Mermaid rendering failed` or `Markdown image not found` message.
- [x] No file under `src/`, `ui-prototype/`, or `scripts/` was modified by this revision.
