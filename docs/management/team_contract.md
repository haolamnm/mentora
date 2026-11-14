# Team Contract & Governance Policy
Performed: Van Phu Duc (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex
## Group 09 - Mentora
Performed: Van Phu Duc (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

**Course:** CSC13002 - Introduction to Software Engineering (24C04)
**Author:** Van Phu Duc
**Review:** Lam Chi Hao
**Edit:** Nguyen Pham Tuan Dat, Le Nguyen Anh Tri, Nguyen Minh Duc
**Status:** Approved
**Date:** 2026-10-17
**Effective:** 2026-10-17 to 2026-12-31

---

## Detailed Contract Provisions
Performed: Van Phu Duc (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

### 1. Team Roles and Responsibilities
Performed: Van Phu Duc (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Source attribution retained from the prior version: Author: Van Phu Duc · Review: Lam Chi Hao · Edit: Le Nguyen Anh Tri

Due to course requirements and project scope, **all team members act as Full-Stack Engineers**. Individual leadership focus areas are defined below to set primary ownership:

| Team Member | Primary Role / Focus Area | Key Responsibilities & Expectations |
| :--- | :--- | :--- |
| **Le Nguyen Anh Tri** | **Full-Stack Developer** | Coordinate milestones and team decisions; lead product vision, UI design, and frontend prototype; review sprint progress and unblock work. |
| **Nguyen Minh Duc** | **Full-Stack Developer** | Lead personas and use cases; implement and test user-facing workflows across frontend and backend; review requirements against the product vision. |
| **Lam Chi Hao** | **AI Engineer & Tech Lead** | Lead architecture and Meowtor AI design; maintain repository and documentation build workflow; integrate, review, and test cross-cutting changes. |
| **Nguyen Pham Tuan Dat** | **Data Engineer & Tester** | Lead existing-app research and Jira task records; contribute data design, test cases, and verification evidence; keep process documentation aligned with actual work. |
| **Van Phu Duc** | **Data Engineer & Tester** | Lead the team contract and project-plan drafts; contribute data design, test planning, and quality review; track risks and delivery commitments. |

*Note: While primary owners lead their respective domain design, all members contribute actively to frontend, backend, and testing implementation across the project lifecycle. The Tech Lead (Hao) owns architecture decisions and final arbitration; process governance is shared by the whole team.*

---

### 2. Communication Plan
Performed: Van Phu Duc (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Source attribution retained from the prior version: Author: Van Phu Duc · Review: Nguyen Minh Duc · Edit: Nguyen Pham Tuan Dat

* **Primary Communication Channels:**
  * **Discord/Messenger:** Daily task updates, asynchronous Q&A, rapid discussions.
  * **Jira:** Task assignment, sprint backlogs, task estimation, and issue status tracking.
  * **GitHub:** Version control, pull request (PR) reviews, and code-level comments.
* **Meeting Schedule:**
  * **Weekly Sync:** Every week on a weekday evening (around **20:00**, via Discord / Google Meet). The exact slot is confirmed at each sprint retrospective and recorded in the Weekly Reports. Purpose: evaluate progress, address blockers, update Jira, and assign tasks for the next sprint.
  * **Ad-hoc Syncs:** Brief 15-minute alignment meetings prior to key milestone deadlines.
* **Response Time SLA:**
  * **Standard Inquiries:** Response required within **4 hours** during regular hours (8:00 AM – 10:00 PM).
  * **Urgent / Blocker Notifications:** Response required within **1 hour** when tagged with `@here` or `@channel`.
* **Governance References:** Decision-making and conflict-resolution protocols required by the course are detailed in Sections 6 and 7.

---

### 3. Work Schedule and Deadlines
Performed: Van Phu Duc (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Source attribution retained from the prior version: Author: Van Phu Duc · Review: Lam Chi Hao · Edit: Le Nguyen Anh Tri

* **Sprint Organization:** Each project assignment (PA1 through PA5) is one sprint of approximately 2–3 weeks, with one planning meeting, two Scrum meetings during the sprint, and one review meeting. PA1 work ran from 2026-10-01 through the 2026-10-16 submission; the initial Jira board was set up late, on 2026-10-15, so its active PA1 sprint dates and historical issue timestamps do not establish when earlier work began. Plan subsequent PA sprints in Jira before work starts.
* **Buffer Policy:** Internal completion targets are set **24 to 48 hours prior** to official course submission deadlines to ensure adequate time for cross-testing, integration, and document compilation.
* **Availability Windows:**
  * Primary development hours: Weekday Evenings (19:00 – 23:00) and Weekends.
  * Planned absences must be posted in the primary chat at least **24 hours in advance**.
* **Contingency Strategy:** If a member encounters blockers threatening a target deadline, they must immediately inform the group to allow task redistribution among available full-stack members.
* **Milestone Windows (Approximate):** The following table gives the expected sprint windows for the remaining assignments. Exact dates are confirmed at each sprint planning meeting and recorded in the Weekly Reports.

  | Assignment | Approx. Window | Status |
  | :--- | :--- | :--- |
  | PA1 | 2026-10-01 to 2026-10-16 | Completed |
  | PA2 | 2026-10-17 to 2026-11-06 | *TBD — confirmed at sprint planning* |
  | PA3 | 2026-11-07 to 2026-11-27 | *TBD — confirmed at sprint planning* |
  | PA4 | 2026-11-28 to 2026-12-18 | *TBD — confirmed at sprint planning* |
  | PA5 | 2026-12-19 to 2026-12-31 | *TBD — confirmed at sprint planning* |

---

### 4. Code and Documentation Standards
Performed: Van Phu Duc (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Source attribution retained from the prior version: Author: Lam Chi Hao · Review: Le Nguyen Anh Tri · Edit: Nguyen Minh Duc

* **Tooling & Coding Conventions:**
  * **Languages:** TypeScript (frontend — Next.js 16 / React 19 / Tailwind CSS 4) and Python 3.14 (backend — FastAPI + Pydantic v2), consistent with the Software Architecture Document.
  * **Formatters & Linters:** ESLint + Prettier + EditorConfig for TS/JS; Ruff for Python. Lint and format checks must pass before a PR is merged.
  * **Naming Conventions:** PascalCase for React components and types, camelCase for variables and functions, snake_case for Python modules and functions, SCREAMING_SNAKE_CASE for constants.
  * **Style Guide:** Follow framework defaults (Next.js ESLint config, PEP 8). Disabling lint rules requires a reviewer-approved justification in the PR.
* **Version Control Protocol:**
  * **Branch Structure:** Use `feature/<feature-name>`, `fix/<bug-name>`, `docs/<doc-name>`, `chore/<task-name>`, or `hotfix/<bug-name>` (e.g., `feature/tutor-search`, `feature/ai-quiz-generator`).
  * **Commit Standards:** Strictly adhere to Conventional Commits (e.g., `feat:`, `fix:`, `docs:`, `refactor:`, `chore:`).
* **Code Review Procedure:**
  * Direct commits to `main` are **strictly forbidden**.
  * Every Pull Request (PR) must be reviewed and approved by **at least 1 peer** prior to merging into `main`.
  * An author may not approve their own PR.
* **Documentation & Testing Requirements:**
  * REST APIs, schema definitions, and major technical decisions must be kept up-to-date in the team repository/wiki, following the documentation templates and the `/docs` folder structure (`management/`, `requirements/`, `analysis-and-design/`, `test/`).
  * Feature branches must include relevant unit or integration tests before PR creation.
* **Definition of Done:** A task is complete only when (1) the code is implemented, (2) tests pass, (3) at least one peer approves the PR, and (4) related documentation and the Jira ticket are updated.

---

### 5. Accountability and Performance
Performed: Van Phu Duc (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Source attribution retained from the prior version: Author: Van Phu Duc · Review: Nguyen Pham Tuan Dat · Edit: Le Nguyen Anh Tri

* **Performance Indicators:**
  * Timely ticket resolution on Jira.
  * Punctual attendance and active participation in weekly meetings.
  * Equitable contribution across code (PRs) and documentation outputs.
* **Underperformance Protocol:**
  1. **First Warning:** Informal conversation in team chat for any unannounced absence or missed milestone.
  2. **Peer Review:** Internal team meeting to evaluate operational obstacles and adjust task allocation.
  3. **Formal Escalation:** Escalation to teaching assistants or instructors if inactivity or non-responsiveness persists for more than **3 consecutive days**.
* **Consequences for Not Adhering to the Contract:** The following measures apply progressively and are recorded in the Weekly Report:
  * A **documented warning** in the Weekly Report for a missed milestone or unannounced absence.
  * **Deduction of the member's contribution share** in the sprint, reflected in the peer-evaluation record.
  * A **peer-review note** describing the outstanding work, with tasks reassigned to active full-stack members.
  * A **proposal to the TA/instructor** to remove or exclude the member from the group for repeated, unresolved inactivity.
  * Any artifact (code or document) that is incomplete or not reviewed is not counted toward the offending member's contribution.

---

### 6. Decision-Making Process
Performed: Van Phu Duc (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Source attribution retained from the prior version: Author: Van Phu Duc · Review: Lam Chi Hao · Edit: Nguyen Minh Duc

* **Consensus First:** Architectural choices, technology selection, and scope alterations are discussed openly to achieve consensus.
* **Majority Voting:** If consensus is not reached, decisions are decided by a **Majority Vote** (minimum 3 out of 5 votes).
* **Final Determination:** In cases of deadlocks or tie votes regarding project timelines and assignment compliance, the Tech Lead (**Hao**) holds the final binding decision.

---

### 7. Conflict Resolution
Performed: Van Phu Duc (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Source attribution retained from the prior version: Author: Van Phu Duc · Review: Nguyen Pham Tuan Dat · Edit: Le Nguyen Anh Tri

1. **Direct Dialogue:** Affected individuals must attempt to resolve disagreements via direct communication within 24 hours.
2. **Team Mediation:** Unresolved disputes are brought to a full team session for structured discussion and resolution based on project goals.
3. **Instructor Escalation:** If internal resolution cannot be achieved, the team will seek advice and arbitration from the TA or Course Instructor.

---

### 8. Review and Update Process
Performed: Van Phu Duc (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Source attribution retained from the prior version: Author: Van Phu Duc · Review: Lam Chi Hao · Edit: Nguyen Minh Duc

* **Living Document:** This Team Contract will adapt dynamically to team dynamics and course evolution.
* **Review Schedule:** Mandatory contract review will take place after every major course milestone (e.g., PA1 completion, mid-term submission).
* **Amendment Protocol:** Modifications to roles, protocols, or schedules require a **simple majority (3 out of 5 votes)** from the team members.
* **Inactive Members:** A member who is inactive or non-responsive for more than **3 consecutive days** (see Section 5) is excluded from the quorum, and amendments require at least 3 votes from the active members.

---

### 9. Academic Integrity and Anti-Plagiarism
Performed: Van Phu Duc (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Source attribution retained from the prior version: Author: Van Phu Duc · Review: Lam Chi Hao · Edit: Nguyen Pham Tuan Dat

All deliverables (documents and source code) must be the team's own work or properly attributed.
* **No Plagiarism:** Do not copy text, code, diagrams, or data from the internet, other teams, or previous semesters without explicit citation. Paraphrased content must be referenced as well.
* **Citation Standard:** External sources must be cited consistently (author, title, URL/DOI, access date). Referenced repositories or code snippets must be linked in the PR description.
* **Licensing:** Third-party libraries and assets must use compatible licenses (e.g., MIT, Apache-2.0), and required attribution notices must be preserved.
* **AI Assistance:** AI tools are used only as assistants in accordance with the FIT-HCMUS guidelines and the team's `ai_usage_appendix.md`. All AI-generated output must be reviewed, verified, and edited by a human before use; submitting raw AI output as the team's own work is forbidden, and the AI interaction log must be maintained.
* **Self-Plagiarism:** Reusing the team's own material across assignments must be declared and clearly referenced.
* **Enforcement:** Any confirmed violation is escalated to the TA/instructor, and the offending artifact is not counted for credit (zero score) for the responsible member(s).

---

### 10. Sign-off & Adoption
Performed: Van Phu Duc (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Source attribution retained from the prior version: Author: Van Phu Duc · Review: Lam Chi Hao · Edit: Le Nguyen Anh Tri

This contract was adopted with simple majority (3/5) team consent and signed at the Sprint 1 Retrospective on **2026-10-17**. It is effective from that date under the majority rule in Section 8.

| Full Name | Role in Contract |
| :--- | :--- |
| Le Nguyen Anh Tri | Full-Stack Developer |
| Nguyen Minh Duc | Full-Stack Developer |
| Lam Chi Hao | AI Engineer & Tech Lead |
| Nguyen Pham Tuan Dat | Data Engineer & Tester |
| Van Phu Duc | Data Engineer & Tester |

---

## Appendix: Task Lifecycle Workflow
Performed: Van Phu Duc (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

### Workflow Diagram
Performed: Van Phu Duc (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

```mermaid
flowchart TD
    classDef startEnd fill:#2B4C7E,stroke:#1B2A4A,stroke-width:2px,color:#FFFFFF;
    classDef process fill:#C87D55,stroke:#8B4E2B,stroke-width:2px,color:#FFFFFF;
    classDef decision fill:#6C5B7B,stroke:#352D39,stroke-width:2px,color:#FFFFFF;
    classDef success fill:#4A7C59,stroke:#2D5036,stroke-width:2px,color:#FFFFFF;

    Start(["Task / Feature Assigned"])
    Branch["Create Branch<br/>feature/fix/docs/chore/hotfix/…"]
    Start --> Branch

    Dev["Development and Unit Testing"]
    Branch --> Dev

    Commit["Commit Code<br/>Conventional Commits (feat/fix/docs/refactor/chore/…)"]
    Dev --> Commit

    InternalDeadline{"Internal Deadline<br/>(24-48h Buffer)"}
    Commit --> InternalDeadline

    InternalDeadline -- "On Track" --> PR["Submit Pull Request to main"]
    InternalDeadline -- "Delayed / Blocked" --> Notify["Notify Team Immediately<br/>Reallocate Full-Stack Tasks"]
    Notify --> PR

    Review{"Peer Review<br/>(Requires 1 or more Approvals)"}
    PR --> Review

    Review -- "Changes Requested" --> Dev
    Review -- "Approved" --> Merge["Merge PR into main"]

    Jira["Update Jira Ticket and Documentation"]
    Merge --> Jira

    Done(["Task Completed"])
    Jira --> Done

    class Start,Done startEnd
    class Branch,Dev,Commit,PR,Notify,Jira process
    class InternalDeadline,Review decision
    class Merge success
```
