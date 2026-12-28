# Appendix: AI Usage Notes & Declaration
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

## Mentora - Process & Task Management
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

**Course:** CSC13002 - Introduction to Software Engineering (24C04)
**Group:** Group 09 - Mentora
**Author:** Team (All)
**Review:** Hao Lam
**Edit:** Tri Le, Dat Nguyen
**Version:** 2.0 (PA2 Standards-Harmonized Edition)
**Date:** 2026-10-21

---

## 1. Declaration
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

In strict compliance with the **FIT-HCMUS Course AI Policy (CSC13002)** and academic integrity standards, the Mentora development team formally declares that Artificial Intelligence tools were utilized as assistive technology during **Project Assignment 1 (PA1)** and **Project Assignment 2 (PA2 - Sprint 2)**.

The team affirms the following governance principles:
1. **Strict Human-in-the-Loop Oversight:** AI models were utilized strictly for structural brainstorming, formatting assistance, boilerplate scaffolding, and document consistency checks. Every architectural decision, code artifact, database schema, and written requirement underwent independent human verification, manual editing, and team review prior to commit and merge.
2. **Zero Confidential Data Ingestion:** No private student transcripts, authentication tokens, system credentials, or confidential university records were transmitted to any third-party model provider.
3. **Prevention of Hallucinated Artifacts:** Unreviewed or speculative AI outputs (such as synthetic dashboard mockups or hallucinated API endpoints) were actively detected and purged from the repository in favor of verified code and verifiable CLI executions.

---

## 2. Interaction Log
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

### 2.1 Sprint 1 (PA1) Interaction Log
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)


| Tool | Access Time | Prompt | Purpose | Output & Student Revisions |
| :--- | :--- | :--- | :--- | :--- |
| **Google Antigravity** | `2026-10-02 20:30` | *"Recommend a modern, decoupled web tech stack for a 5-student team building a university peer tutoring app with Socratic AI in 10 weeks."* | Brainstorm technology stack for the Software Development Plan. | **Generated:** Suggested Next.js (TypeScript), FastAPI (Python), PostgreSQL, and Tailwind CSS.<br>**Student Revision:** Evaluated team familiarity, confirmed Next.js 16 App Router and FastAPI 0.143 REST architecture, and locked the stack in the project plan. |
| **Google Antigravity** | `2026-10-03 14:15` | *"Brainstorm 8-10 core functional groups for a university peer tutoring web app connecting students by course code."* | Structure the feature breakdown for Section 4 of the Vision Document. | **Generated:** 12 general tutoring features.<br>**Student Revision:** Grouped into 9 course-grounded flows, bounded the Socratic AI scope, and wrote descriptive justifications. |
| **Google Antigravity** | `2026-10-04 10:00` | *"Scaffold the monorepo directory tree following the course specification (/src, /docs/requirements, /docs/management, /docs/analysis-and-design, /docs/test, /scripts)."* | Initialize the project repository structure and documentation layout. | **Generated:** Directory layout with file placeholders and build scripts.<br>**Student Revision:** Adjusted path conventions, added `.gitignore` rules for environment pins, and verified Git cleanliness. |
| **GitHub Copilot** | `2026-10-06 21:00` | *"Draft a Mermaid sequence diagram for session booking between Student, System, and Tutor."* | Visualize the interactive booking flow. | **Generated:** Basic sequence skeleton.<br>**Student Revision:** Aligned roles, added confirmation steps, and verified syntax. |
| **Google Antigravity** | `2026-10-11 16:20` | *"Compare Wyzant and Preply across scheduling mechanisms, tutor verification, and pricing models in a table."* | Gather baseline data for the Existing App Survey. | **Generated:** Raw comparison points.<br>**Student Revision:** Cross-checked against live platforms, took screenshots, and wrote the adoption rationale. |
| **Google Antigravity** | `2026-10-15 22:30` | *"Develop interactive UI prototype for Mentora in Next.js 16 with Tailwind CSS 4, embedding Reicon icons and custom Meowtor mascot for 6 core flows."* | Implement interactive UI prototype and embed screen captures into UI Design System (`ui_design.md`). | **Generated:** Application scaffold, responsive page routes, and ASCII wireframes.<br>**Student Revision (Tri Le):** Eliminated redundant header labels, expanded navigation tab padding, fixed avatar overlap, integrated Reicon vector icons, and verified WCAG 2.1 AA compliance. |
| **Google Antigravity** | `2026-10-17 00:15` | *"Clarify role separation between human tutor (time, materials, roadmaps) and AI (retention buffer: quizzes/flashcards, non-teaching). Replace video calls with real-time shared Markdown across all grade levels and academic disciplines."* | Refine product scope, pedagogical boundaries, and target user spectrum in Vision Document v1.2 (`vision_document.md`). | **Generated:** Role comparison matrix, shared Markdown workspace specifications, and multi-level learner personas.<br>**Student Revision (Tri Le):** Re-established Meowtor's semantic compatibility matching engine, expanded scope across all subjects (K-12 and university), and ensured a zero-barrier WYSIWYG editing experience. |
| **Google Antigravity** | `2026-10-17 18:30` | *"Help structure an outline for our PA1 Project Proposal document according to course rubrics, defining clear role boundaries between human peer mentors (accountability, scheduling, guidance) and LLM features (diagnostic intake, flashcards, no direct answers)."* | Draft the Project Proposal document structure for PA1 Section B. | **Generated:** Section outline distinguishing mentor oversight from LLM capabilities, plus 9 functional groups.<br>**Student Revision:** Refined tone to avoid AI cliches, integrated specific course codes, confirmed 3 RBAC roles, and aligned with team presentation slide deck. |

---

### 2.2 Sprint 2 (PA2) Interaction Log
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)


| Tool | Access Time | Prompt / Interaction Context | Purpose & Ticket Reference | Output & Student Verification / Revisions |
| :--- | :--- | :--- | :--- | :--- |
| **Google Antigravity (Gemini 3.8 Flash)** | `2026-10-21 00:30` | *"Integrate official specify-cli into /src and scaffold constitution.md defining 5 core SDD principles (vendor neutrality, edge zero-cost, student data privacy, human-led pedagogy, sub-100ms sync)."* | Initialize GitHub Spec Kit constitution and template registry under `/src` (**SCRUM-15**). | **Generated:** Scaffold proposal and draft constitution rules.<br>**Student Verification (Hao Lam):** Purged an unverified AI-generated mockup image (`spec_kit_training_dashboard.png`); executed official `specify init` CLI directly under `/src`; committed clean `src/constitution.md` and verified template registry in `src/.specify/templates/`. |
| **Google Antigravity (Gemini 3.8 Flash)** | `2026-10-21 23:15` | *"Transform preliminary B0-B4 table in project_plan.md into formal 5-stage release progression (Build 0.1 Proto to Build 1.0 Demo RC) specifying artifact bundles, DoD exit criteria, and test latency gates."* | Author Multi-Sprint Software Build Plan (§2.5) in `project_plan.md` (**SCRUM-21**). | **Generated:** Preliminary build matrix and release descriptions.<br>**Student Verification (Hao Lam):** Harmonized build stages with 5 Scrum sprints; added explicit Definition of Done criteria (pessimistic row lock tests, sub-100ms sync benchmarks, 20 MB archive cap); drew Mermaid build lifecycle flowchart. |
| **Google Antigravity (Gemini 3.8 Flash)** | `2026-10-21 23:25` | *"Synthesize PA1 existing app survey (Wyzant, Preply, Superprof, Gia Sư Dân Trí, VietTutor) into a 7-column comparative analysis matrix and articulate Mentora's competitive edge in vision_document.md."* | Author Section 3.5 Alternatives and Competition in `vision_document.md` (**SCRUM-26**). | **Generated:** Comparative table draft across 5 applications.<br>**Student Verification (Dat Nguyen / Hao Lam):** Fact-checked strengths and weaknesses against PA1 `existing_app_survey.md`; structured 4 core competitive pillars (semantic matching, 2-person workspace, pedagogical role boundary, zero-cost edge). |
| **Google Antigravity (Gemini 3.8 Flash)** | `2026-10-21 23:30` | *"Draft Section 4 Product Overview in vision_document.md including Mermaid system context block diagram, 8 testable assumptions, and explicit technical stack dependencies."* | Author Section 4 Product Overview in `vision_document.md` (**SCRUM-27**). | **Generated:** Ecosystem narrative, draft Mermaid context diagram, and assumption bullets.<br>**Student Verification (Hao Lam):** Validated and simplified Mermaid block syntax to prevent Kroki rendering timeouts; formulated 8 testable operational assumptions with validation methods and fallback contingencies; locked technical stack definitions (Next.js 16, Supabase, Gemini Flash, Cloudflare). |
| **Google Antigravity (Gemini 3.8 Flash)** | `2026-10-21 23:35` | *"Diagnose and fix HTTP 500 / timeout hangs during Mermaid rendering in scripts/md2pdf.py when converting academic documents to PDF."* | Optimize PDF build pipeline performance in `scripts/md2pdf.py`. | **Generated:** Identification of 45-second Kroki network timeout bottleneck and proposed dual-CDN architecture.<br>**Student Verification (Hao Lam):** Implemented primary querying via `mermaid.ink` edge CDN (10s timeout) with `kroki.io` fallback (12s timeout); added local SHA-256 caching in `/tmp/mentora-mermaid-cache/`; reduced PDF build duration from >2 minutes to <15 seconds. |
| **Google Antigravity (Gemini 3.8 Flash)** | `2026-10-31 10:15` | *"Perform line-by-line rubric audit against PA2-2026 syllabus, consolidate Spec Kit training logs, integrate Jira sprint board screenshot, and scaffold package_pa2.sh packaging pipeline."* | Final PA2 deliverable audit, Spec Kit training evidence synthesis, and automated submission packaging (**SCRUM-16**, **SCRUM-30**, **SCRUM-32**). | **Generated:** Cross-check verification matrix, packaging script structure, and Jira board progress verification table.<br>**Student Verification (Hao Lam / Dat Nguyen):** Validated all 5 team training logs, confirmed clean Git commit history export, verified archive size (<20 MB), and conducted final team sign-off for Moodle submission. |

---

## 3. Tool Accounts & Governance
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

All team members operate under approved academic accounts with strict compliance logging:
* **GitHub Education:** Verified student developer pack access for all 5 team members (`haolamnm`, `anhtri2407`, `JohnZ9696`, `Duc21026`, `Juanedas`).
* **Google Antigravity (Gemini 3.8 Flash):** Student-tier pairing CLI for code analysis, markdown compilation, and document validation.
* **Specify CLI (`specify-cli` v1.2.2):** Official Specification-Driven Development CLI installed via `uv tool` for repository specification management.

**Academic Integrity Attestation:**
All final document prose, architecture specifications, test matrices, and code implementations were curated, tested, and approved by the five student contributors of Group 09. Zero third-party proprietary software was used without attribution.

## PA3 assistance record — 2026-11-14
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

Current sprint AI-assisted work is documented in [PA3 AI usage](../pa3-submission/ai-usage.md) and [process evidence](../pa3-submission/process-evidence.md). It includes the booking implementation, Spec Kit artifacts, verification, prototype/use-case updates, an independent advisor review, the current Jira snapshot, weekly-report drafting and a feature-focused demo with ElevenLabs Adam narration. Human review remains pending. Historical PA1/PA2 declarations above are preserved and do not establish PA3 attendance or independent team authorship.

## PA4 (Sprint 4) AI usage declaration — 2026-11-15 to 2026-11-28
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

This declaration follows the course *AI Usage Guidelines*: for each use it records the tool, version and platform, the access time, the prompts, the purpose, what the AI produced, and what the student did and checked. Times are Vietnam time (UTC+7). They are the creation times of the pull requests that carried the AI-assisted work, and the commit times of commits with an AI `Co-Authored-By` trailer. Each pull request body is the evidence record. It contains the disclosure line, the commands that were run and their output.

### Per-member usage
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

Most AI use this sprint was technical: code, migrations, tests, CI and deployment, shown per member below. Document drafting is listed separately in its own row.

| Member | Tool, version, platform | Access times (PR opened) | Purpose | Content the AI generated | Done or checked by the student |
| --- | --- | --- | --- | --- | --- |
| Lam Chi Hao — technical | Claude Code CLI with Claude Sonnet 5.5 (15–17 Nov) and Claude Opus 5.5 (28 Nov), on Hao's laptop (macOS) | 11-15 16:10–20:06 (#45, #46, #50–#52); 11-16 21:03–22:48 (#70, #75, #77); 11-17 22:14–23:08 (#93, #95, #96, #98, #100); 11-28 from 21:00 (#122) | Repository restructure and CI; Vercel/Supabase deployment; Meowtor intake brief; migration-deadlock fix; Next.js security upgrade; ranking and browser tests; integration of #121 on top of #119 with a migration reconciling the hosted database; `doccheck`, `attrib` and packaging scripts | Code, migrations, tests and scripts in those PRs | Chose the scope, design and merge order; ran the recorded CI commands (206 backend tests, lint and build); checked production `/api/health` and the read-only production smoke after the 28 Nov merges |
| Lam Chi Hao — documents | Claude Code CLI (Claude Opus 5.5) and Codex CLI, same laptop | 11-17 (Jira ticket plan); 11-28 from 21:00 (PA4 document revision) | Bring documents in line with the merged code and with TA feedback | Drafts of the PA4 revisions of the plan, use cases, architecture document, Spec Kit files and test documents; the Sprint 4 Jira plan | Supplied the TA feedback and the decisions; checked every statement against the code, Jira and test runs; named teammates review each section through PR approval |
| Le Nguyen Anh Tri | Claude Code CLI with Claude Opus 5.5 (32 commits carry its trailer); Google Antigravity for #119 and #120 | 11-15 21:50 (#56); 11-16 17:18–20:59 (#60, #67, #68); 11-17 18:57–23:58 (#90–#92, #94, #99, #102, #103, #105); 11-18 00:00–14:08 (#106, #107, #109, #110); 11-28 15:35 and 18:04 (#119, #120) | Discovery, booking, connections, study room, progress, reviews, admin and landing screens; connections API; design-system unification | Page and component code, CSS, browser tests, the draft connections contract | Set the UI direction and product decisions (PR bodies: "UI direction by Tri"); reviewed screenshots and the mobile layout; edited the connections contract (#106) |
| Nguyen Minh Duc | AI coding agent DeepSeek V4.1 (#53, #55). The later PRs name only "an AI agent" | 11-15 21:38 (#53, #55); 11-17 11:23–14:36 (#80, #82–#84); 11-18 10:40 (#108); 11-28 21:26 (#121) | Google sign-in and onboarding; workspace version history; credential screens; unverified-email fix; production smoke test; traceability tables; FG2 stored profiles and whiteboard v2 | The implementation, tests and documentation in those PRs (#121: "produced with an AI coding agent under the requester's direction") | Ran the commands and the two-account browser checks recorded in each PR |
| Van Phu Duc | An AI agent; the tool is not named in the PRs | 11-16 18:59 (#62–#66); 11-17 15:10–23:48 (#86–#88, #104); 11-28 14:59 (#118) | Acceptance matrix, regression and browser tests, rehearsal report, quiz and flashcard e2e rewrite | Test code, evidence files and the acceptance report drafts | Directed the work ("under Van Phu Duc's direction"); the PRs record the commands that were run |

### Recorded prompts and evidence
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

Only prompts that were written down are quoted here.

- Nguyen Minh Duc, #121: the requested outcome was "FG2 without mock data", with the Supabase project updated as part of the change (quoted from the PR body).
- Lam Chi Hao, Claude Code session of 2026-11-28 (chat history in the Claude Code session log on Hao's laptop):
  - "merge these open PRs"
  - "fix them all for me, align with the project, with the teacher pls"
  - "fix them all first, then setup the codebase to avoid those issue again"
  - "ideally align everything, merge them in and maek sure things work"

  This session produced the merges of #118–#120 and #122, the `doccheck`/`attrib` tooling, and this PA4 revision of the plan, the AI log and the test documents.
- All other uses: the AI-disclosure line and verification commands in the PR bodies listed above (`gh pr view <number>`), and the commit trailers in `git log`.

Shared rules held throughout:
- Provider keys stay in ignored `.env` files.
- The paid Gemini tests in `backend/tests/live/` run only with human approval.
- No AI tool approves a pull request or appears as a reviewer.

## PA5 (Sprint 5) AI usage declaration — 2026-12-24
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

This section records the AI use behind the PA5 pull request. Other members add their own PA5 use, or declare that they used none, before the final package is built.

| Item | Record |
| --- | --- |
| Member | Lam Chi Hao |
| Tool, version, platform | Claude Code CLI 2.1.358 with Claude Opus 5.6, macOS |
| Access time | 2026-12-24, from 12:35 (UTC+7) |
| Prompt, quoted in full | "finish the rest of PA5 for me pls, checkout main pull latest code and work that e2e" |
| Purpose | Complete the technical part of PA5: tests, fixes, documents, package |
| Content the AI generated | The campaign in `backend/tests/campaign/`, its cases and expected results; the fixes for BUG-01, BUG-03, BUG-04 and BUG-06 to BUG-10; account suspension with its spec, plan and tasks; the test plan and report; the PA5 revisions listed in `Changes.md`; a draft demo script |
| How results were obtained | The AI ran the campaign, pytest, lint, build and browser journeys on the student's computer. The recorded results are the output of those runs |
| What the AI did not do | It did not call the paid Gemini service, write the reflective report or any member's reflection, record meetings, or approve anything |
| Human check | The reviewer named above checks this work on the pull request before it is merged |

### Second session of 2026-12-24
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

| Item | Record |
| --- | --- |
| Member | Lam Chi Hao |
| Tool, version, platform | Claude Code CLI with Claude Opus 5.6, macOS. The prompts were dictated and turned into text |
| Access time | 2026-12-24, afternoon (UTC+7) |
| Prompts, shortened | "audit all of my reflected report… score the AI tool itself"; "craft them an issue… one issue equal to one survey, and at max 5 questions"; "run every test case, run every ID… it needs to be really performed"; "each test case need to have a formally presentation"; "write a bunch of user story, write a bunch of use case diagram"; "backfill the history… updating and backfilling Jira as well" |
| Purpose | Wider tests, deeper documents, project records, and collecting the input of the other members |
| Content the AI generated | Property, component and non-functional tests; the fixes for BUG-11 to BUG-16 and SCRUM-108; the form of the test cases; sections 1.3, 3.3, 3.4, 5 and 7 of the project plan; use-case diagrams and user stories; section 8 of the architecture document; the detailed parts of the specifications; Jira tickets SCRUM-112 to SCRUM-139 and comments; GitHub issues for the members; a draft of the reflective report from the dictated opinions |
| Paid service | With the approval of Lam Chi Hao, two test cases and one browser journey called the real Gemini service on the free tier. `gemini-3.8-flash` and Gemma 4 were overloaded; `gemini-3.5-flash-lite` answered |
| What the AI did not do | It did not write the reflections of members, invent dates or attendance of meetings, or approve anything |
| Human check | Lam Chi Hao gave the facts about December; the reviewer checks the pull request |

**Follow-up on the same day.** Lam Chi Hao checked a list of 12 proposals and answered each one. After that, Claude Code split the learning service, added NT-11 and NT-12, wrote the rules for learners under 18 and the Sprint 5 weekly report from the facts given, and moved the late-entry note in Jira from a label to the ticket text.

### 2026-12-27 — PR #139, PR #140 and the rehearsal

| Item | Record |
| --- | --- |
| Member | Lam Chi Hao |
| Tool, version, platform | Codex CLI; the pull requests do not state the version. |
| Access time | 2026-12-27 (UTC+7) |
| Prompt | The pull requests do not quote the prompts that were sent. |
| Purpose | Fix the lost discovery goal at sign-in and guard the paid revision call; run the system campaign; refresh the test extracts and review packet; deploy the app and record the hosted check |
| Content the AI generated | The fix in PR #139 (preserving the discovery question across OAuth and the passcode guard for the paid revision call, migration `016_oauth_discovery.sql`); test document updates; the review packet in PR #140; the campaign and browser runs recorded in the PR bodies |
| Evidence | PR #139 body: Ruff clean, 354 backend tests passed, frontend lint/test/build passed, `browser_complete_journey.py` passed, campaign run 10 returned 130 Pass / 0 Fail / 0 Not Run, `doccheck.py` reported zero findings. PR #140 body: test extracts and review packet, PDFs rebuilt, `doccheck.py` and `test_docs.py --check` clean |
| Human checks | Independent approvals by Nguyen Pham Tuan Dat on PR #139 (2026-12-27 07:02 UTC) and PR #140 (2026-12-27 07:34 UTC); Lam Chi Hao merged both pull requests |
| What the AI did not do | It did not approve either pull request, speak in the demo, or write any member's reflection |

### 2026-12-27, evening — reviews, exam guide, demo video and final records

| Item | Record |
| --- | --- |
| Member | Lam Chi Hao |
| Tool, version, platform | Claude Code CLI 2.1.358 with Claude Opus 5.6, macOS |
| Access time | 2026-12-27, from 22:08 (UTC+7) |
| Prompts, quoted in part | "get more audit on more what the teacher gonna ask"; "no need code, MORE ON FUNCTIONALITY"; "codex did it the last time, no where near good yet" (about the demo video); "make it more hype tho"; "merge what we can, do it then give me again what everyone should do"; "no we gonna try to submit right now" |
| Purpose | Review the open pull requests, prepare the team for the oral exam, replace the backup demo video, and finish the records for the final package |
| Content the AI generated | Review comments on PR #148 and PR #149; an oral exam guide in Vietnamese and English; two silent or music-only demo videos recorded from the running product; this entry; the edit that adds the later answers of Le Nguyen Anh Tri from issue #131 to the reflective report; the addition of `vercel.json` to `scripts/package_pa5.py` |
| How the output is used | The guide and the videos help the team to rehearse and serve as a backup. They are not in the final package. The music in one video was generated by code written in the session |
| Evidence | The demo steps were run in a browser on the local product. The AI revision in the videos is a stored result on the hosted site; no new Gemini request was made |
| Human checks | Lam Chi Hao rejected the first versions of the guide and asked for corrections. Lam Chi Hao asked the AI to merge PR #145 and PR #146 after human teammates had approved them. The reviewer checks this entry on its pull request |
| What the AI did not do | It did not approve a pull request, write a member's reflection, or record a meeting that did not take place |

### 2026-12-28 — Final PA5 testing reconciliation, Sprint 5 review record and packaging

| Item | Record |
| --- | --- |
| Member | Lam Chi Hao |
| Tool, version, platform | Google Antigravity, macOS |
| Access time | 2026-12-28, evening (UTC+7) |
| Prompts, quoted in part | "finalize everything and make the final ready to submit for me"; "most important - Testing document: Test plan, Test case, Test execution results, Bug report, Test summary report. - Reflective Report." |
| Purpose | Reconcile the remaining #142 and #143 testing document items (`test_execution_results.md`, `bug_report.md`, `test_summary_report.md`, `test_reports.md`, `test_plan.md`, `bugs.toml`), record the Sprint 5 Review and Retrospective from the team lead's account, rebuild PDFs, verify all checks and build `PA5-Group09.zip` |
| Content the AI generated | Updates to `scripts/test_docs.py`, `docs/test/evidence/PA5/bugs.toml`, `docs/test/*.md`, `docs/management/weekly_reports/2026-12-24_PA5.md`, this entry, rebuilt PDFs and the final archive build |
| Human checks | Lam Chi Hao supplied the Sprint 5 Review and Retrospective facts and chose which items to include; automated checks (`test_docs.py --check`, `doccheck.py`, backend/frontend suites, `package_pa5.py --check-only`) were run on the result; a human teammate reviews the pull request |
| What the AI did not do | It did not approve a pull request, alter historical evidence JSON files, or invent meetings or member reflections |

**Rehearsal narration (rehearsal only).** AI-generated English practice narration, music and effects were produced with a sound tool recorded as "Sound" in the source notes; its version is not stated. They are rehearsal material only: they are not a product feature, are not part of the final product, and are not used in the demo recording, where each member speaks with their own voice. No API keys, passcodes or other secrets are reproduced in this appendix.

## PA5 (Sprint 5) member AI usage declarations — 2026-11-28 to 2026-12-27
Performed: Le Nguyen Anh Tri, Nguyen Minh Duc, Nguyen Pham Tuan Dat, Van Phu Duc | Reviewed: Lam Chi Hao | Edited: Nguyen Pham Tuan Dat (AI-assisted)

The rows below copy each member's own declaration in GitHub issues #132, #134, #136, #137 and #138. They record the tool, date, purpose, output and human check stated by the author. Where the author did not give a version or did not write down the prompt, this table records that fact and does not invent it. Secrets stay in ignored local environment files.

| Member | Tool, version, platform | Date (UTC+7) | Prompt | Purpose | Output and use | Human check |
| --- | --- | --- | --- | --- | --- | --- |
| Le Nguyen Anh Tri | Google Antigravity and Claude Code; the exact versions are not stated in #132 | 2026-11-28 | Not written down in #132 | Connections (#119), UI (#120), architecture documents (#123); Claude Code also helped with #119 | Code, tests and documents in those changes | Checked with pytest, Playwright and screenshots |
| Le Nguyen Anh Tri | Claude Code with Opus 5.6 | 2026-12-24 | Not written down in #132 | Pull-request and document review, a local TypeScript 7 trial, a check of his demo flow and drafting the #132 comment | Review notes and the issue comment | Checked with lint, frontend tests, build and a browser run |
| Nguyen Minh Duc | OpenCode with DeepSeek V4.1 Flash | 2026-12-24 | Not written down in #134 | Track his to-do list and summarise what he needed to do | A summary of the work remaining | Checked the summary against the Jira board and GitHub issues |
| Nguyen Pham Tuan Dat | OpenCode with DeepSeek V4.1 Flash | 2026-12-26 | Not written down in #137 | Draft his answers to the five reflection questions from repository evidence | Draft of the #137 reply; scored the tool 3/5 for following the plan, 3/5 for quality requirements, and no code was written | Checked the facts against git and the documents. The tool first suggested writing "did not use any AI tools", which became untrue once he used it |
| Nguyen Pham Tuan Dat | OpenCode with DeepSeek V4.1 Flash | 2026-12-26 | Not written down in #138 | Help draft the #138 demo comment from repository evidence | Draft of the #138 demo comment | Checked the facts against git, the pull requests and the documents; he will use his own words in the recording |
| Van Phu Duc | Claude Code (Kiro CLI, model Auto / Claude Sonnet) | 2026-12-25 | Not written down in #136 | Draft his demo script from repository evidence | Draft demo script in #136; his reflection comment in #135 carries the same draft notice and is not used as his final answer | Checked the talking points against `backend/mentora/ai/adapter.py`, `backend/mentora/features/learning/rooms.py`, `backend/mentora/features/learning/revisions.py` and `backend/mentora/features/reviews/models.py`; he will speak in his own words in the recording |
| Van Phu Duc | Kiro CLI (Auto model) | 2026-12-27 | Not written down in PR #150 | Compare all 130 rows of `evidence/PA5/run-10.json` against `test_execution_results.md` and draft the commit-discrepancy clarification (#142) | Verification counts and the `6326e94` vs `cc0173f` note in PR #150 | Verified every count and row against `evidence/PA5/run-10.json` and `git log` |
