# Independent complete-app acceptance rehearsal
Performed: Van Phu Duc (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

Date: 2026-11-16 Asia/Ho_Chi_Minh. Task: S4-49 / SCRUM-101. Planning source: `docs/management/sprint4/plan.json`. Scenario source: `docs/test/acceptance-matrix.md`.

## 1. Build tested
Performed: Van Phu Duc (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

Local integration revision `707ef6a` on `integration/s4-acceptance-rehearsal`, composed by merging the task branches below. This is **not** `main` and no PR was merged; the task branches still require human approval.

| Task | Branch | Commit | Result used |
| --- | --- | --- | --- |
| S4-09 | `docs/s4-09-acceptance-matrix` | `cca8814` | Matrix and fixtures |
| S4-10 | `chore/s4-10-auth-booking-regression` | `022e547` | 12 targeted cases |
| S4-19 | `chore/s4-19-discovery-booking-e2e` | `8497907` | Real-browser journey |
| S4-20 | `chore/s4-20-workspace-admin-boundaries` | `ee4a388` | 6 pass, 1 admin skip |
| S4-29 | `chore/s4-29-ai-failure-paths` | `2910bf9` | 4 failure-path cases |
| S4-30 | `chore/s4-30-resource-validation` | `7c040c5` | 7 blocked cases |
| S4-39 | `chore/s4-39-full-app-journeys` | `2f35d6a` | Blocked probe |
| S4-49 | `chore/s4-49-acceptance-rehearsal` | this report | Rehearsal record |

Environment: Docker PostgreSQL 17 on `127.0.0.1:55440`; FastAPI via `run_learning_rehearsal.py` on `127.0.0.1:8039` using the disposable `mentora_s4_browser_test`; Next.js 16.4.1 production build on `127.0.0.1:3039`; Chromium via Playwright 1.65.2. The AI provider was the deterministic test adapter, never Gemini.

## 2. Executed checks
Performed: Van Phu Duc (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

| Check | Command | Actual result |
| --- | --- | --- |
| Backend suite | `cd backend && uv run pytest -q` | `70 passed, 8 skipped, 1 warning in 29.55s` |
| Backend quality | `uv run ruff check . && uv run ruff format --check .` | `All checks passed!`; `41 files already formatted` |
| Frontend lint | `cd frontend && npm run lint` | passed |
| Frontend build | `cd frontend && npm run build` | passed; Next.js 16.4.1 production build |
| PA3 booking browser | `uv run --project backend python backend/tests/e2e/browser_booking.py` | passed: hold, confirm, database-backed refresh, calendar download, isolation, mentor view, cancel, mobile 390px, no browser exceptions |
| Discovery-to-booking | `uv run --project backend python backend/tests/e2e/browser_discovery_booking.py` | passed: discovery, hold, confirmation, reload persistence, second learner denied |
| Learning path | `uv run --project backend python backend/tests/e2e/browser_learning.py` | passed: notes/board, stale-save recovery, consent, completion, test-provider revision, refresh persistence, outsider denial |
| Full-app resources/review/progress/admin | `uv run --project backend python backend/tests/e2e/browser_full_app.py` | `BLOCKED`, exit 2; all four pages 404 and all four APIs absent |

The 8 skipped backend cases are the 7 resource cases blocked by S4-26/S4-27 and the 1 dynamic admin-route guard blocked by S4-05/S4-16.

### Browser isolation finding

Performed: Van Phu Duc (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

An initial attempt to run the three browser scripts in parallel against the same `mentora_s4_browser_test` database produced a false booking failure because another script had already taken the first slot. The run was discarded, the database was reset, and the scripts passed sequentially. Browser acceptance runs must remain sequential or use separate databases; this is a test-infrastructure risk, not a product defect.

## 3. Results by use case
Performed: Van Phu Duc (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

| UC | Result | Evidence | Limitation / blocker |
| --- | --- | --- | --- |
| UC-01 Sign in and onboard | Partial | S4-10 expired-session and role tests; browser sign-in | Synthetic demo selector, not Google OAuth or first-time onboarding |
| UC-02 Discover and match | Pass | S4-19 browser journey; learning discovery tests | Stored-profile ranking only; no verified-credential claim |
| UC-03 Book and manage | Pass | PA3 booking browser; S4-10 regressions; S4-19 | Rescheduling and external calendar sync remain extensions |
| UC-04 Collaborate in workspace | Pass | S4-20 boundary tests; learning browser | Versioned snapshots, not live co-editing |
| UC-05 Complete and revise | Pass with deterministic provider | S4-29 failure tests; learning browser | Live Gemini success, quality, cost and data policy unverified |
| UC-06 Publish profile/scope | Partial | Learning profile API test | Profile editing UI remains prototype; credential approval blocked |
| UC-07 Share/access resources | Blocked | `test_resources.py` 7 skips; evidence S4-30 | No resource API, schema or storage boundary |
| UC-08 Rate and review | Blocked | S4-39 probe; evidence S4-39 | No review screen or service |
| UC-09 Track progress | Blocked | S4-39 probe; evidence S4-39 | No progress screen or aggregation |
| UC-10 Verify credentials | Blocked | S4-20 admin skip; S4-39 probe | No admin role or credential endpoint |
| UC-11 Moderate/catalogue | Blocked | S4-39 probe; evidence S4-39 | No moderation/catalogue implementation |

## 4. Results by functional group
Performed: Van Phu Duc (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

| FG | Status | Evidence |
| --- | --- | --- |
| FG1 Authentication and role access | Partial | Demo sessions, expired-session and role/owner regressions pass; OAuth/admin missing |
| FG2 Discovery and matching | Pass | Connected API and `/learn`; browser journey |
| FG3 Booking and availability | Pass | PA3 baseline plus S4-10 and S4-19 |
| FG4 Private workspace | Pass with snapshot limitation | Versioning, stale save, revocation, outsider denial |
| FG5 AI assistance | Pass with deterministic adapter | Consent, hostile input, timeout, malformed output |
| FG6 Revision assets | Pass with deterministic adapter | Source version/hash, idempotent retry, persistence |
| FG7 Reviews and reputation | Blocked | Missing |
| FG8 Progress analytics | Blocked | Missing |
| FG9 Resources and administration | Blocked | Missing resources, credential review and moderation |

## 5. Blockers and severity
Performed: Van Phu Duc (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

| Blocker | Severity | Owner | Next action |
| --- | --- | --- | --- |
| FG7/FG8/FG9 implementations absent | Critical for complete-app acceptance | Minh, Dat, Tri | Deliver S4-26/27, S4-33/34/35/36/38; then retest S4-30/S4-39 |
| No administrator role or credential endpoint | Critical for UC-10/UC-11 | Minh, Dat | Deliver S4-05/S4-16; add test-only admin fixture |
| Google OAuth/onboarding is not implemented | High | Minh, Tri | Deliver S4-03/S4-05 or keep the demo-auth limitation explicit |
| Live AI inference unverified | High | Hao | Re-run the opt-in live check with explicit authorization; keep deterministic evidence separate |
| TA feedback absent | Process gap | Team | Obtain and record actual TA feedback; do not infer a pass |
| Parallel browser runs share one test DB | Medium test-infrastructure risk | Van | Run sequentially or provision separate databases |

No defect in the implemented PA3/learning slices was found by this rehearsal. That does not mean the missing groups are defect-free; they could not be executed.

## 6. Exit-criteria review
Performed: Van Phu Duc (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

| Criterion | Status |
| --- | --- |
| All 9 functional groups evidenced or explicitly failed | Met: 6 evidenced with limitations, 3 blocked |
| All 11 use cases evidenced or explicitly failed | Met: 6 pass/partial, 5 blocked |
| No critical unresolved defect accepted as complete | Met: missing groups are not marked complete |
| Failed/blocked cases have owners and next actions | Met |
| Actual commands, results and revision recorded | Met |
| Human peer PR approval | Not met on 2026-11-28: PR #111 has no approval |
| Jira evidence update | Not met on 2026-11-28: several merged items are still To Do in Jira (see `project_plan.md` §4.1) |

## 7. Recommendation
Performed: Van Phu Duc (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

**Complete-app acceptance: No-Go.** FG7, FG8, FG9 and administrator access are missing; the complete application cannot be accepted as delivered. This verdict describes revision `707ef6a`; see §8 for the 2026-11-18 FG9 and administrator update.

**Implemented-slice release: Conditional Go.** The PA3 booking slice, stored discovery, versioned workspace, and deterministic revision path pass their executed checks and preserve data across refresh/restart. Any release must keep the missing groups, demo authentication, non-live AI and prototype screens explicitly labeled.

**Human sign-off remains required.** No task is marked Done by this report alone.

Sign-off status on 2026-11-28: the rerun pull request #111 has no GitHub approval, so this report is not signed off. A row is added here when the acceptance owner (Van Phu Duc) and an independent reviewer approve the rerun on the final revision (SCRUM-101).

## 8. 2026-11-18 update — FG9 and administrator flows merged
Performed: Van Phu Duc (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

The 2026-11-16 rehearsal above is retained as the dated record for revision `707ef6a`. After it was recorded, FG9 and the administrator credential flow merged into `main` in PR #85 (`1907e80`, 2026-11-17), so the "Blocked"/"Missing" rows for FG9 no longer describe current source:

| Item | Current source on `main` | Tests |
| --- | --- | --- |
| UC-07 course resources | `features/resources/*`, `009_resources.sql`, `/resources` | `backend/tests/test_resources.py` (13 HTTP cases), `test_resource_storage.py` |
| UC-10 credential review | `features/admin/*`, `/admin` | `backend/tests/test_admin.py` |
| UC-11 moderation/catalogue | reports, hide/restore/remove with audit rows, catalogue create/update | `test_resources.py` moderation and catalogue cases |

Not re-executed for this note: the backend suite needs the Docker PostgreSQL instance, which was not running. The earlier pass/fail counts must not be read as a result for the merged revision. A fresh S4-30/S4-39/S4-49 run is still required before complete-app acceptance, and the No-Go recommendation above remains until that re-run. Known limitations: resource bytes live on the local disk (not durable on a serverless host) and catalogue entries cannot be deleted (codes are immutable).
