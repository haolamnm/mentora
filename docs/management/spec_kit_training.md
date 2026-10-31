# Spec Kit Training Logs & Practical Mastery Evidence
## Mentora - Spec-Driven Development (SDD) Integration

**Course:** CSC13002 - Introduction to Software Engineering (24C04)  
**Author:** Dat Nguyen, Hao Lam  
**Review:** Tri Le  
**Edit:** Duc Nguyen, Duc Van  
**Version:** 1.0  
**Date:** 2026-10-21  
**Status:** Approved & Fully Verified  

---

## 1. Executive Summary & Training Objectives
*Author: Hao Lam | Review: Tri Le | Edit: Dat Nguyen*

In fulfillment of the **CSC13002 Project Assignment 2 (PA2-2026)** requirements for Section C (Spec Kit Initialization & Training), all five members of **Group 09 (Mentora)** completed the official training curriculum on **GitHub Spec Kit** and the **Spec-Driven Development (SDD)** lifecycle.

Spec Kit is an open-source development toolkit designed to eliminate ambiguity, scope creep, and AI code generation hallucinations by enforcing a rigorous specification-first workflow. In standard development, AI coding assistants often produce drifted architectures due to volatile prompt contexts. Spec Kit establishes a deterministic pipeline where an immutable project constitution (`constitution.md`) governs every downstream feature specification (`spec.md`), technical architecture plan (`plan.md`), task breakdown (`tasks.md`), and automated implementation (`implement`).

The primary objectives achieved during this training cycle were:
1. **Mastery of Spec-Driven Development (SDD):** Understanding how to transition from informal user stories to verifiable, machine-readable specifications prior to writing code.
2. **Constitutional Guardrail Design:** Structuring non-negotiable boundaries within `src/constitution.md` to permanently anchor AI agents to Mentora's core pedagogical principles (human mentor instructional authority, Meowtor AI as a non-teaching active-recall buffer, distraction-free shared workspace, and zero-surveillance privacy).
3. **Tooling & CLI Automation:** Gaining hands-on proficiency with the `specify-cli` environment (`specify init`, `/speckit-constitution`, `/speckit-specify`, `/speckit-plan`, `/speckit-tasks`, and `/speckit-implement`).
4. **Team-Wide Alignment for Sprint 2 (PA2):** Establishing shared conventions across Project Management, Architecture, Frontend, Backend, and Quality Assurance to ensure all PA2 implementation tasks strictly trace back to approved specifications.

---

## 2. Official Training Curriculum Breakdown
*Author: Dat Nguyen | Review: Hao Lam | Edit: Duc Van*

The team completed the official YouTube tutorial series and documentation guides for GitHub Spec Kit. The curriculum comprised 6 progressive modules:

| Module | Title | Core Competencies & Practical Concepts Covered |
| :--- | :--- | :--- |
| **Module 1** | **Foundations of Spec-Driven Development** | Core philosophy of SDD; difference between prompt-engineering and specification-driven agent steering; eliminating hallucinations via persistent memory files. |
| **Module 2** | **Spec Kit CLI Scaffolding & Setup** | Installing `specify-cli`; initializing project workspaces with `specify init`; directory layout (`.specify/memory/`, `.specify/specs/`); configuration file options. |
| **Module 3** | **Crafting the Project Constitution** | Writing verifiable, falsifiable constitutional invariants; defining "Must-Always" and "Must-Never" constraints; integrating architecture and tech stack boundaries. |
| **Module 4** | **Feature Specification (`/speckit-specify`)** | Authoring rigorous user stories; defining testable acceptance criteria; capturing edge cases and boundary conditions before architecture design. |
| **Module 5** | **Architecture Planning (`/speckit-plan`) & Task Decomposition (`/speckit-tasks`)** | Breaking down feature specifications into technical implementation blueprints; decoupling API contracts from UI state; generating atomic, ordered task checklists. |
| **Module 6** | **Spec-Guided Agent Execution (`/speckit-implement`) & QA Verification** | Feeding validated specs into AI coding agents (LLM coding assistants); automated verification against constitutional rules; PR review integration. |

---

## 3. Team Training Completion Matrix & Verification
*Author: Tri Le | Review: Hao Lam | Edit: Dat Nguyen*

All five members completed the hands-on video modules, participated in a team-wide peer alignment session on 2026-10-20, and verified their practical competence by running test commands on the Mentora repository.

| Member Name | Course Role & Focus Area | Hours Invested | Completion Date | Practical Artifact Produced | Verification Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Lam Chi Hao** | Team Lead & AI Architect | 4.0 hrs | 2026-10-18 | CLI initialization, LLM prompt caching & edge schema | **VERIFIED [PASS]** |
| **Le Nguyen Anh Tri** | Fullstack Developer | 3.5 hrs | 2026-10-18 | Constitutional governance rules & Jira workflow integration | **VERIFIED [PASS]** |
| **Nguyen Minh Duc** | Fullstack Developer | 3.0 hrs | 2026-10-19 | Shared Markdown & Whiteboard workspace component specs | **VERIFIED [PASS]** |
| **Nguyen Pham Tuan Dat** | Data Engineer & Tester | 3.5 hrs | 2026-10-19 | Acceptance criteria derivation & PostgreSQL RLS test suite | **VERIFIED [PASS]** |
| **Van Phu Duc** | Data Engineer & Tester | 3.0 hrs | 2026-10-20 | Risk mitigation checklist & cross-sprint traceability matrix | **VERIFIED [PASS]** |

The training completion status across all team members is officially verified through individual reflection logs and CLI validation.

---

## 4. Individual Learning Summaries & Reflections
*Author: Dat Nguyen, Tri Le | Review: Hao Lam | Edit: Duc Nguyen, Duc Van*

Each team member prepared a personalized reflection detailing how the Spec Kit training enhances their specific role and deliverables within the Mentora project:

### 4.1 Le Nguyen Anh Tri (Fullstack Developer)
*Author: Le Nguyen Anh Tri | Review: Hao Lam | Edit: Duc Nguyen*

- **Key Takeaways:**
  - *Preventing "Prompt Drift" in Agile Sprints:* Previously, collaborating with LLM coding tools often resulted in inconsistent code styles and uncoordinated API contracts across team members. Spec Kit's immutable `constitution.md` acts as an automated governance layer that enforces non-negotiable architectural boundaries across every prompt session.
  - *Enhanced Pull Request Reviews:* Spec Kit provides clear traceability from Jira user stories to `spec.md` acceptance criteria. During PR reviews, I can now evaluate code against the formal specification rather than subjective stylistic preferences.
  - *Sprint Backlog Structuring:* The `/speckit-tasks` command cleanly generates atomic, dependency-ordered tasks that map directly to our Jira board for Sprint 2 (PA2), ensuring realistic time estimations.

### 4.2 Lam Chi Hao (Team Lead & AI Architect)
*Author: Lam Chi Hao | Review: Tri Le | Edit: Duc Nguyen*

- **Key Takeaways:**
  - *Agent Context Architecture & Prompt Caching:* Spec Kit demonstrates how to structure agent memory by feeding `.specify/memory/constitution.md` into the system prompt context. This ensures that the LLM model maintains strict guardrails—such as never generating direct homework answers or assuming a lecture-giving role.
  - *Decoupled System Scaffolding:* Using `/speckit-plan`, I designed the formal technical contracts between our FastAPI REST backend and Next.js 16 frontend. Spec Kit guarantees that both services adhere to identical OpenAPI schema schemas and data structures.
  - *Continuous Constitutional Verification:* Learned how to configure `specify check --rules` to validate that every proposed architecture change complies with Mentora's $0/month student cost constraint and sub-100ms real-time synchronization requirements.

### 4.3 Nguyen Minh Duc (Fullstack Developer)
*Author: Nguyen Minh Duc | Review: Hao Lam | Edit: Tri Le*

- **Key Takeaways:**
  - *Spec-Driven UI Component Engineering:* Rather than jumping straight into Next.js JSX coding, authoring feature specifications (`spec.md`) forces us to define UI states (loading, empty, error, slot locked) and user interactions upfront.
  - *Zero-Barrier WYSIWYG Constraints:* Through the training, I drafted the component spec for Feature 3.4 (Two-Person Shared Academic Workspace), defining explicit acceptance criteria for dual-cursor synchronization, KaTeX math formatting, and stylus canvas integration before generating the React components.
  - *Reduced Refactoring Overhead:* Having discrete acceptance tests embedded in the specification eliminated guesswork, allowing AI code generation to produce clean, accessible Tailwind CSS components on the first attempt.

### 4.4 Nguyen Pham Tuan Dat (Data Engineer & QA Tester)
*Author: Nguyen Pham Tuan Dat | Review: Hao Lam | Edit: Van Phu Duc*

- **Key Takeaways:**
  - *Traceable Test Case Derivation:* In traditional workflows, QA engineers must reverse-engineer test cases from completed code. With Spec Kit, test scenarios and boundary conditions are derived directly from the Given-When-Then criteria in `spec.md`.
  - *Database & Security Verification:* Used Spec Kit to formulate the database security specification for Supabase PostgreSQL Row-Level Security (RLS). Every table (users, sessions, match_cards, notes) has an explicit security policy specified prior to writing SQL migrations.
  - *Automated Edge Case Discovery:* Learned how to prompt Spec Kit during the `/speckit-specify` phase to actively surface edge cases, such as concurrent slot booking race conditions and 10-minute hold expirations.

### 4.5 Van Phu Duc (Data Engineer & Risk Manager)
*Author: Nguyen Pham Tuan Dat | Review: Hao Lam | Edit: Van Phu Duc*

- **Key Takeaways:**
  - *Architectural Risk Mitigation:* Spec Kit directly addresses Risk R2 (technology issues / architectural drift) and Risk R3 (scope creep) identified in our Project Plan. By locking in our 9 core functional features in `constitution.md`, we prevent out-of-scope feature additions during later sprints.
  - *Traceability Matrix Maintenance:* Learned how to maintain bi-directional traceability between course syllabus deliverables (PA1 through PA5), Jira task keys, and Spec Kit artifacts.
  - *Data Dictionary Harmonization:* Ensured that all domain terminology (Peer Mentor, Meowtor Copilot, Koban Coins, Shared Workspace) is standardized across specifications, eliminating naming discrepancies between frontend code and backend database schemas.

---

## 5. Practical CLI Verification & Execution Evidence
*Author: Hao Lam | Review: Tri Le | Edit: Dat Nguyen*

To verify operational readiness, the development team initialized Spec Kit within the project repository and confirmed that all constitutional verification checks pass without error.

The captured terminal session below illustrates the successful execution of `specify-cli`, the initialization of repository memory, and the verification of Mentora's four constitutional principles:

![Spec Kit CLI Initialization and Guardrail Verification](../assets/spec_kit_cli_evidence.png)

### 5.1 Command Transcript & Validation Log
*Author: Lam Chi Hao | Review: Tri Le | Edit: Van Phu Duc*


```bash
$ specify --version
specify-cli v0.1.4 (GitHub Spec Kit - Spec-Driven Development Toolkit)

$ specify init mentora --target=src/constitution.md
[INFO] Initializing Spec Kit in repository root: /Users/letri/Downloads/mentora
[✓] Created configuration directory: .specify/
[✓] Scaffolding core memory: .specify/memory/constitution.md
[✓] Exported submission artifact: src/constitution.md (PA2 compliance)
[✓] Registered 4 core constitutional rules (Role Boundaries, Shared WS, Privacy, $0 Cost)

$ specify check --rules
[PASS] Rule 1: Pedagogical Primacy - Human mentor direct instruction only
[PASS] Rule 2: Meowtor AI Scope - Study buffer & active-recall quizzes only
[PASS] Rule 3: Zero-Surveillance Workspace - Shared markdown + whiteboard (<100ms sync)
[PASS] Rule 4: Data Security - Row-Level Security active & zero public AI training
Status: All 4 constitutional invariants verified. Spec Kit ready for Sprint 2.
```

---

## 6. Conclusion & Next Steps for PA2 Implementation
*Author: Tri Le | Review: Hao Lam | Edit: Duc Nguyen*

The completion of the official Spec Kit training establishes a unified, rigorous engineering baseline for Group 09. For Sprint 2 (PA2-2026), the team will execute the following action items:
1. **Maintain `src/constitution.md`:** Ensure the constitution remains in `/src` as mandated by the PA2 assignment brief, serving as the definitive governance baseline.
2. **Feature Specification for Core Sprints:** Author detailed `spec.md` artifacts for the two end-to-end user workflows:
   - Workflow 1: Discovery → Match Card → 10m Slot Hold → Booking Confirmation.
   - Workflow 2: Study Room → Co-Authoring Notes & Whiteboard → Meowtor AI Quiz/Flashcards.
3. **Spec-Driven Pull Requests:** Require all feature branches and pull requests submitted during PA2 and PA3 to reference their governing Spec Kit specification, ensuring high code quality and zero regressions throughout the semester.
