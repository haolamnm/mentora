# Feature specification: administrator credential review (SCRUM-68)
Performed: Nguyen Minh Duc (AI-assisted) | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

Created 2026-11-15. Sprint 4 lane: SCRUM-68 (S4-16), FG1/FG2, UC-10. Builds on the `credentials` table and the derived status view from `004_profiles_credentials.sql` (SCRUM-58), and closes the "decision endpoint remains separate work" gap left there.

## Stories and acceptance

A mentor uploads evidence for a claim (degree, certificate, license or experience). An administrator reads the pending queue with that evidence and records one approve or reject decision with a written reason. The mentor sees the outcome and the reason; everyone else only sees the derived badge (`verified`, `pending`, `rejected`, `unverified`). Nobody reviews their own evidence.

Acceptance, covered by `backend/tests/test_admin.py` and the RLS case in `backend/tests/test_profiles.py`:

- A mentor submits evidence and reads only their own rows; `credential_status` becomes `pending` for discovery and the public profile.
- A second pending claim of the same kind is a conflict (409 `credential_pending`), not a second review; a decided kind may be resubmitted.
- Learners and administrators cannot submit credentials (403); a learner or mentor cannot read the queue or decide (403 `admin_required`); anonymous calls are 401.
- Evidence and reason bounds (3–1000 characters each) and the `kind`/`outcome` closed sets are rejected with 422 before storage.
- Approval moves the credential to `approved` and the badge to `verified`; rejection moves it to `rejected` and shows the reason to the mentor only.
- Every decision writes one append-only `credential_decisions` row with `decided_by`, `decided_at` and `reason`; repeating it is 409 `already_decided`, never an overwrite. An unknown id is 404 `credential_not_found`.
- Public reads keep excluding `evidence`, `decision_reason` and reviewer identity; the administrator queue is the only place that returns mentor contact details.

## Constraints and remaining scope

Authorization is decided by the session role in the Service Layer; the request body cannot carry a reviewer, role or target mentor. PostgreSQL row-level security repeats that rule: only an `admin` policy may update `credentials`, and `credential_decisions` accepts an insert only when `decided_by` is the current user and that user is an administrator. A forged mentor write therefore updates zero rows.

The review screens were delivered in SCRUM-111: `frontend/src/app/credentials` for mentor submission, `frontend/src/app/admin` for the queue and decision form, and the typed client `frontend/src/lib/credentials-api.ts`. The screens render only what the server returns; the server still decides every role and outcome. Admin accounts are assigned separately and are never a valid onboarding role, so nobody can grant themselves review rights. Evidence is a text claim in this sprint: there is no file upload, malware scan or document retention policy, and approval means "an administrator read this claim", not a background check.

## Detailed specification of the final product

Written on 2026-12-24 from the merged code and the PA5 test cases. The text above is the original specification and is kept as it was, so this part documents the behaviour; it did not guide the first implementation.

### User stories

| ID | Story | Priority |
| --- | --- | --- |
| US1 | A mentor submits evidence for a grade or certificate and sees the decision with its reason. | P1 |
| US2 | An administrator works through the waiting claims and decides each one with a reason. | P1 |
| US3 | A learner sees whether a mentor was checked, without seeing the evidence. | P1 |

### Functional requirements

- **FR-001**: A claim has one kind (degree, certificate, license or experience) and evidence of 3–1,000 characters.
- **FR-002**: A mentor can have one waiting claim per kind. After a decision, the same kind can be submitted again.
- **FR-003**: Only an administrator reads the queue and decides. The decision needs a reason of 3–1,000 characters.
- **FR-004**: A decision is final: a second one answers 409. Each decision is one added row with the person, the time and the reason.
- **FR-005**: Learners see a state only: verified, pending, rejected or unverified. Evidence, reason and reviewer stay private.

### Edge cases

- Two administrators decide the same claim at once: the first decision counts, the second gets 409.
- A mentor sends the form twice: one claim is stored.
- A mentor with one approved and one rejected claim is shown as verified for the approved one.

### Data

Tables: `credentials`, `credential_decisions` (rows are only added), view `mentor_credential_status`.

### Success criteria

| ID | Criterion | Checked by |
| --- | --- | --- |
| SC-001 | 0 decisions by a person who is not an administrator | TC-10-04 |
| SC-002 | 0 overwritten decisions | TC-10-02 |
| SC-003 | 0 mentors shown as checked without an approval | TC-02-09 |

### Acceptance scenarios

These scenarios are the executed system test cases, so they show what the product does now. `scripts/test_docs.py` keeps the table up to date.

#### UC-10

<!-- generated: scenarios UC-10 -->

| Case | Given | When | Then | Run 10 |
| --- | --- | --- | --- | --- |
| TC-10-01 | A pending degree claim. | 1. The administrator writes a reason and approves. 2. A learner finds the mentor in search. | The claim leaves the queue, an audit record exists and the mentor's card says 'Grades checked'. | Pass |
| TC-10-02 | A rejected claim. | 1. Another administrator approves it. | HTTP 409 "decisions are not overwritten" | Pass |
| TC-10-03 | A pending claim. | 1. Approve with a 2-character reason. | HTTP 422; the claim stays pending. | Pass |
| TC-10-04 | A mentor with their own pending claim. | 1. Read the queue. 2. Approve the claim. | HTTP 403 both times. | Pass |

<!-- /generated -->
