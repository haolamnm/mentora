# Mentora software architecture
Performed: Tri Le (assisted by Antigravity), updating Hao Lam's v2.0 baseline. Reviewed: human peer review pending (Hao Lam, architecture owner). Edited: Tri Le.

Version 3.0, 2026-11-28. Reflects the full Sprint 4 / PA4 implementation across all nine functional groups (`FG1`–`FG9`), verified against the codebase on `feat/scrum-107-connections-gate`. Real-provider Gemini latency/output, production Google OAuth hosting, and the `/feed` social backend remain separate verification or future-sprint items as disclosed below.

---

## 1. Scope and functional coverage (`FG1`–`FG9`)
Performed: Tri Le (assisted by Antigravity), updating Hao Lam's v2.0 baseline. Reviewed: human peer review pending (Hao Lam, architecture owner). Edited: Tri Le.

Mentora follows a strict **Client–Server** architecture: a Next.js TypeScript client (`frontend/`) calls only same-origin `/api/*` routes on the FastAPI backend (`backend/`), which owns identity, authorization, transactions, PostgreSQL RLS (`act_as`), resource storage, and AI orchestration. The single architectural exception for throwaway focus-room UI presence is documented in Section 3.1.

| Group / Use cases | Implemented scope in source | Backend package & migration | Frontend routes / clients |
| --- | --- | --- | --- |
| FG1 / UC-01, UC-10 | Google/Supabase OAuth exchange + dev demo sign-in (`MENTORA_DEMO_AUTH`), 3-step onboarding, HTTP-only session cookies, mentor credential submission | `features/auth/` (`003`, `004`, `006`, `007`), `features/admin/` (`005`) | `/login`, `/onboarding`, `/auth/callback`, `/credentials` (`session.ts`, `onboarding.ts`, `credentials-api.ts`) |
| FG2 / UC-02, UC-06 | Need-first mentor discovery, stored-profile ranking Strategy (`StoredProfileStrategy`), public mentor profile view & credential status badge | `features/learning/`, `features/auth/` (`002`, `003_mentor_profile_compat`, `004`) | `/discover`, `/mentors/[id]` (`discovery-api.ts`, `fit-reasons.ts`); `/feed` uses sample client helpers pending feed backend |
| FG3 / UC-03 | Mentor-learner pre-booking connections (`/api/connections` + booking gate), 10-min slot holds, transactional confirmation, cancellation, ICS export | `features/connections/` (`010_connections.sql`), `features/booking/` (`001`, `002`) | `/connections`, `/booking` (`connection-api.ts`, `use-connections.ts`, `booking-api.ts`) |
| FG4 / UC-04 | Private participant workspace per confirmed booking, versioned Markdown/code/LaTeX notes & normalized whiteboard snapshots, 409 conflict preservation, completion lock | `features/learning/` (`002_learning.sql`, `008_workspace_indexes.sql`) | `/learn`, `/study-room` (`learning-api.ts`, `workspace-api.ts`, `focus-presence.ts`) |
| FG5 / UC-05 | Pre-session diagnostic brief (locked read-only once session completes), explicit per-participant AI consent with version-epoch invalidation | `features/learning/` (`002`, `008_session_briefs.sql`) | `/study-room` (`SessionBriefPanel.tsx`), `/post-session` (`learning-api.ts`) |
| FG6 / UC-05 | Consented revision asset generation: source-linked summary, 3-day plan, 3–5 4-option MCQs, flashcards, retry/rate-limit bounds | `features/learning/`, `ai/adapter.py` (`002_learning.sql`) | `/post-session` (`learning-api.ts`) |
| FG7 / UC-08 | Bounded 3-criteria post-session reviews (clarity, patience, punctuality + comment), one-review uniqueness, aggregate mentor reputation | `features/reviews/` (`009_reviews_progress.sql`) | `/reviews`, `/mentors/[id]` (`review-api.ts`) |
| FG8 / UC-09 | Authenticated caller study/mentoring progress analytics over completed sessions, hours, topics, and revision asset counts | `features/progress/` (`009_reviews_progress.sql`) | `/progress` (`review-api.ts`) |
| FG9 / UC-07, UC-11 | Course catalogue management, PDF study resource upload/download/remove (`LocalResourceStorage`), user reports, admin moderation (`dismiss`/`hide`/`restore`/`remove`) & audit trail | `features/resources/`, `features/admin/` (`005`, `009_resources.sql`) | `/resources`, `/admin`, `/admin/resources` (`resource-api.ts`, `credentials-api.ts`) |

---

## 2. C4 Level 1: System Context Diagram
Performed: Tri Le (assisted by Antigravity), updating Hao Lam's v2.0 baseline. Reviewed: human peer review pending (Hao Lam, architecture owner). Edited: Tri Le.

```mermaid
flowchart LR
    learner["Learner (Student / Mentee)"] -->|"HTTPS / browser UI"| mentora["Mentora Peer-Mentoring Platform"]
    mentor["Peer Mentor"] -->|"HTTPS / browser UI"| mentora
    admin["Platform Administrator"] -->|"HTTPS / moderation & credential queue"| mentora

    mentora <-->|"Optional Google SSO exchange"| supaAuth["Supabase Auth / Google OAuth"]
    mentora -->|"Consented saved notes over HTTPS"| gemini["Google Gemini REST API"]
    mentora -->|"Encrypted TCP (psycopg)"| pg[("PostgreSQL 17 with RLS")]
    mentora -->|"Local filesystem / storage adapter"| storage["Resource PDF Storage"]
    browserRT["Browser Study Room"] -.->|"Ephemeral focus presence (WebSocket)"| supaRT["Supabase Realtime (optional)"]
```

- **Learners** write what they are stuck on in plain language, ask mentors to connect, book open times once accepted, collaborate in a private study room, receive Meowtor revision assets, browse/report PDF resources, track progress, and rate completed sessions.
- **Peer Mentors** publish profiles, submit credential evidence, accept/decline connection requests, paint weekly availability, co-work in study rooms, upload PDF resources, and track reputation.
- **Administrators** verify mentor credentials with an append-only audit trail, moderate reported resources (`dismiss`, `hide`, `restore`, `remove`), and manage the course catalogue.
- **External systems**: Gemini receives only selected, twice-consented saved notes over HTTPS (never DB access, participant IDs, briefs, or audio/video). Supabase Auth handles optional OAuth exchange; Supabase Realtime handles optional ephemeral cursor/pane presence.

---

## 3. C4 Level 2: Container Diagram
Performed: Tri Le (assisted by Antigravity), updating Hao Lam's v2.0 baseline. Reviewed: human peer review pending (Hao Lam, architecture owner). Edited: Tri Le.

```mermaid
flowchart LR
    browser["Web Browser (React 19.3 UI)"] -->|"Same-origin HTTP/HTTPS /api/*"| web["Next.js 16.4.6 Web App"]
    web -->|"HTTP rewrite /api/*"| api["FastAPI Backend (Python, uvicorn)"]
    api -->|"psycopg / PostgreSQL RLS (act_as)"| db[("PostgreSQL 17 Database")]
    api -->|"HTTPS generateContent JSON Schema"| gemini["Gemini REST API"]
    api -->|"Read / write / delete PDF bytes"| fs["LocalResourceStorage (disk / volume)"]
    api <-->|"Token exchange (when OAuth configured)"| authExt["Supabase Auth / Google SSO"]
```

| Container | Technology (from lockfiles) | Responsibility | Communication |
| --- | --- | --- | --- |
| **Web Browser / Client** | Next.js `16.4.6`, React `19.3.0`, TypeScript `5`, Tailwind CSS `4` | Renders App Router screens, Study-Desk UI, whiteboard canvas, client validation via `src/lib/api.ts` | Same-origin `fetch` with HTTP-only `mentora_session` cookie; no DB or AI secrets in browser |
| **API Server** | Python (`pyproject.toml`), FastAPI, Pydantic, `psycopg` | Owns session identity (`current_user`), authorization, row locking, transactions, RLS enforcement, AI/storage adapters | HTTP JSON + multipart PDF streaming; SQL over TCP (`sslmode=require` in production) |
| **Relational Database** | PostgreSQL `17` (`compose.yaml` local / Supabase production) | Stores users, profiles, credentials, connections, slots, bookings, workspaces, revisions, reviews, resources; enforces `CHECK`, partial unique indexes, and `mentora_app` RLS | PostgreSQL wire protocol; transaction-local `SET LOCAL ROLE mentora_app` + `act_as` |
| **PDF Storage Adapter** | `LocalResourceStorage` (`backend/var/resources` or volume) | Stores uploaded PDFs by opaque hex key (`[0-9a-f]{32}.pdf`) and enforces 50 MB + `%PDF-` header checks | Filesystem I/O wrapped behind `ResourceStorage` adapter |
| **External AI Service** | Gemini REST API (`ai/adapter.py`) | Generates bounded JSON-schema summaries, 3-day plans, MCQs, and flashcards | Server-side HTTPS with 20s timeout; deterministic `FakeProvider` used only in tests |

### 3.1 Exception: focus-room presence over Supabase Realtime
Performed: Claude Code assisting Tri Le. Reviewed: human peer review pending (Hao Lam, architecture owner). Edited: Tri Le.

```mermaid
flowchart LR
    browser["Browser: study room"] -.->|"WebSocket presence, channel focus:{workspace id}"| rt["Supabase Realtime (when configured)"]
    browser -->|"Same-origin HTTP /api: notes, board, versions"| web["Next.js → FastAPI"]
```

The study room shows where the other participant is looking (pane, notes tab, scroll, away) and lets a person follow the other's view (`frontend/src/lib/focus-presence.ts`). This is the one place where the browser talks to a service other than the FastAPI server. Tri Le approved it on 2026-11-17, and it needs Hao Lam's review.

- **Why it is acceptable.** Presence is throwaway UI state. Nothing is stored. Identity, authorization, notes, whiteboard and versions still go only through FastAPI.
- **What is shared.** User id, first name, role, pane, layout, tab, scroll fraction and an away flag.
- **Without Supabase config** (local development), a `BroadcastChannel` stands in, so presence works only between tabs of one browser.
- **Open risk.** The channel uses the workspace UUID; moving it to a private Realtime channel with RLS on `realtime.messages` remains a follow-up for the infra owner.

---

## 4. C4 Level 3: Component Diagrams
Performed: Tri Le (assisted by Antigravity), updating Hao Lam's v2.0 baseline. Reviewed: human peer review pending (Hao Lam, architecture owner). Edited: Tri Le.

### 4.1 Frontend Container Components (`frontend/src/`)

```mermaid
flowchart TB
    pages["App Router Pages: /, /login, /onboarding, /discover, /connections, /booking, /learn, /study-room, /post-session, /reviews, /progress, /resources, /credentials, /admin"] --> clients["Typed Feature Clients: src/lib/*-api.ts & use-*.ts"]
    clients --> http["Shared HTTP Wrapper: src/lib/api.ts"]
    pages --> ui["UI Modules: Navbar, StudySkeleton, WeekGrid, Whiteboard, NotesPreview, ConnectAction, AdminNav"]
    ui --> presence["Focus Presence: focus-presence.ts"]
    http --> proxy["Next.js /api/* rewrite"]
```

### 4.2 Backend Container Components (`backend/mentora/`)

```mermaid
flowchart LR
    main["main.py: Composition Root & Origin Middleware"] --> routers["features/*/api.py (Thin Routers + current_user)"]
    routers --> services["Service Layer: auth, booking, connections, learning, reviews, progress, resources, admin"]
    services --> core["core/: config, db (act_as & migrate), security, errors"]
    services --> repos["Repositories: SQL on caller transaction"]
    services --> strat["Strategy: StoredProfileStrategy (matching.py)"]
    services --> adapters["Adapters: GeminiProvider (ai/adapter.py) & LocalResourceStorage (resources/storage.py)"]
    repos --> db[("PostgreSQL / RLS + SECURITY DEFINER helpers")]
```

| Source module | Actual responsibility / consumer |
| --- | --- |
| `backend/mentora/main.py` | Composition root: app lifespan (`migrate()` + optional demo seed), Origin CSRF check, `Cache-Control: no-store`, wires all 8 services & routers |
| `backend/mentora/core/` | `config.py`, `db.py` (`db()` pool/connection + `act_as` + checksummed `migrate()`), `security.py` (`current_user`), `errors.py` (`fail()`) |
| `backend/mentora/features/auth/` | Google/Supabase OAuth callback, onboarding state machine, demo sign-in/out, credential submission (`003`–`007`) |
| `backend/mentora/features/booking/` | Slot publishing, 10-min hold, transactional confirmation + workspace creation, cancellation, ICS export, accepted-connection booking gate (`001`, `002`) |
| `backend/mentora/features/connections/` | Mentor–learner connection lifecycle (`request`, `accept`, `decline`, `remove`), pair advisory lock, `connection_party_name(uid)` `users_read`-safe lookup (`010_connections.sql`) |
| `backend/mentora/features/learning/` | Stored-profile ranking Strategy, session brief (locked after completion), workspace version history, two-party consent, revision job lifecycle (`002`, `008`) |
| `backend/mentora/features/reviews/` & `progress/` | 3-criteria post-session reviews, aggregate mentor reputation, caller-scoped study/mentoring progress (`009_reviews_progress.sql`) |
| `backend/mentora/features/resources/` & `admin/` | PDF upload/stream/remove (`LocalResourceStorage`), course catalogue CRUD, user reports, admin moderation (`409 resource_removed` on removed items) & credential audit (`005`, `009_resources.sql`) |
| `backend/mentora/ai/adapter.py` | `RevisionProvider` Protocol & `GeminiProvider` JSON Schema client (20s bounded timeout) |
| `frontend/src/lib/api.ts` & `*-api.ts` | Shared HTTP client (`credentials: "include"`, server error unpacking) consumed by per-feature API modules |

---

## 5. Design patterns and trade-offs
Performed: Tri Le (assisted by Antigravity), updating Hao Lam's v2.0 baseline. Reviewed: human peer review pending (Hao Lam, architecture owner). Edited: Tri Le.

| Pattern | Concrete problem / source evidence | Trade-off |
| --- | --- | --- |
| **Client–Server** | Browser is untrusted (`core/security.current_user`, origin middleware, services own all rules; outsiders receive `404`) | UI keeps local validation/recovery states without making trust decisions |
| **Repository** | One repository per package (`auth`, `booking`, `connections`, `learning`, `reviews`, `progress`, `resources`, `admin`) executing parameterized SQL on the caller's transaction | Concrete domain methods avoid brittle generic CRUD abstractions |
| **Service Layer + Transaction** | One public method per use case (`confirm_booking`, `respond_connection`, `moderate`, `decide`); owns lock ordering (`slot` → `booking` → `workspace`), `act_as`, and transaction boundaries | Direct context-manager transactions instead of an extra Unit-of-Work class |
| **Strategy** | `LearningService` delegates mentor scoring to `StoredProfileStrategy` (`matching.py`); ranking never blocks on AI availability | Deterministic overlap scoring (course 60, goal tokens 30, open slots 10) is transparent but non-semantic |
| **Adapter** | `RevisionProvider` (`GeminiProvider`), `LocalResourceStorage` (`storage.py`), and `AuthProvider` (`provider.py`) isolate external APIs/disk from domain services | Clean test seam (`FakeProvider`, temp dir) while local disk adapter must swap to object storage for serverless prod |

---

## 6. Lifecycle, privacy, security & data model
Performed: Tri Le (assisted by Antigravity), updating Hao Lam's v2.0 baseline. Reviewed: human peer review pending (Hao Lam, architecture owner). Edited: Tri Le.

- **Booking & Workspace Lock Order:** Confirmation locks slot (`FOR UPDATE`), inserts booking, releases hold, and creates the 1:1 workspace atomically. Completed workspaces lock both `save_notes` and `save_brief` (`409 workspace_completed`).
- **RLS & Safe Aggregates:** Feature transactions execute `SET LOCAL ROLE mentora_app` via `act_as(conn, user_id)`. When `users_read` RLS restricts cross-user reads (production Supabase), fixed-search-path `SECURITY DEFINER` helpers (`connection_party_name`, availability/reputation aggregates) expose only authorized fields without leaking private user rows.
- **Connection Gate:** Removing a connection revokes new slot visibility, unconfirmed holds, and new holds (`404`), while preserving already-confirmed bookings.
- **AI Privacy Bounds:** Revision generation requires completion, two-party consent, current version match, and rate limits (1 pending job, 3 attempts/min). Gemini calls run outside DB transactions and re-check consent before storing outputs.
- **Resource Moderation Integrity:** Removing a resource (`owner` or `admin`) deletes the physical PDF via `ResourceStorage.delete` and rejects subsequent `hide`/`restore` attempts with `409 resource_removed`.

### 6.1 Complete entity relationship model

```mermaid
erDiagram
    users ||--o| mentor_profiles : "owns"
    users ||--o{ credentials : "submits"
    credentials ||--o{ credential_decisions : "audits"
    users ||--o{ connections : "learner or mentor"
    users ||--o{ slots : "mentor publishes"
    users ||--o{ bookings : "learner or mentor"
    slots ||--o| bookings : "one confirmed"
    bookings ||--|| workspaces : "opens"
    workspaces ||--o| session_briefs : "has brief"
    workspaces ||--o{ workspace_versions : "versioned notes"
    workspaces ||--o{ workspace_consents : "participant consent"
    workspaces ||--o{ revision_requests : "AI request"
    revision_requests ||--o| revision_assets : "stored output"
    bookings ||--o| reviews : "one review"
    courses ||--o{ resources : "categorizes"
    resources ||--o{ resource_reports : "reported in"
    resources ||--o{ moderation_actions : "audits"
```

---

## 7. Logical Deployment Diagram (Local Stack & Cloud Runbook)
Performed: Tri Le (assisted by Antigravity), updating Hao Lam's v2.0 baseline. Reviewed: human peer review pending (Hao Lam, architecture owner). Edited: Tri Le.

Mentora runs locally with isolated logical nodes (`compose.yaml` + `scripts/dev.py`) for rehearsal and automated grading, and documents a multi-service Vercel + Supabase cloud deployment runbook in `docs/deployment.md`.

```mermaid
flowchart TB
    subgraph cloud["Cloud Deployment Runbook (docs/deployment.md)"]
        cBrowser["User Browser"] -->|"HTTPS / same-origin /api/*"| vercelWeb["Vercel Frontend Service (Next.js 16.4.6)"]
        vercelWeb -->|"Internal rewrite"| vercelApi["Vercel Python Service (FastAPI)"]
        vercelApi -->|"TCP sslmode=require :5432"| supaDB[("Supabase PostgreSQL 17 + RLS")]
        vercelApi <-->|"HTTPS OAuth exchange"| supaAuthNode["Supabase Auth"]
        vercelApi -->|"HTTPS :443"| geminiNode["Google Gemini API"]
    end

    subgraph local["Verified Local Developer / Rehearsal Nodes (compose.yaml + scripts/dev.py)"]
        lBrowser["Browser / Playwright"] -->|"HTTP :3039"| lWeb["Next.js Server (:3039)"]
        lWeb -->|"HTTP :8039"| lApi["Uvicorn / FastAPI (:8039)"]
        lApi -->|"TCP :55440 (or test DB)"| lDb["Docker PostgreSQL 17 (:55440)"]
        lApi -->|"Filesystem I/O"| lDisk["backend/var/resources"]
    end
```

- **Local verified nodes (`compose.yaml` + `scripts/dev.py`):** PostgreSQL 17 container (`127.0.0.1:55440`, `sprint4-data` volume), FastAPI (`127.0.0.1:8039`), Next.js (`127.0.0.1:3039`), and local PDF volume (`backend/var/resources`). CI (`.github/workflows/ci.yml`) runs `ruff` + `pytest` against a disposable PostgreSQL service and `bun run lint && bun run build` on every pull request.
- **Cloud runbook (`docs/deployment.md`):** Maps frontend and FastAPI onto Vercel Services behind one origin (`vercel.json`), PostgreSQL + RLS onto Supabase Session Pooler (`5432`), and OAuth to Supabase Auth. Cloud E2E full-write smoke and persistent R2 storage remain operational follow-ups before public production launch.
