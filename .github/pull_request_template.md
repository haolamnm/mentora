## Ticket
SCRUM-<!-- number --> · Use case UC-<!-- xx --> · Functional group FG<!-- x -->
Spec: `specs/<!-- NNN-feature -->/spec.md`

## What changed and why
<!-- 2–5 bullets. Link the spec/task line each change satisfies. -->

## Evidence
<!-- Paste the exact commands you ran and their real output (last lines are fine).
     Unrun or failing checks must be listed as such, never omitted. -->
- [ ] `cd backend && uv run ruff check . && uv run ruff format --check . && uv run pytest -q`
- [ ] `cd frontend && bun run lint && bun run build`
- [ ] Screenshot / e2e run for UI changes (or "no UI change")

## Blast radius
<!-- What else could this break? Migrations, API response shapes the frontend
     uses, shared files (main.py, core/, compose.yaml). "None" is a claim — justify it. -->

## Checklist
- [ ] Layering respected: routes → service → repository (see backend/README.md)
- [ ] New/changed SQL is in a new idempotent `backend/migrations/NNN_*.sql`
- [ ] Spec Kit `tasks.md` checkboxes updated
- [ ] AI-assisted work disclosed (tool + what it did) per the team contract
- [ ] Reviewer assigned from the rotation in `docs/management/sprint4/README.md` — **a different human must approve before merge**
- [ ] Docs: every new section has `Performed: … | Reviewed: … | Edited: …` with real team members, PDFs rebuilt, `uv run scripts/doccheck.py` passes (or "no doc change")
