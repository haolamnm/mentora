---
name: diagnosing-bugs
description: Disciplined debugging loop for Mentora — build a red-capable reproduction first, minimise it, rank falsifiable hypotheses, instrument with tagged logs, fix at the root with a regression test, clean up. Use when something is broken, throwing, flaky, failing in CI, or slow.
---

# Diagnosing bugs

Adapted from mattpocock/skills `diagnosing-bugs` and pstack `principle-fix-root-causes` (MIT — see `THIRD_PARTY_NOTICES.md`).
Redact secrets (`<REDACTED>`) in anything you paste. Keys live in `backend/.env`, never in output.

## 1. Build a feedback loop (the real work)
No hypotheses until you have **one command you already ran** that goes red on *this* symptom, deterministically, in seconds. Options, best first:
- a pytest test at the right seam (`uv run pytest -q tests/test_x.py -k case`);
- a curl script against the API (`mentora-verify` skill);
- a Playwright script under `backend/tests/e2e/`;
- a read-only SQL query in the Supabase SQL editor (or `psql "$DATABASE_URL" -c "…"`), never a write to the app database;
- `git bisect run <command>` if it used to work.
Flaky (concurrency, holds, expiry)? Loop it and raise the reproduction rate (`ThreadPoolExecutor`, `pytest --count` style loops) until it is debuggable. If you truly can't build a loop, stop and say what you tried.

## 2. Reproduce + minimise
Confirm it is the user's symptom, not a neighbour. Cut inputs/steps one at a time until every remaining piece is load-bearing.

## 3. Hypothesise
3–5 ranked, falsifiable hypotheses: "If X is the cause, changing Y makes it disappear." Show the list before testing.

## 4. Instrument
One variable at a time. Tag temporary logs `[DEBUG-<4 chars>]` so cleanup is one grep. For slowness, measure first (`EXPLAIN ANALYZE`, timing) before changing code.

## 5. Fix at the root + regression test
Find the first place the system did something wrong. A guard is a fix only if the state is legitimate; otherwise find what produced the state. Write the failing test at a seam that reproduces the real pattern, watch it fail, fix, watch it pass, re-run the original loop. Check for the same fault elsewhere.

## 6. Clean up
Original loop green · regression test green (or "no correct seam" documented) · `grep -rn "DEBUG-" backend frontend/src` empty · root cause stated in the commit/PR.
