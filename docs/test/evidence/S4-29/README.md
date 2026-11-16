# S4-29 / Revision Assets implementation evidence
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

Date: 2026-11-16 Asia/Ho_Chi_Minh. Working revision: `81aa8e0` plus the uncommitted Revision Assets increment on `docs/007-revision-assets`. Environment: local Docker PostgreSQL 17 on `127.0.0.1:55440`, FastAPI test server, Next.js 16.4.1 production build, Chromium via Playwright.

## Baseline (T001)

```bash
docker compose up -d --wait db
cd backend && uv run pytest -q tests/test_learning.py && uv run ruff check .
```

Result: `30 passed, 1 warning`; `All checks passed!`.

## Contract and schema checks (T002/T003/T007)

- `Get /openapi.json` exposes `/api/workspaces/{workspace_id}/revisions`, consent, notes and completion routes.
- `backend/migrations/002_learning.sql` already supplies workspaces, versions, consents, requests and assets; no new migration was added.
- Participant RLS, one workspace per booking, one pending request per workspace, and unique asset-per-request constraints are present.
- `specs/007-revision-assets/gap-analysis.md` records the requirement mapping and closed gaps.

## Tests added (T008–T011, T021–T023)

- `backend/tests/test_revision_contract.py` — explicit component bounds, four distinct choices, matching answer, source version and exact SHA-256.
- `backend/tests/test_learning.py` — exact source hash, append-only second asset, outsider denial, consent revocation after completion and re-consent retry.
- `backend/tests/test_ai_failure_paths.py` — consent denial, timeout, malformed output, selected-version sourcing, failed request-ID reuse and new-ID retry.
- `backend/tests/helpers.py` — reusable completed-workspace and two-party consent helpers.
- `backend/tests/fakes.py` — named timeout, refusal and malformed deterministic providers.

Targeted results:

```text
uv run pytest -q tests/test_revision_contract.py tests/test_learning.py
33 passed, 1 warning in 16.36s

uv run pytest -q tests/test_ai_failure_paths.py tests/test_learning.py
37 passed, 1 warning in 20.80s
```

## Browser journey (T016/T017/T030)

```bash
MENTORA_BROWSER_DATABASE_URL=postgresql://postgres@127.0.0.1:55440/mentora_s4_browser_test \
  uv run --project backend python backend/tests/e2e/run_learning_rehearsal.py
cd frontend && API_ORIGIN=http://127.0.0.1:8039 ./node_modules/.bin/next start --hostname 127.0.0.1 --port 3039
uv run --project backend python backend/tests/e2e/browser_learning.py
```

Actual output:

```text
PASS: real search → hold/confirm → shared notes/board → stale-save recovery → two-party consent → completion → two test-provider revisions with all components/source labels → refresh persistence; outsider denied; desktop/mobile no JS errors.
```

The browser check asserts summary, three-day plan, quiz, flashcards, source metadata, source hash, the “not proof of mastery” disclosure, two generations, reload persistence and outsider denial.

## Full verification (T031)

```bash
cd backend && uv run ruff check . && uv run ruff format --check . && uv run pytest -q
cd frontend && npm run lint && npm run build
```

Actual results:

```text
Backend: 56 passed, 1 warning in 27.61s
Ruff: All checks passed! 37 files already formatted
Frontend lint: passed
Frontend build: passed (Next.js 16.4.1)
```

`bun` is not installed in this environment; the frontend checks used the equivalent `npm` scripts. The team CI path remains `bun run lint && bun run build`.

## Security/privacy review (T029)

- Generation is participant-only through service checks plus RLS; outsiders receive 404.
- Both consents are required before provider access; consent/source changes during a call discard output.
- Provider output is rendered as plain text in `frontend/src/app/learn/page.tsx`; no HTML injection path was found.
- No audio/video capture exists in this feature.
- No provider secret is logged; tests use only the deterministic adapter.
- Live provider success, quality, cost and retention remain separate gates and were not run.

## Remaining delivery step (T032)

No commit or pull request was created in this run because the repository contract requires an explicit human request for those actions. The branch is `docs/007-revision-assets`; human review by Hao Lam and Jira evidence update remain required. No task is marked Jira Done from this evidence alone.
