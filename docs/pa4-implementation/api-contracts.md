# Mentora API contracts
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

## Shared contract
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

This file summarises every route on `main` (2026-11-28). The canonical input and typed success models are served at `GET /openapi.json` (interactive at `/docs`) on FastAPI :8039. Browser calls go through the same-origin `/api` rewrite. Identity comes from a Supabase access token (`Authorization: Bearer`) or the HTTP-only `mentora_session` cookie, never from user IDs in a request. Learning failure detail is `{ "code": "stale_notes", "message": "..." }`; legacy PA3 endpoints retain string detail. The shared learningApi client handles both. Private responses are no-store; mutating requests reject explicit foreign origins.

All endpoints except `GET /api/health`, `GET /api/auth/config`, `GET /api/auth/providers`, the Google start/callback redirects and the demo account endpoints require a signed-in user. Missing/foreign IDs: 404; cancelled/completed/stale transitions: 409; role/consent denial: 403; malformed input: 422; unavailable provider: 503; invalid provider output: 502; rate limit: 429. Raw provider errors and credentials are never returned.

## Authentication / onboarding
Performed: Nguyen Minh Duc (AI-assisted) | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

| Route | Purpose |
| --- | --- |
| `GET /api/auth/config` | Which sign-in methods the UI may show: `google_enabled`, `supabase_google_enabled`, `demo_enabled`; no secrets |
| `GET /api/auth/providers` | `{google, demo}` for the API's own Google OAuth flow and the demo selector |
| `GET /api/auth/google/start` | 302 to Google with a single-use 10-minute state (fallback flow) |
| `GET /api/auth/google/callback` | Always redirects to the web app: `/learn` with a session cookie, `/onboarding?ticket=…` for a first-time identity, `/login?error=<code>` on failure |
| `POST /api/auth/onboarding` | First-time role choice. With a Supabase Bearer token: `{role, display_name, next}` → `{user, redirect_to}`. With a ticket from the fallback flow: `{ticket, role}` → user plus session cookie |
| `GET /api/me` | The signed-in user; a Supabase user without an app account gets a `status: "pending"` user so the client can send them to onboarding |
| `POST /api/auth/logout`, `POST /api/logout` | Revoke the presented session and clear the cookie |
| `GET /api/demo/accounts`, `POST /api/demo/login` | Synthetic accounts, only when `MENTORA_DEMO_AUTH=1` (otherwise 404) |

Two identity sources are live. In production, Google sign-in runs through Supabase Auth: the browser receives a Supabase session (PKCE) and sends its access token as `Authorization: Bearer`; the API verifies it with Supabase (`GET /auth/v1/user`) on each request. The API's own Google OAuth flow remains as a fallback when the Supabase Google provider is off. Every other route answers 403 "Finish onboarding" until a Supabase user has an app account.

`role` accepts only `learner` or `mentor`; `admin` is never self-selected and extra fields are rejected with 422. A ticket is single use (15 minutes); replay gives 409 `ticket_invalid`, a duplicate identity or reused email gives 409 `account_exists`. A Supabase identity is linked to an existing account by e-mail only when Supabase confirms the address, and an account linked to another sign-in returns 409.

Cookie sessions are `HttpOnly`, `SameSite=Strict`, `Secure` on HTTPS, stored as SHA-256 hashes with a configurable lifetime (`MENTORA_SESSION_HOURS`, default 8). Missing or expired sessions are 401; an invalid Supabase token is 401 `invalid_token`; unconfigured Supabase is 503 `supabase_not_configured`. Mentora stores no passwords.

## Discovery / profile
Performed: Lam Chi Hao (AI-assisted), Nguyen Minh Duc (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

GET /api/mentors accepts course, subject, level, goal, limit (1-50) and offset (0-10000). Returns items/total/limit/offset/strategy. Course/subject normalize case, level is case-insensitive. Each item includes stored profile, headline, experience, languages, `member_since`, the stored completed-session `track_record`, available slots and explicit score signals with `max_points`. Empty strings/arrays and zero counters are real "not added yet" values; the server never fabricates sample data. Points are not probabilities or verified qualifications. AI failure cannot break this query.

`GET /api/mentors/{mentor_id}` returns the same stored card details plus a neutral match envelope and a real credential status. `PUT /api/mentors/me/profile` accepts the optional detail fields; omitting them preserves stored values, while an explicit empty value clears them. A mentor-only `/profile` screen edits and publishes these values.

## Mentor connections (FG2 gate)
Performed: Nguyen Minh Duc (AI-assisted) | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

`GET /api/connections` returns only the caller's sent (learner) or received (mentor) requests, newest first. `POST /api/connections` (learner only) accepts `{mentor_id,message,course}`: `201` for a new request, `200` with the same id while a pending/accepted request exists, `404` for an unknown or unpublished mentor. `POST /api/connections/{id}/accept|decline` is the named mentor only; a second decision returns `409 not_pending`, outsiders get `404`. `DELETE /api/connections/{id}` removes a request/connection (`204`). PostgreSQL RLS limits every row to its two participants.

The booking gate is server-owned: a learner without an accepted connection does not see that mentor in `GET /api/slots` (except a slot they already hold), and both `POST /api/slots/{id}/hold` and `POST /api/bookings` return `404`. Removing a connection blocks new holds but does not cancel confirmed bookings.

PUT /api/mentors/me/profile accepts bio, courses, subjects, school_level, teaching_scope, out_of_scope and published; only the current mentor can write. Courses/subjects are normalized codes; scope lists are bounded prose (1–200 characters, at most 20 unique items). `GET /api/mentors/me/profile` is the owner read: unpublished values included, defaults returned for a mentor who has never saved. `GET /api/mentors/{mentor_id}` is the public-safe read: published and mentor-role only (otherwise 404) and limited to user_id, name, bio, courses, subjects, school_level, teaching_scope, out_of_scope, available_slots and credential_status. `published`, email and every credential evidence/decision field stay private; the response model, not a hand-written filter, enforces that.

`credential_status` is derived from stored credential records, never asserted by the profile: `verified` when an approved credential exists, else `pending`, else `rejected`, else `unverified`. Discovery returns the same value both at item level and in `match.credential_status`; points remain relevance points, not verified qualifications. Uploading the evidence and deciding it are separate endpoints, documented under credential review below. Tri can wire existing screens using src/lib/learning-api.ts; /learn already supplies a connected path. Selected mentor handoff: /booking?mentor=<user_id>.

## Credential review (administration)
Performed: Nguyen Minh Duc (AI-assisted) | Reviewed: Le Nguyen Anh Tri | Edited: Lam Chi Hao (AI-assisted)

A mentor submits evidence; an administrator decides. Neither step accepts an identity, role or outcome from the body.

`POST /api/mentors/me/credentials` (mentor role only, otherwise 403 `mentor_required`) accepts `{ "kind": "degree" | "certificate" | "license" | "experience", "evidence": "..." }` (3–1000 characters) and returns 201 with the stored row, always `status: "pending"`. A second pending claim of the same kind returns 409 `credential_pending`; once decided, that kind may be submitted again. `GET /api/mentors/me/credentials` is the owner read: the mentor's own rows plus the derived `credential_status`. Only the owner and administrators can see a row; PostgreSQL row-level security enforces it as well.

`GET /api/admin/credentials?status=pending|approved|rejected|` (administrator only, otherwise 403 `admin_required`) is the review queue: credential id, mentor id/name/email (contact is legitimate here), kind, evidence, status, submitted_at and the mentor's derived credential status. Empty `status` lists everything.

`POST /api/admin/credentials/{credential_id}/decision` accepts `{ "outcome": "approved" | "rejected", "reason": "3–1000 characters" }` and returns the decision with `decided_by`, `decided_at` and the mentor's new `credential_status`. Decisions are append-only: the credential row stores the current state and `credential_decisions` stores who decided, when and why. Repeating a decision returns 409 `already_decided` instead of overwriting it; an unknown id is 404 `credential_not_found`; an outcome outside the two values is 422. Only an administrator policy can move a credential out of `pending`, so a mentor cannot approve their own evidence even by forging a request. Deciding a credential changes the public badge (`verified`/`rejected`) for discovery and the public profile; the evidence and reason never become public.

## Booking / workspace
Performed: Lam Chi Hao (AI-assisted), Nguyen Minh Duc (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

| Route | Purpose |
| --- | --- |
| `GET /api/slots` | Open slots; a learner sees only mentors with an accepted connection (plus a slot they hold) |
| `POST /api/slots` | Mentor publishes a slot, `duration_minutes` 30–120 (default 60); overlapping availability is 409 |
| `POST /api/slots/{id}/hold` | Learner holds a slot for 10 minutes; not connected or taken → 404 or 409 |
| `POST /api/bookings` | Learner confirms a held slot with `topic` (3–160) and optional `notes` (≤ 2000); creates the workspace in the same transaction |
| `GET /api/bookings` | The caller's bookings as learner or mentor |
| `POST /api/bookings/{id}/cancel` | Cancel a confirmed, not yet completed booking |
| `GET /api/bookings/{id}/calendar` | `.ics` calendar file |
| `PUT /api/bookings/{id}/brief`, `GET /api/bookings/{id}/brief` | Meowtor session brief (FG5), written by the learner: `goal` (1–500), `background` (≤ 1000), `stuck_points` (≤ 1000); read-only once the session is completed or cancelled |
| `POST /api/workspaces/{id}/complete` | Participant marks the session complete; notes become read-only |

POST /api/bookings keeps PA3 input and id/status output, adding workspace_id. Workspace insert is in the same transaction. POST /api/bookings/{id}/workspace authorizes and idempotently opens/backfills legacy confirmed bookings. GET /api/workspaces/{id} returns participants/context, current version, notes/board, consents and revisions.

PUT /api/workspaces/{id}/notes input:

```json
{"expected_version":0,"notes":"Saved notes","whiteboard":{"version":2,"background":"dots","elements":[{"id":"pen-1","kind":"stroke","tool":"pen","color":"#2346D5","width":3,"points":[{"x":0.2,"y":0.3},{"x":0.7,"y":0.6}]}]}}
```

Notes preserve whitespace, maximum 12,000 characters. Whiteboard v2 supports stroke (pen/highlighter), shape (line/arrow/rect/ellipse), text and sticky-note elements; legacy `{strokes:[...]}` payloads are converted to pen strokes. Limits: 200 elements, 2,000 points per stroke, 20,000 board points, bounded text and `#RRGGBB` colours. Every coordinate is finite in [0, 1]. Zoom, pan and selection are per-user view state and are not part of this payload. Success returns the full current snapshot. A stale version returns 409 and never overwrites another save: keep the draft and ask before discarding it. Snapshot synchronization is not live CRDT state.

`GET /api/workspaces/{id}/versions` lists saved snapshots newest first: `{items,total,current_version}`, each item carrying `version`, `author_id`, `created_at`, `notes_length`, `whiteboard_strokes`, `whiteboard_elements` and `is_current`. Note bodies and board content are deliberately not repeated — the history is a timeline, and the snapshot remains the place to read content.

`GET /api/workspaces/{id}/sync?since_version=N` is the polling contract for collaborators: `{since_version,current_version,changed,completed_at}`. `changed` is a plain version comparison, so a waiting participant can poll cheaply and refetch the snapshot only when it is true. Completion does not create a version, so `completed_at` must be read from the same reply: a session can be completed with `changed: false`. Both endpoints answer only the two participants (outsider or unknown workspace → 404, cancelled booking → 409) and never send notes, board or consent data on the polling path.

S4-15 review note: the existing save path was reviewed against these acceptance cases. Version allocation happens while the booking and workspace rows are locked, and `workspace_versions` has a `(workspace_id, version)` primary key, so two concurrent saves cannot both win; the loser receives 409 `stale_notes` (covered by `test_concurrent_saves_have_one_winner`). Lock order is always booking → workspace, so completion, cancellation and note saves cannot deadlock. Two hardening observations are recorded instead of changed here: reads take the same row locks as writes for a coherent snapshot, which is correct but coarser than necessary at scale, and cancellation is detected by the participant query rather than a stored flag.

POST /api/workspaces/{id}/complete requires one saved snapshot, is idempotent and makes it read-only. Completion is independent of AI success and prevents cancellation. Do not change PA3's booking status enum: workspaces.completed_at is the handoff for Minh's reviews and Dat's progress. Completion is a participant action, not verified attendance.

## Course resources (FG9 / UC-07)
Performed: Nguyen Pham Tuan Dat | Reviewed: Van Phu Duc | Edited: Lam Chi Hao (AI-assisted)

`POST /api/resources` is a mentor-only multipart upload with `course_code`,
`title`, `topic`, optional `week` (1–52), and `file`. Only PDF files with a
valid header and size up to 50 MB are accepted. The mentor must have a
published profile and the course must exist. The response returns metadata and
never exposes the generated storage key or filesystem path.

`GET /api/resources?course_code=cs162` lists active resources for signed-in
learners; mentors also see their own hidden/removed rows, and administrators see
every status. `GET /api/resources/{id}/download` streams only active resources;
`?disposition=inline` is allowed for preview, and the filename is stripped of
header-breaking characters. `DELETE /api/resources/{id}` is mentor-owner-only,
marks the row removed for audit and deletes its storage object. Unknown, private
or removed resources return 404.

`POST /api/resources/{id}/reports` accepts `{ "reason": "..." }` from a
signed-in learner or mentor who can see the active resource; a second report for
the same resource returns 409. `GET /api/resources/admin/reports?status=open`
is administrator-only and returns the moderation queue. `POST
/api/resources/{id}/moderation?report_id=...` accepts `{ "action":
"dismiss" | "hide" | "restore" | "remove", "reason": "..." }` from an
administrator only. Dismiss requires an open report, records the reason and
marks that report dismissed without changing resource visibility. The other
actions are applied to the resource, written to `moderation_actions`, and an
attached report is marked actioned. A report id belonging to another resource
returns 404; an already resolved report returns 409.

`GET /api/resources/catalogue` lists courses for signed-in users. `POST
/api/resources/catalogue` and `PUT /api/resources/catalogue/{code}` are
administrator-only; codes are immutable and duplicate codes or names return
409.

## Consent / revision generation
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

PUT /api/workspaces/{id}/ai-consent accepts `{ "allowed": true }` for the current participant only. Both parties must opt in; each may revoke. Consent is workspace-scoped; source version is independently pinned. Do not infer consent from UI state.

POST /api/workspaces/{id}/revisions accepts request_id (UUID) and current source_version. Only selected saved notes leave the API, not participant identity/profile, study brief or whiteboard. Repeating a successful UUID for the same requester/workspace/version returns the saved result without another call. A failed/abandoned request needs a fresh UUID. Only one job runs per workspace; three attempts/minute limit usage. Do not add automatic retries.

Assets include request_id, source_version, source_sha256, provider, model, prompt_version, content and created_at. Content: summary; exactly three distinct numbered plan days; 3-5 MCQs with four distinct choices, correct_index and matching answer; 3-10 difficulty-rated flashcards. Render as text, never injected HTML. Consent withdrawal/source change during a call discards its output. Previously saved assets remain visible to participants, as disclosed.

AI defaults to unavailable without explicit configuration. scripts/dev.py loads ignored backend/.env if present; exported values take precedence. Copy backend/.env.example to that local file and protect it with mode 0600. Explicit server variables: MENTORA_AI_PROVIDER=gemini, chosen MENTORA_AI_MODEL, project-authorized MENTORA_GEMINI_API_KEY. A generic inherited key does not enable it. No default model, quota/cost promise or production fixture switch exists. Only test code imports the deterministic provider. Optional MENTORA_AI_TIMEOUT_SECONDS accepts 1-45 seconds (default 20); MENTORA_AI_THINKING_LEVEL accepts low/medium/high only if supported by the selected model. Neither setting adds automatic retries.

## Reviews and progress
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

| Route | Purpose |
| --- | --- |
| `GET /api/reviews/eligible` | The learner's completed sessions that have no review yet |
| `POST /api/bookings/{id}/reviews` | One review per completed booking: `clarity_rating`, `patience_rating`, `punctuality_rating` (1–5) and `comment` (≤ 2000); a second review is 409 |
| `GET /api/mentors/{id}/reputation` | Review count and average ratings for a mentor |
| `GET /api/progress` | The caller's completed sessions, study hours, topics and revision assets |

## Administration
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

`GET /api/admin/credentials` and `POST /api/admin/credentials/{id}/decision` are described under credential review above. Resource moderation routes are under course resources. All administration routes return 403 `admin_required` to other roles.

| Route | Purpose |
| --- | --- |
| `GET /api/admin/accounts?q=&status=active\|suspended\|` | Up to 100 accounts whose name or email contains `q`, with role, status and the last decision |
| `POST /api/admin/accounts/{id}/status` | `{ "action": "suspend" \| "restore", "reason": "3–1000 characters" }`; returns `status` and `cancelled_bookings`. 403 `admin_protected` for administrator accounts, 404 `account_not_found`, 409 `no_change` |

A suspended account receives 403 `suspended` from every signed-in route, from demo sign-in, and as `/login?error=suspended` from the Google callback.
