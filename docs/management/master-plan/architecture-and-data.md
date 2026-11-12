# Architecture, data and state machines

Parent: [Master plan](../MASTER_PLAN.md). This is a proposed design to refine against feature specifications and actual implementation, not a description of an existing backend.

## Client–Server and Repository architecture

Mentora uses two complementary architecture patterns: **Client–Server** for request and response between the browser and server, and **Repository** for shared persisted data centered on PostgreSQL. Application subsystems access the shared store through controlled server-side paths and agreed schemas; authentication and authorization apply to every access. The shared data model couples subsystems, so coordinate migrations, ownership and compatibility. Supabase Auth manages identity and the AI provider is an external integration; neither is the central application data repository.

The browser client renders screens, collects and validates input for immediate feedback, holds transient UI state and calls the server. Supabase Auth supplies identity/session tokens. The API verifies tokens and enforces authorization and domain rules; Postgres persists application data. An AI adapter calls a provider on the server. Never rely on browser validation or a hidden button for authorization. Keep provider secrets server-side. Client-side Supabase Auth calls are an identity exception to the application API path, not permission to bypass application rules.

The proposed FastAPI server is a modular monolith. Organize by feature and keep transport, use cases, persistence and external integrations distinct. At the code level, use **repository classes** for application persistence; these are distinct from the Repository architecture pattern: feature-focused repositories expose the queries and writes needed by use cases and encapsulate database details. Prefer concrete repositories and introduce an interface only where it has a useful consumer; avoid generic repository hierarchies around every table. Use cases retain authorization and state-transition decisions and coordinate transaction boundaries; repository methods participate in the caller's transaction rather than committing independently. A use case expresses an action and its rules; a service encapsulates shared domain behavior or an external provider. A task is a bounded work item; use background jobs only when the operation requires them. Transactions are controlled by the application/use-case boundary, not committed piecemeal by unrelated helpers. Return stable error codes for validation, authentication, forbidden, missing resource, conflict and unavailable provider.

Before implementing, agree API contracts for actor, request, success response, errors, idempotency and privacy. Generate or maintain OpenAPI from the implementation; keep examples in the feature spec. Confirm runtime versions and deployment/provider limits against real environments. No performance or free-tier guarantee is established by the old architecture document.

## Proposed relational model

| Table | Fields beyond IDs and timestamps | Rules and indexes |
| --- | --- | --- |
| profiles | auth_user_id, display_name, bio, status, timezone | unique auth user; status is explicit; timezone validated |
| mentor_profiles | profile_id, introduction, verification_status | one per mentor; no public verification claim without a decision |
| subjects | code, name | code unique when present |
| mentor_subjects | mentor_profile_id, subject_id, scope | unique pair |
| availability_slots | mentor_id, starts_at, ends_at, status | start < end; index mentor/time; prevent overlap under concurrent writes |
| bookings | slot_id, learner_id, status, expires_at, brief | one live hold/confirmed booking per slot, including concurrency; foreign keys |
| sessions | booking_id, status, started_at, completed_at | unique booking; only confirmed bookings create sessions |
| session_notes | session_id, content, version, updated_by | unique session; optimistic version check; access limited to participants |
| ai_artifacts | session_id, kind, status, input_version, output, failure_code | distinguish generated, failed and pending; restrict access |
| reviews | booking_id, author_id, rating, text | unique booking/author; rating range and eligibility checked |

Use UTC timestamps; keep a display timezone separately. Choose actual Postgres constraints after a schema spike: an exclusion constraint can prevent overlapping mentor slots; a partial unique index can prevent more than one row in active states, but expiry must be transitioned or reclaimed transactionally because time alone cannot maintain a static index predicate. Lock a slot row before checking/reclaiming a hold and confirming. Migrations must be reversible or have a documented recovery approach; seed data must be clearly synthetic.

## State transitions

The master plan lists all states. Each feature spec must add the actor, triggering command, preconditions, atomic writes, response and failure for each transition. Never let a client select a persisted state directly.

| Command | Actor and preconditions | Atomic result | Important failures |
| --- | --- | --- | --- |
| Create hold | learner; open future slot; not own slot | lock slot; reclaim expired hold if needed; create hold with server expiry | concurrent request loses; unauthorized; slot already booked |
| Confirm | holder; held and server time before expiry | booking confirmed and slot booked in same transaction | expired, cancelled, duplicate request; return current outcome safely |
| Release / expire | holder or server expiry path | hold closed and slot open if still associated | stale request must not release a newer hold |
| Cancel | participant under agreed cancellation policy | booking cancelled, slot reopened only if policy permits | cutoff passed, already completed, wrong actor |
| Complete session | authorized participant under agreed rule | session and booking completed consistently | wrong state, unauthorized, repeat |
| Request artifact | session participant and permitted notes | record input version, request generation | missing input, quota, provider timeout or invalid response |

Explicitly decide cancellation cutoff, who may complete sessions, note retention, review edits and account suspension behavior before implementation. Use integration tests with two transactions for holds and slot overlap, a controllable clock for expiry, and tests for unauthorized transitions and retries. Consider idempotency keys for confirmation and generation; document their lifetime and behavior.

## Security and data lifecycle

Build an actor/resource/action matrix for profile, availability, bookings, notes, AI output and reviews. Test both permitted and denied access, including cross-user IDs. Decide whether the API uses privileged database credentials or user-scoped RLS; if privileged, the API must enforce every rule itself. RLS policies, if enabled, need their own tests. Avoid logging tokens, session notes or raw prompts; minimize provider input and disclose data sharing. Define retention/deletion and consent before real users, especially minors, use the app. No unverified statement about recording, privacy or model behavior belongs in product copy.
