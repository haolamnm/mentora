# Implementation plan: PA3 booking
Performed: Mentora team (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Source attribution retained from the prior version: Author: Codex assisting Hao Lam | Reviewer: pending team review | Editor: Codex

## Spec Kit workflow and provenance
Performed: Mentora team (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Source attribution retained from the prior version: Author: Codex assisting Hao Lam | Reviewer: pending | Editor: Codex

Follow the installed `.specify` specification → plan → tasks → implement workflow. These feature artifacts are authored before implementation using the project's existing templates and constitution; do not claim an automated slash-command run or retrospective historical work. Keep the current branch and unrelated changes. No constitution amendment is made.

## Technical design
Performed: Mentora team (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Source attribution retained from the prior version: Author: Codex assisting Hao Lam | Reviewer: pending | Editor: Codex

Frontend: existing Next.js 16 / React 19 application, `/booking`, same-origin `/api` rewrite. Backend: FastAPI/Pydantic, psycopg, PostgreSQL 17 in a dedicated local Docker container and volume. Transactions lock the availability row before holding, confirming or cancelling. Holds expire using database time. A partial unique index prevents two confirmed bookings for a slot. Mentor overlap uses a PostgreSQL exclusion constraint. HTTP-only demo session tokens are random and stored only as SHA256 hashes. RLS policies restrict booking reads/writes to the learner or assigned mentor. A restricted non-owner role executes booking queries with a transaction-local identity; role creation is limited to local bootstrap.

The demo identity selector is a documented local substitute for Google SSO; do not deploy it publicly. Availability, booking and cancellation are real persisted operations. No Meet or LLM calls.

## Verification and delivery
Performed: Mentora team (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Source attribution retained from the prior version: Author: Codex assisting Hao Lam | Reviewer: pending | Editor: Codex

Run API integration tests against an isolated PostgreSQL test database, including contention. Run frontend type/build checks and a real-browser Playwright rehearsal with screenshots/video. Verify database survives API restart. Generate English text-to-speech narration locally, assemble an MP4 from the browser recording, inspect video metadata and frames. Package source, Spec Kit artifacts, setup instructions, evidence and video link instructions, excluding secrets and generated dependencies. YouTube upload needs an authenticated user session and is not complete until a working URL is recorded.
