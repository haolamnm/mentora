# Mentora software architecture
Performed: Codex assisting Hao Lam. Reviewed: human peer review pending. Edited: Codex.

Version 2.0, 2026-11-15. This describes the PA3 booking baseline plus Hao's Sprint 4 learning core. Earlier cloud/free-tier diagrams in Git history were design intentions, not deployed evidence. This implementation does not establish complete-app or course acceptance.

## 1. Scope and current functional coverage
Performed: Codex assisting Hao Lam. Reviewed: human peer review pending. Edited: Codex.

Learners search published mentor profiles, hold/confirm a slot, open a private workspace, save notes/whiteboard snapshots, complete a session and request revision after both participants consent. Mentors contribute saved content. Administrator workflows remain Nguyen Minh Duc's lane.

| Group / use cases | This implementation | Remaining acceptance |
| --- | --- | --- |
| FG1 / UC-01,06,10,11 | PA3 synthetic cookie sessions and server ownership checks | Real auth/onboarding, credential review and admin |
| FG2 / UC-02,06 | Stored-profile filters, deterministic explainable ranking, minimal mentor profile API and /learn search | Teammate profile/discovery UI integration |
| FG3 / UC-03 | PA3 hold/confirm/cancel/ICS plus atomic workspace creation | Further scheduling extensions from the use cases |
| FG4 / UC-04 | Participant notes, code/LaTeX source text, whiteboard v2 elements (pen/highlighter/shape/text/sticky), immutable versions, stale-save protection and completion | Local zoom/pan, no live CRDT, presence and sub-100ms target remain unverified |
| FG5 / UC-02-05 | Stored-profile Strategy and consented, bounded AI Adapter | Pre-session/formatting flows and approved real-provider verification |
| FG6 / UC-05 | Source-linked summary, three-day plan, 3-5 four-option MCQs, flashcards, persistence and retry | Live provider/model and educational quality review |
| FG7 / UC-08 | Not implemented here | Reviews/reputation: Minh/Dat/Tri |
| FG8 / UC-09 | Not implemented here | Progress/analytics: Dat/Tri |
| FG9 / UC-07 | Implemented | Course-resource storage, metadata and access: resources/ |

`/learn` is the connected integration path. The existing study-room, post-session, discovery and profile prototypes do not prove remaining groups complete. Snapshot collaboration is an increment, not a waiver of the constitution's live collaboration requirements.

## 2. C4 Level 1: context
Performed: Codex assisting Hao Lam. Reviewed: human peer review pending. Edited: Codex.

```mermaid
flowchart LR
    learner["Learner"] --> app["Mentora: peer mentoring and revision"]
    mentor["Mentor"] --> app
    admin["Administrator: pending teammate lane"] -.-> app
    app -->|"Optional HTTPS: consented saved notes"| ai["Configured Gemini provider/model"]
    identity["Google / Supabase identity: planned"] -.-> app
    storage["Resource storage adapter"] --> app
```

The application owns authorization and data lifecycle. AI receives only selected saved notes, with no database access, tools, participant IDs, booking brief or whiteboard. No audio/video recording or external calendar synchronization exists here. Review provider data-use policy before real student data; use synthetic text for rehearsal.

## 3. C4 Level 2: applications and store
Performed: Codex assisting Hao Lam. Reviewed: human peer review pending. Edited: Codex.

```mermaid
flowchart LR
    browser["Browser: React UI"] -->|"Same-origin HTTP /api"| web["Next.js web server"]
    web -->|"HTTP rewrite"| api["FastAPI API"]
    api -->|"psycopg: PostgreSQL protocol"| db[("PostgreSQL: private data with RLS")]
    api -->|"Optional HTTPS; server credential"| ai["Gemini REST API"]
```

| Container | Responsibility and technology | Communications |
| --- | --- | --- |
| Browser/web | Next.js 16.4.1, React 19.3.0 and TypeScript from actual lockfile; /booking and /learn use stored data | Same-origin fetch with HTTP-only cookie; no AI key in client code |
| API | FastAPI/Pydantic/psycopg, Python >=3.11 per pyproject; identity, use cases, validation and transactions | Local HTTP, PostgreSQL protocol, optional HTTPS provider call |
| Database | PostgreSQL 17 Docker image; booking and additive learning constraints/RLS | Feature transactions set mentora_app and transaction-local authenticated ID |
| External AI | Gemini generateContent JSON Schema adapter; explicitly configured model | Server-only key header; 20-second timeout; bounded response; no implicit retry |

No cloud deployment, free quota, production TLS setup or managed Supabase/Cloudflare service is verified. Lockfiles define dependencies; historical architecture versions and zero-cost claims are not current evidence.

### 3.1 Exception: focus-room presence over Supabase Realtime
Performed: Claude Code assisting Tri Le. Reviewed: human peer review pending (Hao Lam, architecture owner). Edited: Tri Le.

```mermaid
flowchart LR
    browser["Browser: study room"] -.->|"WebSocket presence, channel focus:{workspace id}"| rt["Supabase Realtime (when configured)"]
    browser -->|"Same-origin HTTP /api: notes, board, versions"| web["Next.js → FastAPI"]
```

The study room shows where the other participant is looking (pane, notes tab, scroll, away) and lets a person follow the other's view (`frontend/src/lib/focus-presence.ts`). This is the one place where the browser talks to a service other than the FastAPI server. Tri Le approved it on 2026-11-17, and it needs Hao Lam's review.

- **Why it is acceptable.** Presence is throwaway UI state. Nothing is stored. Identity, authorization, notes, whiteboard and versions still go only through FastAPI. A wrong or forged presence message can change only what the other screen labels, never data.
- **What is shared.** User id, first name, role, pane, layout, tab, scroll fraction and an away flag.
- **Without Supabase config** (local development), a BroadcastChannel stands in, so presence works only between tabs of one browser. The UI says so.
- **Open risk.** The channel is a public Realtime channel named by the workspace UUID. Anyone holding the anon key and that UUID could watch presence. Moving it to a private channel with Realtime Authorization (RLS on `realtime.messages`, membership from bookings) is a follow-up for the backend/infra owner.
- **Not verified.** Realtime between two machines has not been tested. The browser test relays messages between two browser contexts in place of the server.

## 4. C4 Level 3: actual components
Performed: Codex assisting Hao Lam. Reviewed: human peer review pending. Edited: Codex; Claude Code assisting Hao Lam (2026-11-15 feature-package restructure).

Frontend components:

```mermaid
flowchart LR
    booking["booking/page.tsx"] --> rewrite["Next /api rewrite"]
    learn["learn/page.tsx"] --> client["lib/learning-api.ts: typed contract"]
    client --> http["lib/api.ts: shared HTTP client"]
    http --> rewrite
```

Backend components (one package per functional group under `backend/mentora/features/`):

```mermaid
flowchart LR
    main["main.py: composition root"] --> routers["features/*/api.py: routes"]
    routers --> identity["core/security.current_user"]
    routers --> bsvc["BookingService"]
    routers --> lsvc["LearningService"]
    bsvc --> brepo["BookingRepository"]
    bsvc --> lrepo["LearningRepository"]
    lsvc --> lrepo
    lsvc --> rank["StoredProfileStrategy"]
    lsvc --> adapter["ai/adapter.GeminiProvider"]
    brepo --> db[("PostgreSQL / RLS")]
    lrepo --> db
    adapter --> external["Configured Gemini endpoint"]
```

| Source | Actual responsibility / consumer |
| --- | --- |
| frontend/src/app/learn/page.tsx | Connected learning view; preserved conflict drafts, consent and revision recovery |
| frontend/src/lib/api.ts | Shared same-origin HTTP client and structured error messages |
| frontend/src/lib/learning-api.ts | Learning TypeScript contract consumed by the learn view |
| backend/mentora/main.py | Composition root: app, origin middleware, health, service construction, router wiring, startup migrations/seed |
| backend/mentora/core/ | config, connections and RLS identity (`act_as`), migrations runner, session identity, uniform errors |
| backend/mentora/features/auth/ | Explicit demo sign-in/out, current user, synthetic seed data |
| backend/mentora/features/booking/ | PA3 booking: thin routes, BookingService use-case steps with slot→booking lock order, BookingRepository SQL; enforces accepted connections for learner slot listing, holds and bookings |
| backend/mentora/features/connections/ | Mentor connections (spec 008, SCRUM-107): thin routes, ConnectionService authorization/RLS/transactions, ConnectionRepository SQL |
| backend/mentora/features/learning/api.py | Thin routes with typed OpenAPI success models |
| backend/mentora/features/learning/models.py | Bounded schemas, three distinct plan days and MCQ answer consistency |
| backend/mentora/features/learning/service.py | Authorization, transactions, state/version/consent rules and provider orchestration |
| backend/mentora/features/learning/repository.py | Feature SQL using the caller's transaction; never commits independently |
| backend/mentora/features/learning/matching.py | Reproducible ranking Strategy, injected into the service |
| backend/mentora/features/resources/ | Course-resource models, repository, service, API and local storage Adapter; database rows remain behind RLS |
| backend/mentora/ai/adapter.py | RevisionProvider Protocol and Gemini implementation; versioned system instruction |
| backend/migrations/001_baseline.sql, 002_learning.sql | Idempotent schema applied in order at startup: PA3 baseline; additive learning constraints, participant policies and safe availability aggregate |
| backend/migrations/010_connections.sql | Idempotent mentor-connection schema, live-pair uniqueness index and participant RLS policies |
| backend/migrations/010_mentor_profile_details.sql, 011_mentor_track_record.sql | Stored mentor card details (headline, experience, languages) and the completed-session track record |
| backend/migrations/012_connections_reconcile.sql | Drops the duplicate connection policies an earlier branch applied to the hosted database |

## 5. Design patterns and trade-offs
Performed: Codex assisting Hao Lam. Reviewed: human peer review pending. Edited: Codex.

| Pattern | Concrete problem / source evidence | Trade-off |
| --- | --- | --- |
| Client-Server | UI cannot choose trusted identity/ownership; core/security.current_user and the feature services enforce them | UI still needs immediate validation and recovery |
| Repository | BookingRepository and LearningRepository centralize safe feature queries shared by use cases | Concrete methods avoid a generic CRUD hierarchy |
| Service Layer + transaction | One method per use-case step; booking confirmation and workspace creation share one transaction; saves coordinate lifecycle, version and consent | Services own transactions directly rather than through a unit-of-work abstraction |
| Strategy | LearningService accepts matching Strategy; stored-profile ranking never depends on AI availability | Token overlap is relevance, not semantic understanding or success probability |
| Adapter | RevisionProvider isolates Gemini REST from workflows; only tests inject deterministic fixtures | Live inference and educational quality need separate evidence |

Relevance points: exact course match 60, goal-token overlap up to 30, current available slots 10; stable ID breaks ties. Filters precede ranking. The fixed-search-path security-definer availability aggregate sees occupancy hidden by booking RLS without exposing private booking rows.

## 6. Lifecycle, privacy and failures
Performed: Codex assisting Hao Lam. Reviewed: human peer review pending. Edited: Codex.

Confirmation locks the slot, inserts the booking, releases the hold and creates one workspace in the same transaction. A unique booking/workspace key makes reopen idempotent; authorized legacy PA3 bookings are backfilled when opened. Booking cancellation and learning operations lock booking before workspace. Completed sessions cannot be cancelled; cancelled bookings close learning access.

A save appends an immutable note/board version. Stale expected versions return 409 without overwriting; the browser preserves the draft until explicitly discarded. Completion is idempotent and makes saved content read-only. No live co-editing or latency claim is made.

All learning tables enable RLS. Feature transactions set ROLE mentora_app and transaction-local authenticated ID; policies restrict participants, note authors and each person's own consent. Tests also issue direct outsider SQL. Database-owner connections remain necessary for initialization; production must separate migration/runtime credentials before acceptance.

Generation checks authorization, completion, current source, both consents, bounded input and configured provider. One pending job per workspace and three attempts per minute limit usage. A successful request UUID is idempotent; failed jobs need a new UUID. Abandoned pending jobs expire after 60 seconds. The provider call runs outside the transaction; source, job and consent-change epoch are checked again before storing output. Withdrawn consent discards pending output; previously saved assets remain participant-visible, as disclosed in the UI.

Timeout, refusal, malformed/oversized output and provider absence return sanitized errors without undoing notes/completion. Narrow source heuristics and system instructions do not prove resistance to every attack or academic-misconduct request. Schema-valid content remains a suggestion for human review. No provider training/privacy/cost guarantee is inferred.

### 6.1 Learning data model

```mermaid
erDiagram
    users ||--o| mentor_profiles : "owns"
    users ||--o{ slots : "mentor publishes"
    users ||--o{ bookings : "learner or mentor"
    slots ||--o| bookings : "one confirmed"
    bookings ||--|| workspaces : "opens"
    workspaces ||--o{ workspace_versions : "versioned notes"
    users ||--o{ workspace_versions : "writes"
    workspaces ||--o{ workspace_consents : "participant consent"
    users ||--o{ workspace_consents : "gives"
    workspaces ||--o{ revision_requests : "AI request"
    revision_requests ||--o| revision_assets : "stored output"
```

The PA3 `users`/`slots`/`bookings` tables stay intact. `workspaces` has one row per confirmed booking; `workspace_versions` stores notes and whiteboard v2 element JSON under `(workspace_id, version)`; `workspace_consents` is per participant; `revision_requests`/`revision_assets` keep the source version, provider metadata and generated content. RLS is enabled on every learning table and the service sets `mentora_app` plus the authenticated user id per transaction. `workspace_versions_author_idx` supports author lookups and `revision_requests_workspace_created_idx` supports the recent-request rate limit (S4-17).

## 7. Logical deployment and Hao's Docker support
Performed: Codex assisting Hao Lam. Reviewed: human peer review pending. Edited: Codex.

```mermaid
flowchart LR
    subgraph local["Developer machine: separate logical nodes"]
        browser["Browser"] -->|"HTTP loopback :3039"| web["Next.js process"]
        web -->|"HTTP loopback :8039"| api["Uvicorn / FastAPI"]
        api -->|"TCP loopback :55440"| db["Docker PostgreSQL 17: port 5432"]
        db --> volume["Dedicated sprint4-data volume"]
    end
    api -->|"Optional HTTPS :443"| provider["Configured Gemini service"]
```

compose.yaml owns only Mentora's local database at loopback 55440 (image pinned by digest; project name keeps the existing sprint4-data volume). scripts/dev.py (Windows, macOS, Linux; Docker or Podman) refuses occupied app ports, starts this DB, the API and the web server, and stops only the processes it started on exit; the volume persists. CI (.github/workflows/ci.yml) runs the same checks against a disposable PostgreSQL service. No other project's Docker services are touched. This is local rehearsal, not CI/CD or production deployment.

The explicit browser test server uses mentora_s4_browser_test on the existing 55439 database and imports a test-only provider. Its evidence cannot establish real Gemini access. See docs/pa4-implementation/verification.md for results and unimplemented teammate dependencies.
