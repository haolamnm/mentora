# S4-47 persistence and data-regression rehearsal

Performed: Codex assisting Dat Nguyen. Reviewed: human peer review pending. Edited: Codex.

Date: 2026-11-17 Asia/Ho_Chi_Minh

Planning source: `docs/management/sprint4/plan.json`

Base revision: `21cc37d` (`Update_fg9`)
Tested backend source: changes later committed as `e57fafe`. This rehearsal file was extended afterward with frontend check results. The branch has not been peer-approved or merged.

## Environment

Backend checks ran in the repository's WSL environment against the guarded disposable database `mentora_pa3_test`; `backend/tests/conftest.py` refuses to reset other databases. No Supabase or paid AI provider was used.

## Commands and actual results

| Command | Result |
|---|---|
| `wsl.exe --cd /mnt/d/mentora-main-latest/backend -- /home/juanedas/miniconda3/bin/python -m pytest -q` | **181 passed**, 1 Starlette/httpx deprecation warning, 86.33s |
| `wsl.exe --cd /mnt/d/mentora-main-latest/backend -- /home/juanedas/.local/bin/ruff check .` | **All checks passed** |
| `wsl.exe --cd /mnt/d/mentora-main-latest/backend -- /home/juanedas/.local/bin/ruff format --check .` | **78 files already formatted** |
| `...python -m pytest -q tests/test_migrate.py tests/test_prod_schema_compat.py` | **7 passed**, 1 deprecation warning, 3.76s |
| `bun run lint` (frontend) | Passed |
| `bun run build` (frontend) | **Failed, exit 1** after compile, TypeScript and static page generation. Next.js stopped the build with a security advisory for installed `16.4.1`; the published advisory lists versions through `16.4.4` as affected and `16.4.5` as patched ([advisory](https://github.com/advisories/GHSA-mfr8-8qww-v76h), [Next.js release](https://github.com/vercel/next.js/releases/tag/v16.4.5)). Dependency upgrade was kept out of this database-focused change. |

The full suite exercised startup migration on a blank schema, safe reapplication against the compatibility shape, legacy `credentials` upgrade when `id` is absent, foreign-key rejection, workspace and asset persistence, resources, reviews, progress, and two-connection booking races. Restart checks cover booking, workspace/revision, resource download and reputation. Progress fixtures verify multiple ratings, an offset-aware 90-minute session, cancellation exclusion, and learner ownership.

## Findings and limits

- S4-08 discovery now filters and pages in SQL, supports open-slot filtering and rating threshold/order, and uses the profile GIN array indexes. Match relevance remains the existing stored-profile strategy.
- S4-17 lookup plans were checked against the named indexes with sequential scans disabled so the test verifies index eligibility on the small fixture database.
- Migration 005 now upgrades the observed legacy `credentials` shape by adding/backfilling a UUID `id` before creating `credential_decisions.credential_id`. The regression test reproduces the missing-column condition.
- Review editing and review-moderation effects are not implemented or claimed. UC-08 specifies create-only feedback in its main flow; the broader policy for editing/moderating a review needs a product decision before it can affect reputation.
- Rescheduling remains unsupported and is explicitly excluded from the booking claims. No browser journey was run in this rehearsal; persistence and API behavior were checked through the backend suite.
- Independent human PR approval and Jira evidence/status updates are still pending. This report does not mark any Jira issue Done.
- Commit `e57fafe` was pushed to `Update_fg9`. The GitHub connector is not connected and `gh` is unavailable here, so the PR's current state/reviewer request could not be verified; a remote branch push alone is not evidence of peer approval.
