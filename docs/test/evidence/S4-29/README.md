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
