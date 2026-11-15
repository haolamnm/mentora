---
name: tdd
description: Test-first development for Mentora with pytest — red → green in vertical slices at agreed seams (HTTP routes via TestClient, service use-case methods), faking only external systems. Use when building a feature or fixing a bug test-first, or when asked for a regression test.
---

# Test-driven development (pytest)

Adapted from mattpocock/skills `tdd` and pstack `tdd` (MIT — see `THIRD_PARTY_NOTICES.md`).

## Seams — agree them before writing tests
A seam is the public boundary you observe behavior through. In Mentora, in order of preference:
1. **HTTP route** via the `client` fixture (`backend/tests/conftest.py`) — catches validation, auth, RLS, transactions, serialization.
2. **Service method** (`main.learning.discover(...)`) — for logic too combinatorial to drive over HTTP.
3. **Pure function / Strategy** (`matching.StoredProfileStrategy.rank`) — deterministic ranking/formatting.
State the seams and what each catches/misses in one line each before the first test.

## The loop
1. One failing test for one behavior. Run it: `cd backend && uv run pytest -q tests/test_x.py -k name`. Confirm it fails **for the intended reason**.
2. Minimal code to pass. No speculative features.
3. Re-run that test, then the whole suite. Refactor only when green, as a separate step.
4. Next slice. Never write all the tests first (horizontal slicing tests imagined behavior).

## Good tests
- Assert what callers observe: status code, response body, the row they can read back, the request a fake provider received.
- Expected values come from the spec or a worked example, never recomputed the way the code does (tautology).
- Two edits test the test: *break the behavior* → it must fail; *refactor internals* → it must still pass.
- Error contract = status + `detail.code`; don't pin wording no caller reads.

## Fakes
Fake only external boundaries: AI provider (`tests/fakes.TestProvider`, or set `main.learning.provider_factory`), `urlopen` via `monkeypatch`. Use the real PostgreSQL test DB — never mock the repository or SQL.

## When a test is impractical
Prefer no new test over a bad one (mostly mocks, timing-dependent, huge fixture churn). Use the closest executable check (curl script, Playwright run) and say so in the PR.

## Report
Name the failing-before run (output), the passing-after run, and the full-suite result.
