---
name: ship-pr
description: Verify, push, and open a GitHub Pull Request with gh using the Mentora PR template — SCRUM ticket, spec link, real command evidence, blast radius, reviewer from the rotation. Use whenever the user asks to ship code, open a pull request, create a PR, or push their branch to GitHub.
---

# Ship a PR

PR body shape adapted from mattpocock/skills `pr` (MIT — see `THIRD_PARTY_NOTICES.md`).

## 1. Pre-flight (paste real output; never claim an unrun check)
```bash
cd backend && uv run ruff check . && uv run ruff format --check . && uv run pytest -q
cd frontend && bun run lint && bun run build
git status            # clean; nothing secret staged (.env, keys)
```
UI change → run `mentora-verify` and keep a screenshot. Risky change → run `blast-radius`.

## 2. Branch
Never push to `main`. Branch name: `feat|fix|docs|chore|test/<scrum-xx>-<short-desc>` (e.g. `feat/scrum-57-real-auth`).
Commits follow the `commit` skill (Conventional Commits).

## 3. Push and open
```bash
git push -u origin HEAD
gh pr create --title "<type>(<scope>): <summary> [SCRUM-xx]" --body-file <tmpfile>
```
Fill every section of `.github/pull_request_template.md`:
- **Ticket**: SCRUM-xx, UC, FG, spec path.
- **What changed and why**: smallest view that makes the point — a short call tree or before/after sketch beats prose.
- **Evidence**: exact commands + real output tails; before/after for bug fixes.
- **Blast radius**: one-way or two-way door (migrations and renamed API fields are one-way) and what else could break.
- **Reviewer**: request the rotation reviewer (`gh pr edit --add-reviewer <login>`) from `docs/management/sprint4/README.md`.

## 4. Rules
- A different human teammate approves before merge. Never self-merge, never `--admin`.
- Wait for CI green. If CI fails, fix and push; don't merge "to fix later".
- Report the PR URL and CI status to the user.
