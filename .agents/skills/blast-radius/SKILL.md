---
name: blast-radius
description: Find what a Mentora change could break outside its diff — migrations and existing data, API response shapes the frontend reads, RLS policies, shared core/ modules, scripts and docs — and prove the one fact it is safe because of by running real code. Use before merging a risky or "small but scary" change, or when asked "what could this break?".
---

# Blast radius

Adapted from pstack `blast-radius` and `principle-prove-it-works` (MIT — see `THIRD_PARTY_NOTICES.md`).

Listing callers is not the job (grep does that). Find the breakage grep won't show.

## Steps
1. **Read the change**, including what it now does differently that the diff doesn't spell out.
2. **Find the one fact it's safe because of** (e.g. "this migration only adds nullable columns", "no frontend type reads the renamed field").
3. **Look where grep stops** in this repo:
   - DB: existing rows vs new constraints; migration re-run idempotency; RLS `USING`/`WITH CHECK` and `GRANT`s for `mentora_app`; lock order (slot → booking).
   - Contract: Pydantic response models ↔ `frontend/src/lib/*-api.ts` types ↔ page usage; error `detail.code` values the UI branches on.
   - Shared: `mentora/core/*`, `main.py`, `compose.yaml`, `scripts/dev.sh`, test fixtures other modules import.
   - Docs graded for consistency: `docs/analysis-and-design/software_architecture_document.md`.
4. **Rate each risk** honestly (likelihood × cost, `file:line`). Keep confirmed risks and cleared ones separate. Never invent a caller.
5. **Prove the fact** with a script or test against the real code/DB (e.g. run migrations twice on a copy, `uv run pytest -q`, a psql check). Paste the output. If you couldn't, write "unproven".

## Hand back
What it does · the safety fact + proof (or "unproven") · risks with `file:line` · cleared · the cheapest pre-merge check. Paste the summary into the PR's "Blast radius" section.
