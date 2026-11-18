# PA3 changes from PA2
Performed: Mentora team (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Source attribution retained from the prior version: Author: Codex assisting Hao Lam | Reviewer: pending team review | Editor: Codex

Date: 2026-11-14. Baseline: repository PA2 documents and application prototype before this PA3 implementation. This file records actual changes; no TA feedback or team meeting evidence is invented.

## Project plan
Performed: Mentora team (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Source attribution retained from the prior version: Author: Codex assisting Hao Lam | Reviewer: pending team review | Editor: Codex

Added a dated PA3 implementation update to the project plan with actual delivered scope, requested component owners, acceptance evidence, execution order, dependencies and outstanding risks. Historical planning evidence is retained. The new PA3 implementation plan and task checklist in `src/specs/001-session-booking/` identify the bounded functional group, dependencies and acceptance checks. PA3 submission readiness and missing evidence are listed in `docs/pa3-submission/requirements-audit.md`. Official deadline, current Jira schedule and PA2 TA feedback require team confirmation; this package does not claim the revised project-plan grading requirement is complete merely because a technical plan exists.

## Vision document
Performed: Mentora team (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Source attribution retained from the prior version: Author: Codex assisting Hao Lam | Reviewer: pending team review | Editor: Codex

Added a dated PA3 delivered-increment and environment clarification to the vision document. It preserves the full product target with nine functional groups and distinguishes local demonstration requirements from planned production capabilities. PA3 implements session booking and mentor availability locally. Local HTTP-only demo sessions, PostgreSQL RLS and ICS export do not constitute Google OAuth, Supabase hosting, Google Meet generation, calendar sync or deployed production functionality. Product-scope contradictions and outstanding decisions are identified in the revised use-case document. No final-product feature is silently removed to fit the deadline. TA feedback has not been supplied, so feedback-driven vision revision is not claimed complete.

## Use-case model and specifications
Performed: Mentora team (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Source attribution retained from the prior version: Author: Codex assisting Hao Lam | Reviewer: pending team review | Editor: Codex

The PA3 update checks the 11 use cases against the nine functional groups, repairs specification completeness, distinguishes target product behavior from this local implementation, and embeds prototype evidence alongside the use cases. Added screens include basic and alternative states for learner, mentor and administrator workflows. The booking evidence captures the actual running implementation; other new screens are explicitly UI prototypes.

## Functional implementation and Spec Kit
Performed: Mentora team (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Source attribution retained from the prior version: Author: Codex assisting Hao Lam | Reviewer: pending team review | Editor: Codex

Replaced the simulated React booking page with a Next.js frontend using Bun, Python FastAPI REST endpoints and persistent PostgreSQL data. Added server-owned ten-minute holds, transactional confirmation, confirmed/cancelled history, cancellation, ICS download, mentor availability publication, overlap protection and participant RLS. Added specification, plan and tasks before code; ran the installed Spec Kit prerequisite checker against the feature directory. No automated Spec Kit slash-command execution is claimed.

## Verification, demo and packaging
Performed: Mentora team (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Source attribution retained from the prior version: Author: Codex assisting Hao Lam | Reviewer: pending team review | Editor: Codex

Added real PostgreSQL integration tests, a Playwright browser rehearsal, real implementation screenshots, a reproducible recording script and English synthetic narration. Added local setup and packaging scripts, fresh packaged Git history and submission instructions. Current Jira evidence, real sprint meeting records, team review, course-portal submission remain external completion steps unless separately verified in the submission audit.

## Attribution and AI use
Performed: Mentora team (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Source attribution retained from the prior version: Author: Codex assisting Hao Lam | Reviewer: pending team review | Editor: Codex

Implementation, documentation, tests and narration were generated with Codex at Hao Lam's request. Git author identities are taken from existing repository history and used for user-requested component ownership attribution. This is not evidence that each member independently wrote or reviewed the corresponding changes. Pending human reviews are explicitly marked pending; historical report records are preserved.

The narrated 1:47 Adam demonstration was uploaded as Unlisted to YouTube and Studio confirmed publication: https://youtu.be/tdtqLa71HCs .

## Plan, vision and attribution reconciliation
Performed: Codex assisting Hao Lam | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Replaced contradictory current-plan forecasts with a nine-group booking-first baseline and a current 2026-11-14 delivery target, separate from the stale Jira configuration and unverified portal cutoff. Authentication and Discovery are planned as the two further PA4 groups; the remaining six groups follow in PA5 subject to verified capacity/dates. Current tasks have one owner, a distinct assigned reviewer and a target date; no future meeting attendance is fabricated.

The vision now has unique section numbering, PA2 problem/position tables, preserved stakeholder needs and historical competitor context, three-to-five-sentence feature paragraphs and measurable NFR targets separated from verified behavior. Personal and school-issued Google accounts are eligible without a university-domain gate; use-case consumers are aligned and production Google OAuth remains unimplemented.

Immediate section attribution is standardized across the 26 submitted student-authored Markdown documents. Prior attribution is retained as source history, while the actual independent Codex review and pending human peer approval are separately labeled. The signed team contract, shared agent instructions and source constitution were not amended.

## Sprint 4 learning-core revision - 2026-11-15
Performed: Codex assisting Hao Lam. Reviewed: human peer review pending. Edited: Codex.

- Extend PA3 confirmation with atomic, idempotent participant workspace creation; retain booking/RLS regression behavior.
- Add stored-profile ranking, versioned notes/board snapshots, completion, two-party AI consent and source-linked revision generation/persistence with failure/retry bounds.
- Add the connected /learn path and selected-mentor booking handoff, plus typed API contracts and additive RLS migration.
- Replace the historical architecture's unverified cloud/free-tier claims with C4 L1-L3, actual pattern/source consumers and the local logical deployment diagram.
- Keep real auth, other team groups, rich/live collaboration, real-provider validation and human peer approval explicit; this is no claim of full-app or submission readiness.

## Sprint 4 complete-app revision - 2026-11-17
Performed: Nguyen Minh Duc (assisted by an AI agent). Reviewed: human peer review pending. Edited: AI agent.

Traced against `origin/main` at `6b9767f` (refreshed 2026-11-18 after the UI merges), with the per-group evidence table in `docs/requirements/use_cases.md` §5. Open pull requests are listed as pending and are never counted as merged work.

- **FG1 Authentication and role access (UC-01, UC-10):** Supabase/Google sign-in, three-step server-owned onboarding, learner/mentor roles, HTTP-only sessions with expiry and logout, and administrator credential review with RLS and an append-only audit. Account linking requires a confirmed email. UI: `/login`, `/onboarding`, `/credentials`, `/admin`. Tests: `backend/tests/test_auth.py`, `backend/tests/test_supabase_auth.py`, `backend/tests/test_admin.py`.
- **FG2 Discovery and mentor profile (UC-02, UC-06):** need-first mentor search with stored-profile ranking, public credential badge, mentor profile read/write, `/discover` compare grid and `/mentors/{id}` public profile. There is no mentor **editing** screen (the profile is set during onboarding). `/feed` and `/connections` are UI-only sample prototypes with no backend. Tests: `backend/tests/test_learning.py`, `backend/tests/test_profiles.py`.
- **FG3 Booking and calendar (UC-03):** PA3 hold/confirm/cancel baseline preserved, conflict-free slots, foreign-hold privacy and ICS export; the booking page carries discovery context and a week grid. Tests: `backend/tests/test_booking.py`.
- **FG4 Workspace (UC-04):** one workspace per confirmed booking, versioned notes and whiteboard, cheap sync, participant RLS, completion and read-only behavior; `/study-room` (including focus-room presence/follow), `/post-session` and the saved version-history list. Tests: `backend/tests/test_learning.py`, `backend/tests/test_workspace_sync.py`.
- **FG5 Brief and FG6 revision assets (UC-05):** pre-session brief, two-party AI consent, persisted revision generation with retry and consent bounds, and the wrap-up screen. Tests use the fake provider: `backend/tests/test_brief.py`, `backend/tests/test_learning.py`. No paid live-provider call was made.
- **FG7 Reviews and reputation (UC-08):** learners review a completed session on three bounded ratings plus a comment; eligible-session list, one review per booking, participant-only RLS and an aggregate reputation function that does not expose individual rows; `/reviews` UI. Tests: `backend/tests/test_reviews_progress.py` (review cases).
- **FG8 Progress analytics (UC-09):** authenticated progress summary over completed sessions, cancelled bookings excluded, and the `/progress` screen. Tests: `backend/tests/test_reviews_progress.py` (progress cases).
- **FG9 Resources and moderation (UC-07, UC-11):** validated PDF upload/download/removal, course catalogue, reports and hide/restore/remove moderation with audit rows, plus `/resources`, `/admin/resources` and the shared admin area. Tests: `backend/tests/test_resources.py`; frontend calls go through `lib/resource-api.ts`.

Pending and deliberately not claimed: a mentor profile editing screen, the feed and connections backends (their screens label sample data), real Google consent, hosted object storage and a real AI provider. Human peer review and SCRUM-92/93 reconciliation remain open.
