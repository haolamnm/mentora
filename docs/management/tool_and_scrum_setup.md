# Development Tools & Jira Scrum Setup
## Mentora - Process & Task Management

**Course:** CSC13002 - Introduction to Software Engineering (24C04)  
**Author:** Dat Nguyen  
**Review:** Hao Lam  
**Edit:** Duc Van, Tri Le  
**Version:** 1.1  
**Date:** 2026-10-16

## **1. Tool Stack Overview**

### **1.1 Project Management & Agile Tracking**

- Jira: primary tool for backlog management, sprint planning, issue tracking, and status monitoring.
- Confluence / Markdown documentation: used for project records, meeting notes, requirements, and technical docs.
- GitHub Projects or issue boards: optional visual tracking for repository tasks and milestones.

### **1.2 Communication & Collaboration**

- Messenger: daily communication, quick coordination, and team discussions.
- Google Meet: online meetings, sprint reviews, and stakeholder discussions.
- Shared documents and file storage: used for project files, meeting outputs, and documentation.

### **1.3 Development Environment**

- VS Code: main IDE for writing, debugging, and managing source code.
- Git + GitHub: version control, branch management, pull requests, and code review.
- Next.js (JavaScript/TypeScript) for the web application, with Node.js tooling.
- Supabase (PostgreSQL) for the database and authentication, including Google OAuth.
- Google Gemini Flash REST API for the AI features, with cached fallbacks.
- Python for utility scripts such as the documentation compiler.

> Confirm these choices against the architecture document and update if the team changes the stack.

### **1.4 Documentation & Reporting**

- Markdown files in the repository: requirement specs, plans, reports, and technical documentation.
- Project weekly reports: used to document progress, blockers, and action items.
- Test documents (`test_plan.md`, `test_cases.md`, `test_reports.md`): maintained by the testers and linked to Jira items.

## **2. Jira Scrum Setup**

### **2.1 Scrum Roles**

- Product Owner: defines product requirements, priorities, and acceptance criteria for Mentora.
- Scrum Master: facilitates sprint activities, removes blockers, and keeps the team aligned with Scrum practices.
- Development Team: implements features, fixes issues, and delivers sprint goals.
- Stakeholders / Course Instructor: review sprint outcomes and provide academic feedback when needed.

### **2.2 Sprint Structure**

- Sprint duration: 2 weeks.
- Sprint planning: select prioritized backlog items and define the sprint goal.
- Daily stand-up: quick check-in on progress, blockers, and next actions.
- Sprint review: demonstrate completed work and collect feedback.
- Sprint retrospective: identify improvements for the next iteration.

### **2.3 Backlog and Prioritization**

The project backlog is managed in Jira using user stories, tasks, and bugs. Each item must have:

- a clear title and business value
- acceptance criteria
- assigned owner
- priority level (High, Medium, Low)
- sprint target when relevant

This keeps the team focused on the most valuable features first and supports continuous delivery during the semester.

### **2.4 Jira Workflow**

The team uses the following Jira workflow statuses:

- Backlog
- To Do
- In Progress
- In Review
- Done

The workflow ensures every task moves from requirement discussion to implementation, validation, and final closure.

### **2.5 Definition of Done**

A task is considered complete only when:

- the work is implemented and tested
- the outcome matches the acceptance criteria
- related documentation is updated if necessary
- the task is reviewed before moving to Done

This ensures quality, traceability, and consistency across sprints.

### **2.6 Example Scrum Task Board**

| Jira ID | Task Title | Story/Goal | Priority | Assignee | Status | Sprint |
|--------|------------|------------|----------|----------|--------|--------|
| MNT-101 | Define project scope and requirements | Prepare core user requirements | High | Dat Nguyen | Done | Sprint 1 |
| MNT-102 | Create UI wireframes | Design user flows for the tutoring platform | High | Hao Lam | In Progress | Sprint 1 |
| MNT-103 | Build login and registration page | Support account creation and sign-in | High | Tri Le | To Do | Sprint 2 |
| MNT-104 | Implement tutor matching logic | Match students with suitable tutors | Medium | Duc Van | Backlog | Sprint 2 |
| MNT-105 | Create project documentation | Maintain technical and management documentation | Medium | Dat Nguyen | In Review | Sprint 1 |
| MNT-106 | Conduct testing and bug fixing | Validate functionality and resolve issues | High | Team | To Do | Sprint 2 |
| MNT-107 | Add mentor homework assignment flow | Allow mentors to assign tasks and monitor progress | High | Dat Nguyen | To Do | Sprint 2 |
| MNT-108 | Implement reminder and schedule management | Send deadline alerts and support weekly study planning | High | Hao Lam | To Do | Sprint 2 |
| MNT-109 | Define AI guidance guardrails | Ensure AI guides learning (Socratic, no direct answers, no homework or exam solving) without replacing mentor teaching | High | Tri Le | Backlog | Sprint 3 |
| MNT-110 | Implement slot publishing and booking with atomic locking | Prevent double booking; support cancel and reschedule | High | Hao Lam | To Do | Sprint 2 |
| MNT-111 | Build student homework view and submission | Let students see assigned tasks, deadlines, and submit work | High | Tri Le | To Do | Sprint 2 |
| MNT-112 | Write test plan, test cases, and test report template | Prepare testing for Mentora features | High | Dat Nguyen | In Review | Sprint 2 |

### **2.7 Scrum Working Rules**

- Every task should have a clear title and goal.
- Each task should be assigned to one team member.
- Priorities are classified as High, Medium, or Low.
- Tasks should be split into smaller deliverables when necessary.
- Completed tasks must be validated before being marked as Done.

## **3. Git Conventions**

### **3.1 Branch Naming**

Use descriptive branch names based on the work type:

- feature/login-page
- feature/tutor-matching
- bugfix/auth-error
- hotfix/production-issue
- docs/project-plan

### **3.2 Commit Message Format**

Use a consistent commit style:

- feat: add new feature
- fix: resolve a bug
- docs: update project documentation
- refactor: restructure code without changing behavior
- test: add or fix tests

### **3.3 Pull Request Guidelines**

- Open a pull request for every significant change.
- Add a clear title and summary of the update.
- Include relevant screenshots or diagrams when helpful.
- Request review from at least one teammate before merging.
- Merge only after checking for conflicts and verifying the change.

### **3.4 Code Review & Collaboration**

- Keep commits small and focused.
- Do not push directly to the main branch without review.
- Resolve merge conflicts before final approval.
- Update related documentation when implementation changes behavior or requirements.

### **3.5 Versioning Practice**

- Use the main branch for stable production-ready code.
- Use feature branches for active development.
- Tag important milestones if needed for project checkpoints or demo releases.

## **4. Summary**

The Mentora team follows a simple Agile workflow using Jira for sprint planning and GitHub for source control and review. This setup ensures clear responsibilities, consistent documentation, and a predictable software delivery cycle while maintaining collaboration and accountability across the team. In addition, the backlog also includes key Mentora features such as mentor-assigned homework, reminder and schedule management, and AI guidance rules that support learning without replacing the mentor.