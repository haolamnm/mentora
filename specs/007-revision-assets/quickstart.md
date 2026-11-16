# Quickstart: Revision Assets

**Feature**: `specs/007-revision-assets/spec.md`
**Contract**: `specs/007-revision-assets/contracts/revision-assets.md`
**Data model**: `specs/007-revision-assets/data-model.md`
**Date**: 2026-11-16

This guide proves the feature through the real API, database and browser. The AI provider must be the deterministic test provider; do not use a live or paid provider for regression.

## Prerequisites

- Docker with the project PostgreSQL service.
- `uv` for the backend.
- Bun for the frontend.
- Chromium installed for Playwright:

```bash
uv run --project backend playwright install chromium
```

## 1. Start the disposable database

From the repository root:

```bash
docker compose up -d --wait db
```

The app database is `mentora_s4` on `127.0.0.1:55440`. Tests use the disposable `mentora_pa3_test`; browser rehearsal uses `mentora_s4_browser_test`. Never point these checks at production or the demo data.

## 2. Run API-level checks

```bash
cd backend
uv run ruff check . && uv run ruff format --check .
uv run pytest -q tests/test_learning.py
```

Expected:
- Ruff passes.
- Learning tests pass, including consent, source pinning, idempotency, provider failure, stale save, direct RLS and rate limiting.

If the S4-29 branch has been merged, also run:

```bash
uv run pytest -q tests/test_ai_failure_paths.py
```

Expected: consent denial, timeout, malformed output, stale source and retry cases pass without a real provider call.

## 3. Run frontend checks

```bash
cd frontend
bun install --frozen-lockfile
bun run lint
bun run build
```

Expected: lint and production build pass. The `/learn` route is included in the build output.

## 4. Run the two-account browser journey

Terminal 1 — explicit test API on the disposable browser database:

```bash
MENTORA_BROWSER_DATABASE_URL=postgresql://postgres@127.0.0.1:55440/mentora_s4_browser_test \
  uv run --project backend python backend/tests/e2e/run_learning_rehearsal.py
```

Terminal 2 — real Next server:

```bash
cd frontend
API_ORIGIN=http://127.0.0.1:8039 bun run dev
```

Terminal 3:

```bash
uv run --project backend python backend/tests/e2e/browser_learning.py
```

Expected final line:

```text
PASS: real search → hold/confirm → shared notes/board → stale-save recovery → two-party consent → completion → test-provider revision → refresh persistence; outsider denied; desktop/mobile no JS errors.
```

The test provider is imported by the rehearsal server, never enabled by a production environment flag.

## 5. Manual acceptance flow

1. Sign in as `learner-tri`, find the published mentor and book a slot.
2. Open the learning workspace and save notes for the session.
3. Sign in as `mentor-hao` in a second browser context and record consent.
4. Return to the learner, record consent, and complete the session.
5. Request revision assets. Confirm the saved set contains:
   - a concept summary;
   - exactly three plan days;
   - three to five four-option questions with matching answers;
   - three to ten flashcards with difficulty.
6. Confirm the set shows `Notes v{version}`, provider, model, prompt version and a source identity.
7. Reload the page and confirm the same set is still visible.
8. Generate another set and confirm the earlier set remains readable with its original source label.
9. Sign in as `learner-minh` and open the workspace URL. Confirm a not-found response and no notes or assets are exposed.

Expected: both participants can read saved assets; outsiders cannot; source labels remain correct after regeneration.

## 6. Failure-path acceptance

Use the deterministic provider tests rather than a live service:

- **Consent denial**: generation is refused; provider is not called.
- **Empty or hostile notes**: request is rejected; provider is not called.
- **Malformed output**: no asset is saved; notes and completion remain.
- **Timeout/unavailable**: request fails clearly; notes and completion remain; a new request can retry.
- **Stale source version**: request is rejected; newer notes are not overwritten.
- **Repeated successful request**: the same asset is returned without a duplicate.
- **Repeated failed request**: rejected; retry uses a new request identity.
- **Consent/source change during generation**: output is discarded and not displayed as a saved asset.

All of these must pass without any real provider call.

## 7. Evidence to capture

Record:
- exact revision (`git rev-parse HEAD`);
- commands and final result lines;
- backend test summary and Ruff result;
- browser PASS line and screenshots;
- evidence path under `docs/test/evidence/S4-29/` or the current task evidence directory.

Do not claim live AI quality, latency, cost or data-policy compliance from this quickstart. Those remain separate gates.
