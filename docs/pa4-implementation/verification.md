# Hao learning-core verification - 2026-11-15
Performed: Codex assisting Hao Lam. Reviewed: automated checks and visual inspection; human peer approval pending. Edited: Codex.

## Executed checks
Performed: Codex assisting Hao Lam. Reviewed: automated checks; human peer approval pending. Edited: Codex.

- `cd backend && .venv/bin/python -m pytest -q`: 46 passing tests, comprising the existing 17 PA3 booking tests and 29 learning cases. Before the final rollback case was added, 45 tests also passed with `MENTORA_TEST_DATABASE_URL=postgresql://postgres@127.0.0.1:55440/mentora_pa3_test` on the dedicated Sprint 4 PostgreSQL 17 Docker service.
- After the local disk/runtime interruption, final source was rechecked on an isolated UTF-8 PostgreSQL 18.6 process at port 55441 using the same exact disposable test database name: 46 passed in 2.69s. No project database or shared Docker service was restarted or removed. This second runtime used the temporary embedded-postgres tool, not an application dependency. A SQL_ASCII initialization attempt failed and was replaced with a fresh UTF-8 cluster; it is not recorded as a passing run.
- `cd ui-prototype && bun run lint && bun run build`: passed, including TypeScript and static generation of /learn. Minimal pre-existing JSX escaping/unused-import/PostCSS lint issues were corrected without changing prototype behavior.
- Ruff check and format passed for the new learning modules and tests; `bash -n scripts/start_sprint4.sh`, Compose configuration and `git diff --check` passed. The dedicated Docker DB was created and reached healthy before the unrelated daemon interruption.
- Chromium browser rehearsal exercises actual Next.js/FastAPI/PostgreSQL traffic in two separate account contexts: mentor search; selected-mentor booking; hold/confirm; workspace creation; note and drawn-board save; mentor edit; stale learner save with preserved draft; explicit refresh; both participant consents; completion; deterministic test-provider generation; refresh persistence; outsider denial. Desktop 1440px and mobile 390px had no JS errors or document overflow.
- Architecture Mermaid context, subsystem, frontend/backend component and logical deployment views rendered successfully. Updated architecture/README/Changes PDF exports were rendered to page images and visually inspected.

Backend checks include hold/confirmation/save concurrency; participant and foreign-origin denial; direct PostgreSQL RLS reads and forged consent writes; immutable note versions; repeated migrations preserving bookings; completion/cancellation behavior; source pinning, mid-call consent revocation, pending-job recovery, request idempotency and attempt limits; empty/hostile input; malformed/refused/oversized/provider failure output. A schema-valid model result is not educational-quality validation.

## Reproduce the isolated browser check
Performed: Codex assisting Hao Lam. Reviewed: human peer review pending. Edited: Codex.

Start the explicit test server (never against real demo data):

```bash
backend/.venv/bin/python backend/tests/run_learning_rehearsal.py
```

Its fixed local database is mentora_s4_browser_test on port 55439. If using another local PostgreSQL port, set MENTORA_BROWSER_DATABASE_URL with host 127.0.0.1 and that exact database name; other names/hosts are refused. This script imports a deterministic test provider explicitly; the application has no environment flag that enables it.

Start Next on port 3039 with its normal API rewrite to 8039, then run:

```bash
backend/.venv/bin/python backend/tests/browser_learning.py
```

The final browser rerun used the isolated PostgreSQL port 55441 while Docker was unavailable. Screenshots are stored under `screenshots/` and clearly identify the test-only provider. These are synthetic test records, not actual student work or real Gemini inference.

## Remaining gates and integration audit
Performed: Codex assisting Hao Lam. Reviewed: human peer review pending. Edited: Codex.

- Real Gemini provider/model choice and permission to use the inherited key were requested; no answer had arrived when this record was prepared. No inherited cross-project key was used and no live inference/cost/privacy claim is made. Application AI defaults to unavailable until project-scoped configuration is supplied.
- SCRUM-93 whole-app acceptance still depends on teammate real auth, reviews, progress, resource/admin, rich editing and live collaboration. Their prototype screens were not relabeled as finished. This PR supplies learning contracts and a working connected path, not all remaining groups.
- Human teammate PR approval, actual course feedback, final full-app tests, genuine process records and submission readiness remain separate gates. No task is marked Done merely because these automated checks pass.
