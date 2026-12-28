# Evidence for the PA5 AI usage appendix

Working notes from the issue replies. The authors must confirm the exact versions, times, prompt text and validation. Keep records of the prompts and revisions.

## Contributor 1 · #132

AI use since 28 November:
- 28 Nov, Google Antigravity: connections (#119), UI (#120), architecture documents (#123). Claude Code also helped with #119. Checked with pytest, Playwright and screenshots. I will add the versions.
- 24 Dec, Claude Code (Opus 5.6): PR and document review, a local TypeScript 7 trial, a check of my demo flow, and drafting this comment. Checked with lint, frontend tests, build and a browser run.
- I will add any other tool if I find I used one.

## Contributor 2 · #134

AI use since 28 November: Since 28 November, I used OpenCode with DeepSeek V4.1 Flash on 24 December 2026 to track my to-do list and summarise what I needed to do. I checked the summary against the Jira and GitHub issues.

## Contributor 3 · #136

AI use since 28 November: I used Claude Code (Kiro CLI, model Auto/Claude Sonnet) on 2026-12-25 to draft my demo script from repository evidence. I checked the talking points against `backend/mentora/ai/adapter.py`, `backend/mentora/features/learning/rooms.py`, `backend/mentora/features/learning/revisions.py` and `backend/mentora/features/reviews/models.py`. I will speak in my own words in the recording.

On 2026-12-27 I used Claude Code (Kiro CLI, model Auto) again to review the PA5 test execution document against run-10.json (issue #142) and to rewrite the reflection sections originally marked as draft in the working copy. All numerical claims were verified against the JSON and the git log before being written.

## Contributor 4 · #138

AI use since 28 November: On 26 December 2026 I used OpenCode with DeepSeek V4.1 Flash to help draft this comment from repository evidence. I checked the facts against git, the pull requests and the docs, and I will use my own words in the recording.

## 27 December · PR 139 and rehearsal

Codex checked the PA5 brief, reproduced a lost discovery question, added a passcode guard, ran the system campaign, updated the test documents and deployed the app. Playwright drove the synthetic accounts. Gemini 3.5 Flash-Lite generated revision assets from saved sample notes. Sound generated English practice narration, music and effects. The team must speak live. The evidence folder contains the run and hosted checks.

## Verification status · 2026-12-27

Checked against the issue comments, PR #139 and PR #140. The completed tables are in `docs/management/ai_usage_appendix.md`.

| Source | Confirmed in the comment or PR | Still missing from the author |
| --- | --- | --- |
| #132 Le Nguyen Anh Tri | Tools, dates (28 Nov, 24 Dec), purposes, outputs and checks for Google Antigravity, Claude Code (Opus 5.6 on 24 Dec) and Codex (14 Nov) | Exact version of Antigravity on 28 Nov; exact Claude Code version used with #119 on 28 Nov; prompt texts; the author wrote that he would add the versions |
| #134 Nguyen Minh Duc | Tool (OpenCode with DeepSeek V4.1 Flash), date (24 Dec), purpose, check against Jira and GitHub | Prompt text |
| #135 Van Phu Duc | Own rewrite posted 2026-12-27 15:29 UTC in Vietnamese; translated for the English reflective report; the AI use entry in #136 names Claude Code (Kiro CLI, model Auto / Claude Sonnet) on 25 Dec | Prompt text; the original draft banner remains in the first comment, so the second comment is the answer used |
| #136 Van Phu Duc | Tool (Claude Code: Kiro CLI, model Auto / Claude Sonnet), date (25 Dec), purpose, files checked, intent to speak in his own words; meeting facts for 23 Dec and earlier December, and rehearsal availability, are blank in the draft | Meeting attendance and rehearsal time; prompt text |
| #137 and #138 Nguyen Pham Tuan Dat | Tool (OpenCode with DeepSeek V4.1 Flash), date (26 Dec), purposes, checks against git/PRs/docs, scores and the initial wrong "no AI tools" suggestion; facts for 23 Dec and earlier meetings | Prompt text; which evening (26 or 27 Dec) he can rehearse |
| PR #139 and PR #140 | Codex CLI on 27 Dec: fixes, campaign, test documents, deployment, review extracts; human approvals by Nguyen Pham Tuan Dat on both PRs; Lam Chi Hao merged | Version of Codex; exact prompts; the tool recorded as "Sound" for the rehearsal narration and its version |
| Rehearsal narration | Labelled rehearsal material only; not a product feature and not used in the demo recording | Tool name and version beyond the source note's "Sound" |
| Lead's reflection paragraph | Edited from Lam Chi Hao's 24 December account | His confirmation of the paraphrase in section 5 of `docs/management/reflective_report.md` |

No API keys, passcodes or other secrets were found in the issue comments or PR bodies quoted here, and none are copied into the appendix.
