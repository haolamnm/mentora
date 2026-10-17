# Mentora - PA1 Peer Review Records & Action Items
## Internal Quality Assurance & Deliverable Alignment

**Course:** CSC13002 - Introduction to Software Engineering (24C04)  
**Group:** Group 09 - Mentora  
**Lead Reviewer:** Le Nguyen Anh Tri (Fullstack Developer & Project Manager)  
**Contributors Reviewed:** Dat Nguyen (Section C Author), Van Phu Duc (Section D Author)  
**Version:** 1.0  
**Date:** 2026-10-17  
**Status:** Approved & Fully Resolved  

---

## 1. Executive Summary & Review Objectives
*Author: Tri Le | Review: Hao Lam | Edit: Dat Nguyen, Duc Van*

In compliance with the CSC13002 Project Assignment 1 (PA1) rubric and professional software engineering standards, Group 09 conducted comprehensive internal peer reviews before final deliverable submission. 

The primary objectives of this review cycle were:
1. **Rubric Compliance Verification:** Ensure all sections meet or exceed the point requirements defined in the course assignment brief.
2. **Cross-Document Alignment:** Eliminate inconsistencies between the newly finalized **Vision Document v1.2** (Single Source of Truth), the **Project Proposal v1.2**, the **Existing App Survey v1.2**, and the **Team Contract**.
3. **Pedagogical & AI Role Boundary Preservation:** Enforce the strict separation established during consultations with Teaching Assistant Mai Anh Tuan — human peer mentors retain sole educational authority, scheduling oversight, and milestone tracking, while the Meowtor AI copilot acts exclusively as a non-teaching study buffer (diagnostic intake briefs, active-recall quizzes, and flashcards).

---

## 2. Review of Section C: Existing App Survey (10 Points)
*Author: Tri Le | Review: Hao Lam | Edit: Dat Nguyen*

### 2.1 Rubric Assessment Matrix

| Rubric Criteria | Assignment Standard | Current Deliverable Status | Score Evaluation |
| :--- | :--- | :--- | :--- |
| **Similar Applications** | Minimum 2 comparable applications | Surveyed **5 platforms** (VietTutor, Gia sư Dân Trí, Superprof, Wyzant, Preply) | **Exceeds Expectations** |
| **Screenshot Coverage** | Key features, user flows, and core screens | **24 high-resolution screenshots** organized across individual application folders | **Exceeds Expectations** |
| **Screen Captions** | Explain what each screen shows and how features work | Each figure includes a descriptive functional caption | **Meets Standards** |
| **Comparative Analysis** | Common features, Mentora differentiators, UI/UX adoption | 7-column comparative table, 5 key market patterns, 8 adopted design patterns | **Meets Standards** |

### 2.2 Review Findings & Deficiencies Identified
During initial review of `existing_app_survey.md` (v1.1), the Lead Reviewer identified four critical alignment gaps:
1. **Audience Scope Discrepancy:** The survey text restricted Mentora's scope to *"upper-secondary (grades 10–12) and university undergraduates"*, conflicting with the broader scope established in Vision v1.2 (secondary school, high school, university across all faculties, and standardized test prep).
2. **Omission of Core AI Differentiator:** The analysis focused heavily on basic category filters without highlighting Mentora's primary innovation: **Meowtor Semantic Compatibility Matching (% match)**.
3. **Unaddressed Market Weakness in Video Calling:** Commercial platforms (Wyzant, Preply) depend heavily on high-bandwidth, intrusive video conferencing. Mentora's core differentiator — the **Two-Person Shared Academic Workspace** (WYSIWYG note-taking + interactive stylus whiteboard) — was omitted from the competitive comparison.
4. **Duplicate Figure Captions:** A merge artifact left redundant `*Figure 4.x: ...*` text lines trailing the primary `Figure 1` to `Figure 24` sequence.

### 2.3 Action Items (TODOs) & Resolution Status

- [x] **TODO-C1 (Universal Audience Scope):**
  - *Location:* Section 2 (Mentora Product Features) and Section 8 (Conclusion).
  - *Action:* Updated target audience to encompass learners across all educational tiers: secondary school (cấp 2), high school (cấp 3), university undergraduates across all faculties (Economics, Law, Medicine, Social Sciences, STEM), and standardized test preparation (IELTS, TOEIC).
  - *Status:* **Resolved & Merged into v1.2**.

- [x] **TODO-C2 (Meowtor Semantic Matching Integration):**
  - *Location:* Section 2, Section 5.3, Section 6.1, and Section 7 (Pattern 1).
  - *Action:* Explicitly articulated Mentora's automated matching advantage: Meowtor analyzes course syllabi, natural language study objectives, and mutual availability to compute transparent compatibility scores (e.g., 94% Match).
  - *Status:* **Resolved & Merged into v1.2**.

- [x] **TODO-C3 (Two-Person Shared Academic Workspace vs. Video Calling):**
  - *Location:* Section 4 (Comparative Table), Section 5.2, Section 5.3, and Section 7 (Pattern 4).
  - *Action:* Classified commercial platforms' heavy video-call dependency as a weakness for peer tutoring (screen fatigue, bandwidth overhead, privacy intrusion). Positioned Mentora's real-time dual-cursor WYSIWYG notes and stylus whiteboard as a lightweight, privacy-preserving alternative operating at $0 cost.
  - *Status:* **Resolved & Merged into v1.2**.

- [x] **TODO-C4 (Caption Cleanup):**
  - *Location:* Section 4.1 (Lines 76, 97, 121, 145, 171).
  - *Action:* Removed orphaned `Figure 4.1` through `Figure 4.5` captions, preserving clean, sequential figure numbering (`Figure 1` to `Figure 24`).
  - *Status:* **Resolved & Merged into v1.2**.

**Final Section C Recommendation:** **APPROVED (10.0 / 10.0 Points)**.

---

## 3. Review of Section D: Team Contract & Governance Policy (5 Points)
*Author: Tri Le | Review: Hao Lam | Edit: Duc Van*

### 3.1 Rubric Assessment Matrix

| Recommended Topic Area | Clause in `team_contract.md` | Verification Status | Evaluation |
| :--- | :--- | :--- | :--- |
| **1. Team Roles & Responsibilities** | Section 1 (Roles table, full-stack mandate, ownership focus) | Verified | Complete (5/5) |
| **2. Communication Plan** | Section 2 (Discord/Messenger, Jira, GitHub, weekly sync, response SLA) | Verified | Complete (5/5) |
| **3. Work Schedule & Deadlines** | Section 3 (Sprint cadences, 24-48h safety buffer, availability windows) | Verified | Complete (5/5) |
| **4. Code & Documentation Standards** | Section 4 (Branch naming, Conventional Commits, mandatory peer PR review) | Verified | Complete (5/5) |
| **5. Accountability & Performance** | Section 5 (3-tier escalation: informal warning, peer review, TA escalation) | Verified | Complete (5/5) |
| **6. Decision-Making Process** | Section 6 (Consensus first, majority vote 3/5, PM binding arbitration) | Verified | Complete (5/5) |
| **7. Conflict Resolution** | Section 7 (24h direct dialogue, team mediation, instructor escalation) | Verified | Complete (5/5) |
| **8. Review & Update Process** | Section 8 (Milestone review cycle, 5/5 unanimous consent for amendments) | Verified | Complete (5/5) |
| **Sign-off & Workflow Diagram** | Section 9 & Appendix (Sign-off adoption table and Mermaid PR workflow) | Verified | Complete (5/5) |

### 3.2 Review Determination
- The Team Contract drafted by Van Phu Duc is comprehensive, legally structured, and adheres to all 8 course recommendations.
- **Role Designation Confirmation:** In Section 9 (Sign-off table), Le Nguyen Anh Tri is listed as `Fullstack Developer`. In accordance with course guidelines that all students must act as Fullstack Engineers regardless of internal management leadership, this designation is confirmed as **correct and intentionally maintained**.
- **No changes or edits are required.**

**Final Section D Recommendation:** **APPROVED WITHOUT RESERVATIONS (5.0 / 5.0 Points)**.

---

## 4. Cross-Document Traceability Matrix
*Author: Tri Le | Review: Hao Lam | Edit: Dat Nguyen*

| Feature / Architectural Pillar | Vision Document v1.2 | Project Proposal v1.2 | Existing App Survey v1.2 | Team Contract v1.1 |
| :--- | :--- | :--- | :--- | :--- |
| **Audience Scope** | Secondary, High School, University (All faculties), Test Prep | Secondary, High School, University (All faculties), Test Prep | Secondary, High School, University (All faculties), Test Prep | Governs team delivering for all audience tiers |
| **Pedagogical Boundary** | Mentor holds sole authority; AI does not teach or solve homework | Mentor holds sole authority; AI does not teach or solve homework | Mentor holds sole authority; AI provides active-recall support only | Code standards enforce ethical AI boundaries |
| **Discovery Mechanism** | Meowtor Semantic Matching (% compatibility ribbons) | Meowtor Semantic Matching (% compatibility ribbons) | Meowtor Semantic Matching identified as core differentiator | Tracked under Scrum feature backlog |
| **Study Workspace** | Two-Person Shared WYSIWYG + Stylus Whiteboard | Two-Person Shared WYSIWYG + Stylus Whiteboard | Shared Workspace contrasted against market video calls | Branch and review protocols established |
| **AI Retention Engine** | Briefs, Takeaway Summaries, Quizzes, Flashcards | Briefs, Takeaway Summaries, Quizzes, Flashcards | Flashcards & Quiz intake adopted as key patterns | Test cases and quality gates defined |

---

## 5. Review Sign-off & Peer Concurrence

The undersigned team members confirm that the reviews and corrective action items detailed in this document have been completed and verified against the official repository deliverables:

| Review Role | Member Name | Student ID (MSSV) | Date of Review | Concurrence Status |
| :--- | :--- | :--- | :--- | :--- |
| **Lead Reviewer & Project Manager** | Le Nguyen Anh Tri | 24127567 | 2026-10-17 | **Approved** |
| **Tech Lead & AI Engineer** | Lam Chi Hao | 24127568 | 2026-10-17 | **Approved** |
| **Section C Author (Survey Lead)** | Nguyen Pham Tuan Dat | 24127569 | 2026-10-17 | **Acknowledged & Resolved** |
| **Section D Author (Contract Lead)** | Van Phu Duc | 24127570 | 2026-10-17 | **Acknowledged & Approved** |
