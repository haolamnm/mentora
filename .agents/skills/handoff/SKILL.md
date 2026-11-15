---
name: handoff
description: Compress the current session into a short handoff note so another teammate or agent (Claude Code, Codex, Copilot, Cursor) can continue the work cold. Use when stopping mid-task, switching agents, or passing a ticket to someone else.
---

# Handoff

Adapted from mattpocock/skills `handoff` (MIT — see `THIRD_PARTY_NOTICES.md`).

Write the note to `$TMPDIR/mentora-handoff-<branch>.md` (not the repo) and print its path. Reference artifacts by path or URL; don't duplicate specs, diffs or commits. Redact keys, tokens, personal data.

```markdown
# Handoff: <branch> — SCRUM-xx <title>
Goal: <one sentence, from the ticket/spec>
State: <commit sha> · pushed? · PR #?
Spec/tasks: specs/NNN-x/tasks.md — done: T1–T3, next: T4
Checks: `uv run pytest -q` → <N passed / failing test names>; `bun run build` → <ok/fail>
Decisions made: <bullets, with why>
Open questions / blockers: <bullets, who can answer>
Next steps: <ordered, concrete>
Suggested skills: mentora-feature, tdd, mentora-verify, ship-pr …
```
