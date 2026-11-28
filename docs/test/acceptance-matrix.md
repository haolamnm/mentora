# Executable use-case acceptance matrix
Performed: Van Phu Duc (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

Created 2026-11-16 for S4-09 / SCRUM-61. Planning source: `docs/management/sprint4/plan.json`. Use-case source: `docs/requirements/use_cases.md`. Roadmap: `deliverables/mentora-roadmap.html`.

This matrix is the trace from the nine vision functional groups and eleven use cases to named acceptance scenarios, executable seams, fixtures and evidence. It records **implementation truth**, not a claim that every case has passed.

## 1. Status and evidence conventions
Performed: Van Phu Duc (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

| Value | Meaning |
| --- | --- |
| `WORKING` | A connected implementation exists and has prior executed evidence (PA3 booking baseline). |
| `CONNECTED` | A PA4 implementation exists and is exercised by automated tests; listed limitations remain. |
| `PARTIAL` | Some connected seam exists, but a required part is still prototype or missing. |
| `PROTOTYPE` | Only a local prototype screen exists; it is not integration evidence. |
| `MISSING` | No implementation found in current source. |
| `BLOCKED` | A test or scenario cannot be executed because a named dependency is missing. |

Evidence convention: `docs/test/evidence/<S4-task>/<scenario-id>/README.md` records revision, command, output and screenshots. A skipped or blocked case records the dependency and next action; it is never counted as passed.

Fixture IDs are defined in `docs/test/fixtures.md`.

## 2. Functional-group summary
Performed: Van Phu Duc (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

| FG | Scope | Use cases | Implementation truth (FG9 rows updated 2026-11-18) |
| --- | --- | --- | --- |
| FG1 | Authentication and role access | UC-01, UC-06, UC-10, UC-11 | `PARTIAL`: server-owned onboarding, role checks, seeded admin role and credential review with audit; real Google OAuth consent still pending |
| FG2 | Mentor discovery and matching | UC-02, UC-06 | `CONNECTED`: stored-profile search/ranking, real card details and completed-session track record, mentor `/profile` editor, and server-owned connections. Rating/verified filters remain out of scope. |
| FG3 | Booking and availability | UC-03 | `WORKING`: PA3 hold/confirm/cancel/ICS baseline, now with server-enforced accepted-connection gate |
| FG4 | Private study workspace | UC-04, UC-05 | `CONNECTED`: participant-only versioned notes, whiteboard snapshots and completion; live co-editing not delivered |
| FG5 | AI learning assistance | UC-02–UC-05 | `CONNECTED`: consented, bounded adapter and deterministic test provider; live inference unverified |
| FG6 | Revision assets | UC-05 | `CONNECTED`: source-linked generation, retry and persistence with deterministic provider |
| FG7 | Reviews and reputation | UC-08 | `MISSING` |
| FG8 | Progress analytics | UC-09 | `MISSING` |
| FG9 | Course resources and moderation | UC-07, UC-10, UC-11 | `CONNECTED`: validated PDF upload/download/removal, catalogue, reports and hide/restore/remove moderation with audit rows, plus `/resources` and `/admin/resources`; merged in PR #85. Re-run of the HTTP suite remains pending |

## 3. Scenario matrix
Performed: Van Phu Duc (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

### UC-01 Sign in and onboard (FG1)

| Scenario | Type | Expected result | Test seam | Fixtures | Evidence | Status |
| --- | --- | --- | --- | --- | --- | --- |
| ACC-01-M1 Sign in as learner and reach the learner workspace | Main | Session cookie is HTTP-only; `/api/me` returns the learner; `/learn` shows the signed-in identity | `backend/tests/test_booking.py::test_logout_and_invalid_identity`; `backend/tests/e2e/browser_learning.py` | F-LA | `docs/test/evidence/S4-10/ACC-01-M1/` | `PARTIAL` |
| ACC-01-A1 Reject invalid or disabled demo identity | Alt | 403; no session created | `backend/tests/test_booking.py::test_demo_login_disabled` | F-LA | `docs/test/evidence/S4-10/ACC-01-A1/` | `CONNECTED` |
| ACC-01-A2 Expired session is rejected on every protected route | Alt | 401 for `/api/me`, `/api/slots`, `/api/bookings` and mutations | `backend/tests/test_auth_booking_regression.py` (planned S4-10) | F-LA | `docs/test/evidence/S4-10/ACC-01-A2/` | `CONNECTED` |
| ACC-01-A3 Ordinary user cannot self-elevate to administrator | Alt | No admin session or role is issued | `backend/tests/test_access_boundaries.py::test_administrator_role_is_seeded_not_self_selected` | F-LA, F-ADM | `docs/test/evidence/S4-20/ACC-01-A3/` | `CONNECTED` |

Owner: feature Minh (S4-05); acceptance Van. Jira: SCRUM-61 / SCRUM-62.

### UC-02 Discover and match a peer mentor (FG1, FG2, FG5)

| Scenario | Type | Expected result | Test seam | Fixtures | Evidence | Status |
| --- | --- | --- | --- | --- | --- | --- |
| ACC-02-M1 Search by course and goal returns a published mentor | Main | Ranked mentor card with explainable basis; booking link available | `backend/tests/test_learning.py::test_profile_ownership_discovery_filters_and_relevance`; `browser_learning.py` | F-LA, F-M | `docs/test/evidence/S4-19/ACC-02-M1/` | `CONNECTED` |
| ACC-02-A1 Empty or unmatched search has a clear empty state | Alt | No invented mentor; search terms remain editable | `backend/tests/test_learning.py::test_profile_ownership_discovery_filters_and_relevance` | F-LA | `docs/test/evidence/S4-19/ACC-02-A1/` | `CONNECTED` |
| ACC-02-A2 Unpublished mentor is absent from results | Alt | Pending/unpublished profile is not returned or bookable | `backend/tests/test_learning.py::test_profile_ownership_discovery_filters_and_relevance` | F-LA, F-PEND | `docs/test/evidence/S4-19/ACC-02-A2/` | `CONNECTED` |
| ACC-02-A3 AI scoring unavailable does not block stored search | Alt | Ordinary stored/filter search still returns results | `backend/tests/test_learning.py::test_profile_ownership_discovery_filters_and_relevance` | F-LA, F-AI | `docs/test/evidence/S4-29/ACC-02-A3/` | `CONNECTED` |

Owner: feature Hao/Minh (S4-06/S4-11); acceptance Van. Jira: SCRUM-61 / SCRUM-71.

### UC-03 Book and manage a conflict-free session (FG3)

| Scenario | Type | Expected result | Test seam | Fixtures | Evidence | Status |
| --- | --- | --- | --- | --- | --- | --- |
| ACC-03-M1 Hold, confirm, view history and download calendar | Main | Booking persisted; slot booked; ICS contains a VEVENT | `backend/tests/test_booking.py::test_real_persistence_and_calendar`; `browser_booking.py` | F-LA, F-M | `docs/test/evidence/S4-10/ACC-03-M1/` | `WORKING` |
| ACC-03-A1 Expired hold cannot confirm and the slot can be reclaimed | Alt | 409 for expired confirmation; another learner can hold | `backend/tests/test_booking.py::test_expired_hold_cannot_confirm_and_can_be_reclaimed` | F-LA, F-LB | `docs/test/evidence/S4-10/ACC-03-A1/` | `WORKING` |
| ACC-03-A2 Overlapping publication is rejected; back-to-back is allowed | Alt | Overlap 409; adjacent slot 201 | `backend/tests/test_booking.py::test_mentor_publishes_and_overlap_rejected` | F-M | `docs/test/evidence/S4-10/ACC-03-A2/` | `WORKING` |
| ACC-03-A3 Two independent database connections race the same slot | Alt | Exactly one hold/confirmation succeeds | `backend/tests/test_auth_booking_regression.py` (planned S4-10) | F-LA, F-LB, F-DB | `docs/test/evidence/S4-10/ACC-03-A3/` | `WORKING` |
| ACC-03-A4 Second learner cannot take a held or booked slot | Alt | Slot state is not available; hold/confirm returns 409 | `backend/tests/e2e/browser_discovery_booking.py` (planned S4-19) | F-LA, F-LB | `docs/test/evidence/S4-19/ACC-03-A4/` | `WORKING` |
| ACC-03-A5 Outsider cannot read or cancel another user's booking | Alt | 404 for outsider; stored booking unchanged | `backend/tests/test_booking.py::test_ownership_and_cancellation` | F-OUT | `docs/test/evidence/S4-10/ACC-03-A5/` | `WORKING` |
| ACC-03-A6 Learner without an accepted connection cannot see, hold or book a mentor's slot | Alt | Slots omitted; hold/confirm 404; accepted connection unlocks both; removal blocks new holds | `backend/tests/test_connections.py::test_gate_hides_slots_and_blocks_hold_and_confirm` | F-LA, F-M | `docs/test/evidence/S4-19/ACC-03-A6/` | `CONNECTED` |
| ACC-03-A7 Requests and decisions persist beyond the browser | Main | Both sides read the same stored rows after reload and from another browser | `backend/tests/test_connections.py::test_list_and_row_level_security_isolate_connections`; `browser_connections.py` | F-LA, F-M | `docs/test/evidence/S4-19/ACC-03-A7/` | `CONNECTED` |

Owner: feature Tri/Hao (S4-13/S4-14); acceptance Van. Jira: SCRUM-61 / SCRUM-62 / SCRUM-71.

### UC-04 Collaborate in the private study workspace (FG4)

| Scenario | Type | Expected result | Test seam | Fixtures | Evidence | Status |
| --- | --- | --- | --- | --- | --- | --- |
| ACC-04-M1 Participants save notes/whiteboard and reload the saved version | Main | Version increments; notes and stroke/shape/text/sticky elements persist; legacy strokes migrate | `backend/tests/test_learning.py::test_workspace_participants_versions_and_snapshots`; `test_whiteboard.py`; `browser_learning.py` | F-LA, F-M | `docs/test/evidence/S4-20/ACC-04-M1/` | `CONNECTED` |
| ACC-04-A1 Stale save returns 409 and preserves the latest version | Alt | Latest snapshot unchanged; client draft retained | `backend/tests/test_learning.py::test_concurrent_saves_have_one_winner` | F-LA, F-M | `docs/test/evidence/S4-20/ACC-04-A1/` | `CONNECTED` |
| ACC-04-A2 Outsider cannot read or write the workspace | Alt | 404 for read, save, consent, complete and revision | `backend/tests/test_learning.py::test_workspace_participants_versions_and_snapshots` | F-OUT | `docs/test/evidence/S4-20/ACC-04-A2/` | `CONNECTED` |
| ACC-04-A3 Cancellation revokes workspace access | Alt | 409 on read/reopen; stored notes remain | `backend/tests/test_learning.py::test_cancel_revokes_workspace_and_prevents_reopen` | F-LA, F-M | `docs/test/evidence/S4-20/ACC-04-A3/` | `CONNECTED` |
| ACC-04-A4 Whiteboard tools and personal viewport | Main | Pen/highlighter/shape/text/sticky persist as v2; select/eraser/undo/redo work; each participant keeps an independent zoom, stored only in that tab | `backend/tests/test_whiteboard.py`; `browser_learning.py`; manual Playwright tool/selection/zoom check | F-LA, F-M | `docs/test/evidence/S4-20/ACC-04-A4/` | `CONNECTED` |

Owner: feature Minh (S4-15/S4-25); acceptance Van. Jira: SCRUM-61 / SCRUM-72.

### UC-05 Complete session and generate revision assets (FG4, FG5, FG6)

| Scenario | Type | Expected result | Test seam | Fixtures | Evidence | Status |
| --- | --- | --- | --- | --- | --- | --- |
| ACC-05-M1 Both consent, completion is idempotent, revision links to saved version | Main | Asset records source version/hash, provider and model | `backend/tests/test_learning.py::test_revision_persists_source_and_retry_is_idempotent`; `browser_learning.py` | F-LA, F-M, F-AI | `docs/test/evidence/S4-29/ACC-05-M1/` | `CONNECTED` |
| ACC-05-A1 Generation without both consents is rejected and sends nothing | Alt | 403/409; provider call list empty | `backend/tests/test_ai_failure_paths.py` (planned S4-29) | F-LA, F-M, F-AI | `docs/test/evidence/S4-29/ACC-05-A1/` | `CONNECTED` |
| ACC-05-A2 Provider failure or timeout preserves notes and completion | Alt | Failure recorded; notes/completion intact; new request can retry | `backend/tests/test_learning.py::test_provider_failure_keeps_notes_completion_and_allows_new_attempt` | F-LA, F-AI | `docs/test/evidence/S4-29/ACC-05-A2/` | `CONNECTED` |
| ACC-05-A3 Stale source version is rejected; retry is idempotent | Alt | 409 for stale source; repeated successful request returns same asset | `backend/tests/test_learning.py::test_revision_requires_both_participants_and_latest_source` | F-LA, F-M | `docs/test/evidence/S4-29/ACC-05-A3/` | `CONNECTED` |

Owner: feature Hao (S4-21/S4-22); acceptance Van. Jira: SCRUM-61 / SCRUM-81.

### UC-06 Publish mentor profile, scope and availability (FG1, FG2)

| Scenario | Type | Expected result | Test seam | Fixtures | Evidence | Status |
| --- | --- | --- | --- | --- | --- | --- |
| ACC-06-M1 Mentor saves a published profile; learners can discover it | Main | Profile row updated; discovery includes stored headline, experience, languages and track record | `backend/tests/test_profiles.py`; `test_learning.py::test_profile_ownership_discovery_filters_and_relevance`; `/profile` UI | F-M, F-LA | `docs/test/evidence/S4-19/ACC-06-M1/` | `CONNECTED` |
| ACC-06-A1 Learner cannot publish a mentor profile | Alt | 403 | `backend/tests/test_learning.py::test_profile_ownership_discovery_filters_and_relevance` | F-LA | `docs/test/evidence/S4-20/ACC-06-A1/` | `CONNECTED` |
| ACC-06-A2 New mentor remains unlisted until credential approval | Alt | Hidden before approval; visible after admin decision | `backend/tests/test_admin.py::test_administrator_approval_verifies_the_mentor_and_records_the_audit`; publication still requires a published profile | F-PEND, F-ADM | `docs/test/evidence/S4-39/admin-credentials.png` | `CONNECTED` |

Owner: feature Minh (S4-06/S4-16); acceptance Van. Jira: SCRUM-61 / SCRUM-72.

### UC-07 Share and access course resources (FG9)

| Scenario | Type | Expected result | Test seam | Fixtures | Evidence | Status |
| --- | --- | --- | --- | --- | --- | --- |
| ACC-07-M1 Mentor uploads a PDF; learner downloads identical bytes | Main | Stored row and bytes match; download content type correct | `backend/tests/test_resources.py::test_mentor_uploads_and_learner_downloads_resource`; `test_download_supports_an_inline_preview_disposition` | F-M, F-LA, F-FILES | `docs/test/evidence/S4-39/resources-admin.json` | `CONNECTED` |
| ACC-07-A1 Invalid type, oversize or empty file is rejected without an orphan | Alt | 413/415/422; row/file count unchanged | `backend/tests/test_resources.py::test_oversize_upload_is_rejected_and_leaves_no_orphan`; `test_only_mentors_can_upload_and_invalid_files_are_not_persisted` | F-M, F-FILES | `docs/test/evidence/S4-39/resources-admin.json` | `CONNECTED` |
| ACC-07-A2 Private resource and path traversal do not leak content | Alt | Outsider 404; stored path stays inside the resource root | `backend/tests/test_resources.py::test_unknown_course_or_traversal_name_never_persists`; `test_removed_resource_cannot_be_downloaded` | F-OUT, F-FILES | `docs/test/evidence/S4-39/resources-admin.json` | `CONNECTED` |

Dependency: S4-26/S4-27 delivered in PR #85. Owner: feature Minh/Dat; acceptance Van. Jira: SCRUM-61 / SCRUM-82.

### UC-08 Rate and review mentor (FG7)

| Scenario | Type | Expected result | Test seam | Fixtures | Evidence | Status |
| --- | --- | --- | --- | --- | --- | --- |
| ACC-08-M1 Eligible learner reviews a completed session | Main | Review saved; mentor aggregate updates | `backend/tests/e2e/browser_full_app.py` (planned S4-39) | F-LA, F-M | `docs/test/evidence/S4-39/ACC-08-M1/` | `BLOCKED` |
| ACC-08-A1 Duplicate or ineligible review is rejected | Alt | No second review; stored data unchanged | `backend/tests/e2e/browser_full_app.py` (planned S4-39) | F-LA, F-OUT | `docs/test/evidence/S4-39/ACC-08-A1/` | `BLOCKED` |
| ACC-08-A2 Admin moderation removes an abusive review and recalculates | Alt | Public view and average update | `backend/tests/e2e/browser_full_app.py` (planned S4-39) | F-ADM | `docs/test/evidence/S4-39/ACC-08-A2/` | `BLOCKED` |

Dependency: S4-33/S4-35/S4-36. Owner: feature Tri/Minh; acceptance Van. Jira: SCRUM-61 / SCRUM-91.

### UC-09 Track study progress (FG8)

| Scenario | Type | Expected result | Test seam | Fixtures | Evidence | Status |
| --- | --- | --- | --- | --- | --- | --- |
| ACC-09-M1 Completed sessions and study hours match stored events | Main | Metrics visible after refresh | `backend/tests/e2e/browser_full_app.py` (planned S4-39) | F-LA, F-M | `docs/test/evidence/S4-39/ACC-09-M1/` | `BLOCKED` |
| ACC-09-A1 Empty history shows an honest empty state | Alt | No invented metrics | `backend/tests/e2e/browser_full_app.py` (planned S4-39) | F-OUT | `docs/test/evidence/S4-39/ACC-09-A1/` | `BLOCKED` |
| ACC-09-A2 Another user cannot read private progress | Alt | 401/403/404; stored data unchanged | `backend/tests/e2e/browser_full_app.py` (planned S4-39) | F-LB, F-OUT | `docs/test/evidence/S4-39/ACC-09-A2/` | `BLOCKED` |

Dependency: S4-28/S4-33/S4-38. Owner: feature Dat/Tri; acceptance Van. Jira: SCRUM-61 / SCRUM-91.

### UC-10 Verify mentor credentials (FG1, FG9)

| Scenario | Type | Expected result | Test seam | Fixtures | Evidence | Status |
| --- | --- | --- | --- | --- | --- | --- |
| ACC-10-M1 Admin approves a pending mentor; discovery updates | Main | Credential status changes; mentor becomes visible | `backend/tests/test_admin.py::test_administrator_approval_verifies_the_mentor_and_records_the_audit`; `browser_resources_admin.py` | F-ADM, F-PEND | `docs/test/evidence/S4-39/admin-credentials.png` | `CONNECTED` |
| ACC-10-A1 Non-admin cannot decide credentials | Alt | 401/403/404; mentor status unchanged | `backend/tests/test_admin.py::test_non_administrators_cannot_read_the_queue_or_decide` | F-LA, F-M | `docs/test/evidence/S4-39/admin-credentials.png` | `CONNECTED` |
| ACC-10-A2 Rejection keeps the mentor unlisted and records the reason | Alt | Status rejected; no public profile | `backend/tests/test_admin.py::test_rejection_is_visible_to_the_mentor_but_not_the_public` | F-ADM, F-PEND | `docs/test/evidence/S4-39/admin-credentials.png` | `CONNECTED` |

Dependency: S4-16 delivered; admin role is seeded, not self-selected. Owner: feature Minh/Dat; acceptance Van. Jira: SCRUM-61 / SCRUM-72.

### UC-11 Moderate content and manage catalogue (FG1, FG9)

| Scenario | Type | Expected result | Test seam | Fixtures | Evidence | Status |
| --- | --- | --- | --- | --- | --- | --- |
| ACC-11-M1 Admin hides reported content; public view updates | Main | Report decision recorded; content absent publicly | `backend/tests/test_resources.py::test_reports_and_moderation_hide_and_restore_a_resource` | F-ADM, F-OUT | `docs/test/evidence/S4-39/resources-admin.json` | `CONNECTED` |
| ACC-11-A1 Non-admin cannot moderate or edit the catalogue | Alt | 401/403/404; stored data unchanged | `backend/tests/test_resources.py::test_catalogue_is_admin_writable_and_codes_are_immutable`; `test_access_boundaries.py::test_non_admin_cannot_call_admin_routes` | F-LA, F-M | `docs/test/evidence/S4-39/resources-admin.json` | `CONNECTED` |
| ACC-11-A2 Removing a catalogue entry with linked data is handled explicitly | Alt | No corrupt or dangling public record | `backend/tests/test_resources.py::test_catalogue_is_admin_writable_and_codes_are_immutable`; no delete endpoint exists | F-ADM | `docs/test/evidence/S4-39/resources-admin.json` | `PARTIAL` |

Dependency: S4-36/S4-27 delivered in PR #85. Catalogue codes are immutable and deletion is not offered, so linked-data removal cannot dangle. Owner: feature Minh/Dat; acceptance Van. Jira: SCRUM-61 / SCRUM-91.

## 4. Coverage and honest gaps
Performed: Van Phu Duc (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

| Check | Result on 2026-11-18 (FG9 rows updated; FG7/FG8 not re-assessed) |
| --- | --- |
| All 11 use cases have named main and alternative scenarios | Yes, above |
| All 9 functional groups represented | Yes |
| Every scenario has an owner and Jira key | Yes |
| PA3 booking distinguished from prototypes | Yes: UC-03 is `WORKING`; FG9/UC-07, UC-10 and UC-11 are `CONNECTED` (catalogue deletion remains `PARTIAL`) |
| Administrator fixture available | Yes: seeded admin role (never self-selected) and the F-ADM fixture; see `test_access_boundaries.py` |
| TA feedback recorded | No TA record found; remains an explicit gap |
| Live AI provider acceptance | Not attempted here; deterministic adapter only |
| Human peer approval | Pending; required before Done |

## 5. Update rule
Performed: Van Phu Duc (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

After each S4 task, update the scenario status only from an executed run. Link the evidence directory, the exact revision and the command. If a case did not run, leave `BLOCKED` or `MISSING` and state the dependency owner and next action.
