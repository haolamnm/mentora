# Implementation plan: executable complete-app acceptance
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

## Artifacts and seams
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

- `docs/test/acceptance-matrix.md` maps UC-01 to UC-11 to scenarios, tests, fixtures, evidence and truthful status.
- `docs/test/fixtures.md` defines synthetic accounts, file payloads, AI provider doubles and database roles.
- `backend/tests/` holds pytest acceptance through HTTP routes and direct PostgreSQL/RLS checks. `backend/tests/e2e/` holds real-browser journeys against FastAPI, Next.js and PostgreSQL.
- `docs/test/evidence/` holds revision, command, result and screenshot evidence. A failed or blocked run stays visible.
- `specs/003-executable-acceptance/` is the feature specification, plan and task trace for this lane.

## Sequence and dependencies
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

1. S4-09 establishes the matrix, fixtures and status truth.
2. S4-10 extends PA3 auth/booking regressions; it runs before browser work so failures are localized.
3. S4-19 drives discovery, hold and confirmation through the connected `/learn` and `/booking` screens.
4. S4-20 covers workspace cancellation/stale-save boundaries and admin authorization where the admin dependency exists.
5. S4-29 audits existing learning coverage and adds missing consent, hostile input, malformed output, timeout, stale source and retry cases.
6. S4-30 adds resource ownership and file-validation cases after S4-26/S4-27 expose the API and schema. Until then the tests are blocked scaffolding.
7. S4-39 adds browser journeys for resources, reviews, progress, credential review and moderation after the feature owners deliver routes and APIs.
8. S4-49 runs the integrated revision, classifies blockers, retests fixes and produces the acceptance report.

## Verification
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

Run `uv run ruff check . && uv run ruff format --check . && uv run pytest -q` in `backend`, and `bun run lint && bun run build` in `frontend`. Browser checks run only against the explicit isolated test server and the dedicated `mentora_s4_browser_test` database. Record the exact revision, command, result, environment and evidence path. Live provider checks remain opt-in and are not part of this lane.

## Delivery
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

One Conventional Commit branch and PR per atomic task, reviewer Hao Lam. Blocked tests merge only with an explicit skip reason, matrix status and Jira blocker naming the dependency owner and next action. No task becomes Done from scaffolding alone.
