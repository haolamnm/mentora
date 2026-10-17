# Development Tools & Jira Scrum Setup
## Mentora - Process & Task Management

**Course:** CSC13002 - Introduction to Software Engineering (24C04)  
**Author:** Dat Nguyen, Hao Lam  
**Review:** Hao Lam  
**Edit:** Tri Le, Duc Van  
**Version:** 1.2  
**Date:** 2026-10-16  

---

## 1. Tools Used for PA1
*Author: Hao Lam | Review: Dat Nguyen | Edit: Tri Le*

| Tool | Purpose | Verifiable evidence |
| :--- | :--- | :--- |
| Jira Cloud | Record one PA per sprint, task owners, status, and follow-up work | [SCRUM board](https://clc-team-eg19w8mh.atlassian.net/jira/software/projects/SCRUM/boards/1) and the linked issues below |
| Git and GitHub | Version the Markdown, PDF, scripts, and reviews | [Mentora repository](https://github.com/haolamnm/mentora), [merged PA1 submission PR #1](https://github.com/haolamnm/mentora/pull/1), and [Git log](https://github.com/haolamnm/mentora/commits/main/) |
| Messenger and Google Meet | Coordinate day-to-day work and hold sprint meetings | [Week 1 report](weekly_reports/2026-10-07_W1.md) and [Week 2 report](weekly_reports/2026-10-14_W2.md); these are team-written meeting records, not independent attendance proof |
| Markdown and PDF build scripts | Keep the source documents and generated submission files together | [Build script](../../scripts/build_docs.sh) and [PDF converter](../../scripts/md2pdf.py) |

Moodle submission, class announcement access, and each member's AI coding account must be evidenced separately; this repository does not establish those accounts or the final Moodle upload.

## 2. One PA per Sprint
*Author: Hao Lam | Review: Dat Nguyen | Edit: Duc Van*

PA1 is one course sprint, approximately 2026-10-01 through the 2026-10-16 submission. The [PA1 assignment](../pa1/pa1-2026.md) calls for one planning meeting, two Scrum meetings during the sprint, and one review. The [meeting minutes](weekly_reports.md) record planning on 2026-10-02, Scrum meetings on 2026-10-07 and 2026-10-12, and a review on 2026-10-14. Attendance and timing are team-reported; the two individual weekly reports do not separately document the October 12 meeting.

The Jira board was set up on 2026-10-15, after much of the PA1 work. Its active sprint, [PA1 - Docs and Submission](https://clc-team-eg19w8mh.atlassian.net/jira/software/projects/SCRUM/boards/1), currently runs 2026-10-15 to 2026-10-29. That Jira date range is a late tracking and cleanup window, not proof that the earlier work was planned in Jira. Earlier references to `MEN-1` through `MEN-9` and an October 2 Jira setup in the meeting minutes do not match the current board records. For PA2 onward, create the one corresponding Jira sprint before work starts and use the course's approximate 2–3 week cadence.

## 3. PA1 Deliverables and Evidence
*Author: Hao Lam | Review: Dat Nguyen | Edit: Duc Nguyen*

The completed PA1 deliverables are linked to their Jira tasks and merged GitHub pull requests below.

| Jira issue | Contributor | Verified work and outcome |
| :--- | :--- | :--- |
| [SCRUM-1](https://clc-team-eg19w8mh.atlassian.net/browse/SCRUM-1) | Tri Le | Vision Document and product proposal; [PR #2](https://github.com/haolamnm/mentora/pull/2) merged 2026-10-15. |
| [SCRUM-5](https://clc-team-eg19w8mh.atlassian.net/browse/SCRUM-5) | Hao Lam | Repository and documentation build workflow; [PR #1](https://github.com/haolamnm/mentora/pull/1) merged 2026-10-14. |
| [SCRUM-6](https://clc-team-eg19w8mh.atlassian.net/browse/SCRUM-6) | Duc Nguyen | Personas and use cases; [PR #4](https://github.com/haolamnm/mentora/pull/4) merged 2026-10-16. |
| [SCRUM-7](https://clc-team-eg19w8mh.atlassian.net/browse/SCRUM-7) | Duc Van | Team contract draft; [PR #3](https://github.com/haolamnm/mentora/pull/3) merged 2026-10-15. All five members approved the subsequent responsibility and process amendments on 2026-10-16. |
| [SCRUM-8](https://clc-team-eg19w8mh.atlassian.net/browse/SCRUM-8) | Hao Lam | Weekly reports and architecture document; [PR #1](https://github.com/haolamnm/mentora/pull/1) merged 2026-10-14. |

Tasks for members without Jira access remain unassigned there until their accounts are available.

## 4. PA1 Tasks and Owners
*Author: Dat Nguyen | Review: Hao Lam | Edit: Tri Le*

| Jira issue | Contributor | Work |
| :--- | :--- | :--- |
| [SCRUM-2](https://clc-team-eg19w8mh.atlassian.net/browse/SCRUM-2) and [SCRUM-4](https://clc-team-eg19w8mh.atlassian.net/browse/SCRUM-4) | Tri Le | Review and merge [UI prototype PR #5](https://github.com/haolamnm/mentora/pull/5), including captures and PDF. |
| [SCRUM-3](https://clc-team-eg19w8mh.atlassian.net/browse/SCRUM-3) | Hao Lam | Document actual tools, task history, and sprint limits. |
| [SCRUM-9](https://clc-team-eg19w8mh.atlassian.net/browse/SCRUM-9) | Dat Nguyen | Review the [survey draft](https://github.com/haolamnm/mentora/commit/03c825a), add captioned app screenshots, and merge. |
| [SCRUM-10](https://clc-team-eg19w8mh.atlassian.net/browse/SCRUM-10) | Duc Van | Review and merge the test document drafts. |
| [SCRUM-11](https://clc-team-eg19w8mh.atlassian.net/browse/SCRUM-11) | Dat Nguyen | Replace the project-plan placeholder with a reviewed WBS, schedule, and risks. |
| [SCRUM-12](https://clc-team-eg19w8mh.atlassian.net/browse/SCRUM-12) | Hao Lam | Record the approved responsibilities and contract amendments in the current submission. |
| [SCRUM-13](https://clc-team-eg19w8mh.atlassian.net/browse/SCRUM-13) | Hao Lam | Render and inspect the Vision PDF diagrams. |
| [SCRUM-14](https://clc-team-eg19w8mh.atlassian.net/browse/SCRUM-14) | Tri Le | Collect AI coding account evidence and an exported Git log for submission. |

The board screenshot below was captured on 2026-10-16 for the PA1 submission. It shows the visible In Progress, In Review, and Done columns; the To Do column and some lower cards are outside the capture. The linked issues above provide the complete task references.

![PA1 Jira board showing visible In Progress, In Review, and Done columns on 2026-10-16](../assets/jira-dashboard.png)

For later sprints, create and assign each task before work begins, move it to Done when the work is actually finished, and capture a Jira board screenshot for the weekly report or submission package when required.
