---
name: two-axis-review
description: Review a Mentora branch or PR on two separate axes — Standards (AGENTS.md, layering rules, migrations, tests) and Spec (the SCRUM ticket and specs/<feature>/spec.md + tasks.md) — using two independent sub-agents, reported side by side. Use when asked to review a teammate's PR, a branch, or work in progress before approval.
---

# Two-axis review

Adapted from mattpocock/skills `code-review` (MIT — see `THIRD_PARTY_NOTICES.md`).

## 1. Pin the diff
Base defaults to `origin/main`. `git fetch -q && git diff origin/main...HEAD --stat` and `git log origin/main..HEAD --oneline`. For a PR: `gh pr diff <n>`, `gh pr view <n>`. Empty diff or bad ref → stop here.

## 2. Find the spec
In order: `SCRUM-xx` in branch/PR/commits → its scope/acceptance in `docs/management/sprint4/plan.json` → `specs/NNN-*/spec.md` + `tasks.md` matching the feature → ask. No spec → Spec axis reports "no spec".

## 3. Run both axes in parallel (fresh sub-agents, no shared context)
**Standards** — give it the diff command plus `AGENTS.md` and `backend/README.md`. Brief: "Report violations citing the rule: routes do SQL or business logic; repository commits, raises HTTP errors or authorizes; service skips authorization/lock order/`act_as`; edited a merged migration or non-idempotent SQL; f-string SQL; outsider gets 403 instead of 404; missing tests for new behavior or tests that mock the DB; frontend bypasses `@/lib/api`; secrets or `.env` committed. Possible smells (duplication, speculative generality, shotgun surgery) as judgement calls. Skip what ruff/eslint enforce. Under 400 words."

**Spec** — give it the diff command and the ticket + spec text. Brief: "Report (a) acceptance criteria missing or partial, (b) behavior not asked for (scope creep), (c) criteria that look implemented but wrong. Quote the criterion each time. Under 400 words."

## 4. Report
`## Standards` and `## Spec` verbatim, not merged or reranked. End with counts per axis and the worst issue in each. Then run CI-equivalent checks yourself if they haven't run, and say so. Approval is the author's decision: post findings and don't approve on their behalf. Under the team's 2026-11-16 self-merge decision, the author may merge after reading the findings; the agent still must not click approve or merge unless the author asks.
