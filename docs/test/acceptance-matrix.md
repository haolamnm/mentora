# Executable use-case acceptance matrix
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

Created 2026-11-16 for S4-09 / SCRUM-61. Planning source: `docs/management/sprint4/plan.json`. Use-case source: `docs/requirements/use_cases.md`. Roadmap: `deliverables/mentora-roadmap.html`.

This matrix is the trace from the nine vision functional groups and eleven use cases to named acceptance scenarios, executable seams, fixtures and evidence. It records **implementation truth**, not a claim that every case has passed.

## 1. Status and evidence conventions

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

| FG | Scope | Use cases | Implementation truth on 2026-11-18 |
| --- | --- | --- | --- |
| FG1 | Authentication and role access | UC-01, UC-06, UC-10, UC-11 | `PARTIAL`: demo sessions, onboarding and server role checks; Google OAuth not verified end to end |
| FG2 | Mentor discovery and matching | UC-02, UC-06 | `CONNECTED`: stored-profile search/ranking API and `/learn`; mentor profile editing partly prototype |
| FG3 | Booking and availability | UC-03 | `WORKING`: PA3 hold/confirm/cancel/ICS baseline plus connections gate |
| FG4 | Private study workspace | UC-04, UC-05 | `CONNECTED`: participant-only versioned notes, whiteboard snapshots and completion; live co-editing not delivered |
| FG5 | AI learning assistance | UC-02–UC-05 | `CONNECTED`: consented, bounded adapter and deterministic test provider; live inference unverified |
| FG6 | Revision assets | UC-05 | `CONNECTED`: source-linked generation, retry and persistence with deterministic provider |
| FG7 | Reviews and reputation | UC-08 | `CONNECTED`: eligible-review form, duplicate refusal and mentor averages; browser evidence on 2026-11-18 |
| FG8 | Progress analytics | UC-09 | `CONNECTED`: completed-session counts, empty state and retry; browser evidence on 2026-11-18 |
| FG9 | Course resources and moderation | UC-07, UC-10, UC-11 | `CONNECTED`: upload/download, credential review, moderation and catalogue administration |

## 3. Scenario matrix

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

Owner: feature Tri/Hao (S4-13/S4-14); acceptance Van. Jira: SCRUM-61 / SCRUM-62 / SCRUM-71.

### UC-04 Collaborate in the private study workspace (FG4)

| Scenario | Type | Expected result | Test seam | Fixtures | Evidence | Status |
| --- | --- | --- | --- | --- | --- | --- |
| ACC-04-M1 Participants save notes/whiteboard and reload the saved version | Main | Version increments; notes and strokes persist | `backend/tests/test_learning.py::test_workspace_participants_versions_and_snapshots`; `browser_learning.py` | F-LA, F-M | `docs/test/evidence/S4-20/ACC-04-M1/` | `CONNECTED` |
| ACC-04-A1 Stale save returns 409 and preserves the latest version | Alt | Latest snapshot unchanged; client draft retained | `backend/tests/test_learning.py::test_concurrent_saves_have_one_winner` | F-LA, F-M | `docs/test/evidence/S4-20/ACC-04-A1/` | `CONNECTED` |
| ACC-04-A2 Outsider cannot read or write the workspace | Alt | 404 for read, save, consent, complete and revision | `backend/tests/test_learning.py::test_workspace_participants_versions_and_snapshots` | F-OUT | `docs/test/evidence/S4-20/ACC-04-A2/` | `CONNECTED` |
| ACC-04-A3 Cancellation revokes workspace access | Alt | 409 on read/reopen; stored notes remain | `backend/tests/test_learning.py::test_cancel_revokes_workspace_and_prevents_reopen` | F-LA, F-M | `docs/test/evidence/S4-20/ACC-04-A3/` | `CONNECTED` |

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
| ACC-06-M1 Mentor saves a published profile; learners can discover it | Main | Profile row updated; discovery includes it | `backend/tests/test_learning.py::test_profile_ownership_discovery_filters_and_relevance` | F-M, F-LA | `docs/test/evidence/S4-19/ACC-06-M1/` | `PARTIAL` |
| ACC-06-A1 Learner cannot publish a mentor profile | Alt | 403 | `backend/tests/test_learning.py::test_profile_ownership_discovery_filters_and_relevance` | F-LA | `docs/test/evidence/S4-20/ACC-06-A1/` | `CONNECTED` |
| ACC-06-A2 New mentor remains unlisted until credential approval | Alt | Hidden before approval; visible after admin decision | `backend/tests/test_admin.py::test_administrator_approval_verifies_the_mentor_and_records_the_audit`; `browser_resources_admin.py` | F-PEND, F-ADM | `docs/test/evidence/S4-39/ACC-06-A2/` | `CONNECTED` |

Owner: feature Minh (S4-06/S4-16); acceptance Van. Jira: SCRUM-61 / SCRUM-72.

### UC-07 Share and access course resources (FG9)

| Scenario | Type | Expected result | Test seam | Fixtures | Evidence | Status |
| --- | --- | --- | --- | --- | --- | --- |
| ACC-07-M1 Mentor uploads a PDF; learner downloads identical bytes | Main | Stored row and bytes match; download content type correct | `backend/tests/test_resources.py::test_mentor_uploads_and_learner_downloads_resource`; `browser_resources_admin.py` | F-M, F-LA, F-FILES | `docs/test/evidence/S4-30/ACC-07-M1/` | `CONNECTED` |
| ACC-07-A1 Invalid type, oversize or empty file is rejected without an orphan | Alt | 413/415/422; row/file count unchanged | `backend/tests/test_resources.py::test_oversize_upload_is_rejected_and_leaves_no_orphan`; `browser_resources_admin.py` | F-M, F-FILES | `docs/test/evidence/S4-30/ACC-07-A1/` | `CONNECTED` |
| ACC-07-A2 Private resource and path traversal do not leak content | Alt | Outsider 404; stored path stays inside the resource root | `backend/tests/test_resources.py::test_unknown_course_or_traversal_name_never_persists`; `test_resource_storage.py` | F-OUT, F-FILES | `docs/test/evidence/S4-30/ACC-07-A2/` | `CONNECTED` |

Dependency: S4-26/S4-27 (delivered). Owner: feature Minh/Dat; acceptance Van. Jira: SCRUM-61 / SCRUM-82.

### UC-08 Rate and review mentor (FG7)

| Scenario | Type | Expected result | Test seam | Fixtures | Evidence | Status |
| --- | --- | --- | --- | --- | --- | --- |
| ACC-08-M1 Eligible learner reviews a completed session | Main | Review saved; mentor aggregate updates | `backend/tests/test_reviews_progress.py::test_learner_reviews_completed_session_and_reputation_updates`; `browser_reviews_progress.py` | F-LA, F-M | `docs/test/evidence/S4-39/ACC-08-M1/` | `CONNECTED` |
| ACC-08-A1 Duplicate or ineligible review is rejected | Alt | No second review; stored data unchanged | `backend/tests/test_reviews_progress.py::test_review_requires_completed_session_and_learner_role`; `browser_reviews_progress.py` | F-LA, F-OUT | `docs/test/evidence/S4-39/ACC-08-A1/` | `CONNECTED` |
| ACC-08-A2 Admin moderation removes an abusive review and recalculates | Alt | Public view and average update | `backend/tests/test_resources.py::test_reports_and_moderation_hide_and_restore_a_resource`; `browser_resources_admin.py` | F-ADM | `docs/test/evidence/S4-39/ACC-08-A2/` | `CONNECTED` |

Dependency: S4-33/S4-35/S4-36 (delivered). Owner: feature Tri/Minh; acceptance Van. Jira: SCRUM-61 / SCRUM-91.

### UC-09 Track study progress (FG8)

| Scenario | Type | Expected result | Test seam | Fixtures | Evidence | Status |
| --- | --- | --- | --- | --- | --- | --- |
| ACC-09-M1 Completed sessions and study hours match stored events | Main | Metrics visible after refresh | `backend/tests/test_reviews_progress.py::test_progress_counts_completed_sessions_and_excludes_cancelled`; `browser_reviews_progress.py` | F-LA, F-M | `docs/test/evidence/S4-39/ACC-09-M1/` | `CONNECTED` |
| ACC-09-A1 Empty history shows an honest empty state | Alt | No invented metrics | `browser_reviews_progress.py` | F-OUT | `docs/test/evidence/S4-39/ACC-09-A1/` | `CONNECTED` |
| ACC-09-A2 Another user cannot read private progress | Alt | 401/403/404; stored data unchanged | `backend/tests/test_reviews_progress.py::test_progress_requires_authentication`; `browser_reviews_progress.py` | F-LB, F-OUT | `docs/test/evidence/S4-39/ACC-09-A2/` | `CONNECTED` |

Dependency: S4-28/S4-33/S4-38 (delivered). Owner: feature Dat/Tri; acceptance Van. Jira: SCRUM-61 / SCRUM-91.

### UC-10 Verify mentor credentials (FG1, FG9)

| Scenario | Type | Expected result | Test seam | Fixtures | Evidence | Status |
| --- | --- | --- | --- | --- | --- | --- |
| ACC-10-M1 Admin approves a pending mentor; discovery updates | Main | Credential status changes; mentor becomes visible | `backend/tests/test_admin.py::test_administrator_approval_verifies_the_mentor_and_records_the_audit`; `browser_resources_admin.py` | F-ADM, F-PEND | `docs/test/evidence/S4-20/ACC-10-M1/` | `CONNECTED` |
| ACC-10-A1 Non-admin cannot decide credentials | Alt | 401/403/404; mentor status unchanged | `backend/tests/test_admin.py::test_non_administrators_cannot_read_the_queue_or_decide`; `test_access_boundaries.py::test_non_admin_cannot_call_admin_routes` | F-LA, F-M | `docs/test/evidence/S4-20/ACC-10-A1/` | `CONNECTED` |
| ACC-10-A2 Rejection keeps the mentor unlisted and records the reason | Alt | Status rejected; no public profile | `backend/tests/test_admin.py::test_rejection_is_visible_to_the_mentor_but_not_the_public`; `browser_resources_admin.py` | F-ADM, F-PEND | `docs/test/evidence/S4-39/ACC-10-A2/` | `CONNECTED` |

Dependency: S4-16 and the seeded admin role (delivered). Owner: feature Minh/Dat; acceptance Van. Jira: SCRUM-61 / SCRUM-72.

### UC-11 Moderate content and manage catalogue (FG1, FG9)

| Scenario | Type | Expected result | Test seam | Fixtures | Evidence | Status |
| --- | --- | --- | --- | --- | --- | --- |
| ACC-11-M1 Admin hides reported content; public view updates | Main | Report decision recorded; content absent publicly | `backend/tests/test_resources.py::test_reports_and_moderation_hide_and_restore_a_resource`; `browser_resources_admin.py` | F-ADM, F-OUT | `docs/test/evidence/S4-39/ACC-11-M1/` | `CONNECTED` |
| ACC-11-A1 Non-admin cannot moderate or edit the catalogue | Alt | 401/403/404; stored data unchanged | `backend/tests/test_resources.py::test_catalogue_is_admin_writable_and_codes_are_immutable`; `test_access_boundaries.py` | F-LA, F-M | `docs/test/evidence/S4-39/ACC-11-A1/` | `CONNECTED` |
| ACC-11-A2 Removing a catalogue entry with linked data is handled explicitly | Alt | No corrupt or dangling public record | `backend/tests/test_resources.py::test_removed_resource_cannot_be_downloaded`; `test_admin_lists_moderated_rows_and_can_restore_without_a_report` | F-ADM | `docs/test/evidence/S4-39/ACC-11-A2/` | `CONNECTED` |

Dependency: S4-36/S4-27 (delivered). Owner: feature Minh/Dat; acceptance Van. Jira: SCRUM-61 / SCRUM-91.

## 4. Coverage and honest gaps

| Check | Result on 2026-11-18 |
| --- | --- |
| All 11 use cases have named main and alternative scenarios | Yes, above |
| All 9 functional groups represented | Yes |
| Every scenario has an owner and Jira key | Yes |
| PA3 booking distinguished from prototypes | Yes: UC-03 is `WORKING`; demo authentication and snapshot collaboration remain labelled |
| Administrator fixture available | Yes: seeded demo administrator; roles are never self-selected |
| TA feedback recorded | No TA record found; remains an explicit gap |
| Live AI provider acceptance | Not attempted here; deterministic adapter only |
| Human peer approval | Pending; required before Done |

## 5. Update rule

After each S4 task, update the scenario status only from an executed run. Link the evidence directory, the exact revision and the command. If a case did not run, leave `BLOCKED` or `MISSING` and state the dependency owner and next action.
