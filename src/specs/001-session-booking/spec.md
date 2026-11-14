# Feature specification: persistent session booking
Performed: Mentora team (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Source attribution retained from the prior version: Author: Codex assisting Hao Lam | Reviewer: pending team review | Editor: Codex

Created: 2026-11-14. Status: implementation specification. Scope: PA3 functional group, UC-03.

## User stories and acceptance scenarios
Performed: Mentora team (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Source attribution retained from the prior version: Author: Codex assisting Hao Lam | Reviewer: pending | Editor: Codex

P1: As a learner, browse mentor availability, hold a slot for ten minutes, enter a study topic and confirm a booking.
- Given a free future slot, when a learner holds it, another learner cannot hold or book it.
- Given the learner owns an unexpired hold, confirming saves one confirmed booking with the study brief.
- Given an expired hold or a slot taken in another browser, confirmation returns a conflict and refreshes availability.
- Given invalid/blank input, the UI and API explain the validation error without storing a booking.

P1: As a learner, return after refresh or server restart and see my saved bookings. I cannot read or cancel another learner's booking.

P2: As a learner, cancel my future booking, release its slot, and see the cancelled record in history. Repeated cancellation is harmless.

P2: As a mentor, publish future availability and see bookings for my own sessions. Learners cannot publish slots. Overlapping availability is rejected.

## Functional requirements
Performed: Mentora team (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Source attribution retained from the prior version: Author: Codex assisting Hao Lam | Reviewer: pending | Editor: Codex

FR-01: React/Next.js calls a Python FastAPI API through a same-origin rewrite.
FR-02: PostgreSQL persists users, sessions, slots, holds and bookings; database row locks serialize competing bookings.
FR-03: The API authenticates an HTTP-only session cookie, derives ownership on the server and enforces PostgreSQL row-level policies for private bookings.
FR-04: Show loading, empty, success, validation, conflict, expired-hold and network-error states with labeled controls and keyboard access.
FR-05: Seed only synthetic demo identities. Demo account selection is explicitly local development authentication, not Google OAuth.
FR-06: Never claim a real Meet link, email, calendar synchronization or AI-generated brief. Calendar export is a downloadable ICS file.
FR-07: Default execution binds to loopback. Demo authentication must be disabled for any production deployment.

## Success criteria and limits
Performed: Mentora team (source); Codex assisting Hao Lam (PA3 revision) | Reviewed: Codex independent advisor (PA3 consistency/attribution); human peer approval pending | Edited: Codex

Source attribution retained from the prior version: Author: Codex assisting Hao Lam | Reviewer: pending | Editor: Codex

The verified browser flow is hold → confirm → refresh → cancel, backed by PostgreSQL. API tests cover two-user isolation, authorization, expired holds, validation, overlap, and competing reservations. Record a narrated video of real browser actions. Google OAuth, Supabase hosting/RLS integration, external calendar/Meet, and deployment remain outside this local rehearsal. The existing constitution's Supabase/Google targets remain unchanged; this uses local PostgreSQL with RLS and clearly disclosed demo sessions, not production authentication.
