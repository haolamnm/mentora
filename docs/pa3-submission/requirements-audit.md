# PA3 requirements audit
Performed: Mentora team (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Source attribution retained from the prior version: Author: Codex assisting Hao Lam | Reviewer: pending team review | Editor: Codex

## Evidence standard
Performed: Mentora team (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Source attribution retained from the prior version: Author: Codex assisting Hao Lam | Reviewer: pending team review | Editor: Codex

This checklist follows `docs/pa3/pa3-2026.md`. It lists the files to inspect and outstanding evidence; it is not a declaration of full marks or final acceptance. The local implementation scope is Session Booking & Availability, centered on UC-03. See `verification.md` for executed checks.

## Assignment checklist
Performed: Mentora team (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Source attribution retained from the prior version: Author: Codex assisting Hao Lam | Reviewer: pending team review | Editor: Codex

| Section | Points | Evidence to inspect | Completion condition |
| --- | ---: | --- | --- |
| A: Revised project plan | 5 | `docs/management/project_plan.md`, matching PDF, root `Changes.md` | Actual PA2 TA feedback is addressed; current schedule is accurate; changes are listed. TA feedback has not been provided to this work session. |
| B: Detailed vision | 5 | `docs/requirements/vision_document.md`, matching PDF, root `Changes.md` | Functional/non-functional requirements, alternatives and environment are coherent; TA revisions are evidenced. |
| C: Use-case model | 10 | `docs/requirements/use_cases.md`, matching PDF and traceability | Mermaid actors/use cases/relationships cover all nine vision functional groups. Inspect rendered diagrams. |
| D: Specifications and prototypes | 45 | All UC-01 through UC-11 specifications, embedded main/alternative-flow screenshots | Each diagrammed use case has name/ID, actors, description, preconditions, numbered basic flow, relevant alternatives, postconditions and special requirements. Screenshots must exist and render alongside the specifications. |
| E: Implement one group with Spec Kit | 20 | `backend/`, `ui-prototype/`, `src/specs/001-session-booking/`, `verification.md`, narrated MP4, actual YouTube URL | UI/API/database work together; saved data survives refresh; conflict and access checks pass; Spec Kit specification/plan/tasks accompany source; narrated video is uploaded Unlisted/Public. Local demo auth is clearly disclosed. |
| F: AI and weekly report | 5 | `process-evidence.md`, actual current-sprint minutes/logs and Jira screenshots | Detailed actual AI usage, planning/Scrum/review records, task assignments and current progress are included. PA2 records do not prove PA3 meetings happened. |

## Submission gates
Performed: Mentora team (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Source attribution retained from the prior version: Author: Codex assisting Hao Lam | Reviewer: pending team review | Editor: Codex

- English Markdown and matching reviewed PDF exports are included for submission documents.
- Mermaid diagrams render in the PDFs; no raw diagram code replaces a required figure.
- The first line immediately after each document/section header identifies author, reviewer and editor. A pending review remains pending until a person performs it.
- One root `Changes.md` documents revisions by document; do not split change history across multiple competing files.
- A fresh exported Git log accompanies the package. Requested author identities and AI-assisted generation do not prove independent member implementation or review.
- The full source and feature Spec Kit artifacts are included; dependency folders, environments, caches and build output are excluded.
- `deliverables/pa3-demo/mentora-pa3-demo.mp4` plays with clear English narration; `youtube-url.txt` contains the actual accessible Unlisted/Public watch URL.
- The archive is named `PA3-Group09.zip` and has one top-level `PA3-Group09/` directory.
- Inspect the course portal's actual size/deadline restrictions. The PA3 brief in this checkout does not specify a size limit; a PA2 script's limit is not evidence of a current PA3 limit.

## Remaining external evidence
Performed: Mentora team (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Source attribution retained from the prior version: Author: Codex assisting Hao Lam | Reviewer: pending team review | Editor: Codex

At authoring time, this work session has no verified PA2 TA feedback, actual PA3 meeting minutes, completed human review . These remain open until located or completed. The team must provide authentic records; do not backdate meetings, invent attendance or present old screenshots as current evidence.

## Video completion
Performed: Mentora team (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Source attribution retained from the prior version: Author: Codex assisting Hao Lam | Reviewer: pending team review | Editor: Codex

YouTube Studio confirmed the 1:47 Adam demo was published on 2026-11-14 after selecting Unlisted visibility: https://youtu.be/tdtqLa71HCs . The submission package includes the YouTube watch URL, Adam narration text and captions. The standalone MP4 is delivered separately and omitted from the default ZIP to keep it under 20,000,000 bytes; the PA3 video requirement is fulfilled through the uploaded Unlisted video. This completes the upload step; human review and other evidence gaps remain.

## Independent advisor audit — 2026-11-14
Performed: Mentora team (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Source attribution retained from the prior version: Author: Codex assisting Hao Lam | Reviewer: independent Codex advisor; human review pending | Editor: Codex

Original audit verdict before the focused reconciliation: a viable local candidate, not full rubric compliance. The table below is retained as historical findings; the dated closure section records which items have now been resolved. A successful packaging check remains structural evidence only.

| Requirement | Audit result | Accepted finding and next action |
| --- | --- | --- |
| A — 5 points | Partial | Changes.md exists, but plan main-body scope/schedule conflicts with its booking addendum; PA2 TA feedback remains unverified. Reconcile the actual current plan and feedback. |
| B — 5 points | Partial | Vision has nine groups, NFRs, competition and environment, but account eligibility and duplicate/misplaced headings remain inconsistent. Resolve policy and revise with real TA feedback. |
| C — 10 points | Structurally covered; semantic review pending | Mermaid actors, relationships and eleven cases map to nine group headings. Review detailed feature coverage, including rewards and target integrations. |
| D — 45 points | Partial | All eleven cases have required fields and screenshots, but the evidence covers key states, not every specified alternative. UC08 calls for three separate ratings while the prototype has one. Prioritize missing booking error/publish states and a step-to-screen matrix. |
| E — 20 points | Strong local evidence | Real UI/API/database booking works; source, feature spec/plan/tasks and narrated Unlisted video exist. Local demo auth is disclosed. Spec Kit artifacts/prerequisite checks do not independently prove the historical order of execution; literal slash commands are not a rubric requirement. |
| F — 5 points | Partial | AI assistance is declared; authentic current meetings and a detailed all-usage log still need review. Current Jira screenshot and live API snapshot are now supplied, but show two To Do/eight In Review and an Authentication goal conflicting with the Booking delivery. |
| Submission rules | Partial | Archive name/root, source exclusions, Git export and main Markdown/PDF pairs pass. Some older plan/vision/report headings lack the required immediate attribution line. Actual portal limit/deadline and submission receipt remain unverified. |

The reviewed fallback archive was 20.62 MiB, 179 entries, CRC-valid at HEAD 726104c. The PA3 handout states no file-size limit; confirm the actual course portal limit. SDK/narration and report changes made after that snapshot must be repackaged. Requested author identities and clustered commit times are disclosed; they do not demonstrate independent team authorship. Do not rewrite history to imply stronger evidence.

Current Jira evidence was retrieved read-only using the existing locally stored credential and the user supplied a screenshot. No Jira issues were edited. Meeting details remain pending actual participants' records. The separately provided WeeklyReports instructions are still needed for a complete process-format check.

## Focused reconciliation closure — 2026-11-14
Performed: Codex assisting Hao Lam | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

| Earlier finding | Current outcome | Remaining boundary |
| --- | --- | --- |
| Plan scope, nine/ten counts and obsolete PA3 forecasts conflict | Resolved in the authoritative rewritten plan: nine groups, Booking for PA3, user-directed November 14 target, two further PA4 groups and remaining six PA5 groups | Official portal cutoff and future calendar dates still need actual confirmation; Jira's stale goal/configuration is disclosed and not silently edited |
| Vision account eligibility, repeated headings and environment/NFR claims conflict | Resolved: personal/school Google accounts eligible; unique sections; preserved stakeholder/competitor context; 4–5-sentence feature paragraphs and measurable targets distinct from verified behavior | Real OAuth/provider deployment and TA-feedback-specific acceptance are not claimed |
| Missing immediate author/reviewer/editor lines | Resolved for all 26 submitted student-authored documents in this formatting pass | Templates and shared policy instructions are not rewritten as new student reports |
| No actual current review attribution | Actual Codex independent review completed and recorded with its scope | Human student peer approval is still pending; AI review is not represented as that approval |

The independent reviewer verified the plan/vision/use-case reconciliation, all 356 non-code headings across the 26 documents at review time, and a closure pass for feature paragraph length, video duration, weekly-demo status and WCAG target consistency. Scope/provenance is recorded in `review-record.md`. Existing prototype coverage, real meeting records, TA feedback, human approval and portal-receipt gaps remain separate.
