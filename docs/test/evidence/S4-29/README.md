# S4-29 evidence: notes-to-revision persistence and AI failure paths
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

Date: 2026-11-16 Asia/Ho_Chi_Minh. Revision before commit: `81aa8e0` (branch `chore/s4-29-ai-failure-paths`). Environment: local PostgreSQL 17 Docker on `127.0.0.1:55440`, pytest through the real FastAPI app and `mentora_pa3_test`, deterministic `TestProvider` only.

## Coverage added
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

`backend/tests/test_ai_failure_paths.py` adds four explicit acceptance cases:

1. Consent denial returns 403, never calls the provider, and preserves notes, completion and revision assets.
2. The provider receives only the selected saved version, and the asset hash equals the SHA-256 of that saved note text.
3. A timeout fails the request, the same request ID cannot be reused, notes/completion remain intact, and a new request ID succeeds.
4. Malformed provider output does not persist an asset; the failed request ID cannot be reused and a fresh request succeeds.

These complement the existing `backend/tests/test_learning.py` cases for empty/hostile notes, stale source, pending-generation recovery, rate limiting, mid-call consent revocation and provider failure.

## Commands and actual results
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

```bash
cd backend && uv run ruff check tests/test_ai_failure_paths.py
cd backend && uv run ruff format --check tests/test_ai_failure_paths.py
cd backend && uv run pytest -q tests/test_ai_failure_paths.py
cd backend && uv run pytest -q
cd backend && uv run ruff check . && uv run ruff format --check .
```

- Targeted run: `4 passed, 1 warning in 2.63s`.
- Full backend suite: `52 passed, 1 warning in 22.97s`.
- Ruff check: `All checks passed!`; format check: `36 files already formatted`.

## Limitations
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

- Deterministic provider evidence does not establish live Gemini inference, model quality, latency, cost or provider data policy.
- No live/paid provider test was run.
- Human PR approval remains required; this evidence alone does not mark SCRUM-81 Done.

## Quiz and flashcard UI deep check — 2026-11-17
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

Follow-up on the current `main` `656176d` plus `feat/scrum-87-review-ui`. Added `backend/tests/e2e/browser_quiz_flashcards.py`, which drives the real revision UI instead of only checking headings.

Covered behaviour:

- A generated revision renders 3 quiz questions and 3 flashcards; both revisions persist after reload.
- Each quiz item has exactly four distinct choices, a 0–3 correct index and an `Answer:` line whose text equals one of those choices.
- Each flashcard reveals its answer and carries one of `easy` / `medium` / `hard`.
- The API asset keeps `provider=test-only`, `model=deterministic-fixture`, `prompt_version=notes-revision-v1` and a 64-character source SHA-256.
- Generating a second revision yields two persisted assets with the same source hash; the desktop and 390 px layouts have no horizontal overflow and no page errors.

Commands and actual results:

```bash
cd backend && uv run ruff check . && uv run ruff format --check .
cd backend && uv run pytest -q
uv run --project backend python backend/tests/e2e/browser_quiz_flashcards.py
```

```text
All checks passed!
75 files already formatted
161 passed, 7 skipped, 1 warning in 70.13s
PASS: generated revision exposes 3 quiz questions with four distinct choices and matching answers,
3 difficulty-tagged flashcards with revealable answers, stable source hash/provider/prompt labels,
and both revisions persist after reload on desktop and mobile.
Fake provider: test-only/deterministic-fixture.
```

Persisted evidence in `mentora_s4_browser_test`:

```text
2 revision_assets · source_version 1 · test-only/deterministic-fixture · notes-revision-v1
quiz_items=3 · flashcards=3 · sha256 prefix 4aebd3dec7df

{"answer":"Recall heights and rotations.","choices":["Recall heights and rotations.","Sort all nodes.","Delete the root.","Ignore balance."],"question":"What do AVL notes say about concept 1?","correct_index":0}
{"answer":"Heights and rotations.","question":"Concept 1?","difficulty":"easy"}
```

Screenshots: `/tmp/mentora-quiz-evidence/quiz-flashcards.png` and `quiz-flashcards-mobile.png` (temporary). The 7 skips are the S4-30 resource cases. No live Gemini call was made.
