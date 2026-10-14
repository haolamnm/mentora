# Software Architecture Document
## Mentora - System Architecture

**Course:** CSC13002 - Introduction to Software Engineering (24C04)  
**Author:** Hao Lam  
**Review:** Dat Nguyen, Duc Van  
**Edit:** Tri Le, Duc Nguyen  
**Version:** 1.1  
**Date:** 2026-10-14  

---

## 1. System Overview
*Author: Hao Lam | Review: Dat Nguyen | Edit: Tri Le*

Mentora is built for zero out-of-pocket hosting costs ($0/month) using student and free tiers. We deliberately avoid expensive cloud providers like AWS or GCP that charge credit cards for unexpected spikes. 

Instead, Mentora runs on:
1. **Cloudflare Pages & Workers (Free Tier):** Worldwide edge CDN for the web app, with lightweight edge workers for API routing, SSL termination, and student email domain checks.
2. **DigitalOcean (GitHub Student Developer Pack):** $200 free student credit powering the FastAPI Python 3.14 backend container.
3. **Supabase (Free Tier):** Managed PostgreSQL 16 database (500 MB) with Row-Level Security (RLS).
4. **Cloudflare R2 (Free Tier):** 10 GB file storage with $0 egress fees, so students can download course cheat sheets without surprise bills.
5. **Google AI Studio (Free Developer Tier):** Free Gemini API quota for the Socratic study assistant.

```mermaid
flowchart TD
    subgraph Clients [User Devices]
        Student["Student Browser (Laptop / Mobile)"]
        Tutor["Tutor Browser (Laptop / Mobile)"]
    end

    subgraph Edge [Cloudflare Edge - Free Tier]
        Pages["Cloudflare Pages<br>(Next.js 15 Static & SSR Edge)"]
        Worker["Cloudflare Worker<br>(API Gateway, Rate Limiting & Auth Filter)"]
    end

    subgraph Backend [DigitalOcean - GitHub Student Pack / Free Container]
        API["FastAPI 0.115 (Python 3.14)<br>Uvicorn ASGI App"]
        PromptGuard["Prompt Guard<br>(System Rules & Input Sanitizer)"]
        AuthModule["JWT Auth & University Domain Validator"]
    end

    subgraph Storage [Database & Object Storage - Free Tier]
        DB[("Supabase / PostgreSQL 16<br>(Row-Level Security & Async Engine)")]
        R2[("Cloudflare R2 Storage<br>(10 GB Free, $0 Egress Download Fee)")]
    end

    subgraph AI [Google AI Studio - Free Developer Tier]
        GeminiArgon["Gemini 4 Argon<br>(Deep Socratic Reasoning)"]
        GeminiFlash["Gemini 3.8 Flash<br>(Fast Flashcards & Summaries)"]
    end

    Clients --> Pages
    Pages -- API Requests --> Worker
    Worker -- HTTPS Proxy --> API

    API --> AuthModule
    API --> PromptGuard

    API -- SQLAlchemy 2.0 / asyncpg --> DB
    API -- Presigned Upload URL --> Pages
    Pages -. Direct PDF Upload / Download .-> R2

    PromptGuard --> GeminiArgon
    API --> GeminiFlash
```

---

## 2. Tech Stack & Zero-Cost Infrastructure

| Layer | Technology | Free / Student Tier Provider | Why We Picked It |
|---|---|---|---|
| **Frontend** | Next.js 15 (React 19, Tailwind CSS 4, TypeScript 5) | Cloudflare Pages | Fast global CDN, unlimited free requests, seamless preview branches. |
| **Edge Gateway** | Cloudflare Workers | Cloudflare Workers (Free) | 100,000 free requests/day for reverse proxying, CORS, and early domain filtering. |
| **Backend API** | FastAPI 0.115 (Python 3.14, Pydantic v2) | DigitalOcean App Platform / Droplet | $200 free credit via GitHub Student Developer Pack. Native async performance. |
| **Database** | PostgreSQL 16 (SQLAlchemy 2.0 + asyncpg) | Supabase (Free Tier) | 500 MB storage, built-in backups, connection pooling, and Row-Level Security. |
| **File Storage** | Cloudflare R2 (`boto3` presigned URLs) | Cloudflare R2 (Free Tier) | 10 GB storage and $0 egress fees. Avoids AWS S3 bandwidth bills. |
| **AI Companion** | Google Gemini API (Gemini 4 Argon & 3.8 Flash) | Google AI Studio (Free) | 15 free requests per minute, high reasoning quality, no credit card required. |

---

## 3. Data Design (Main Tables)
*Author: Hao Lam | Review: Duc Van | Edit: Dat Nguyen*

The database schema keeps data clean and strictly enforces student privacy with foreign keys and Row-Level Security.

```mermaid
erDiagram
    USERS ||--o{ TUTOR_PROFILES : has
    USERS ||--o{ BOOKINGS : books
    TUTOR_PROFILES ||--o{ BOOKINGS : receives
    COURSES ||--o{ TUTOR_PROFILES : covers
    COURSES ||--o{ STUDY_MATERIALS : includes
    BOOKINGS ||--o{ REVIEWS : gets
    BOOKINGS ||--o{ FLASHCARD_DECKS : generates

    USERS {
        uuid id PK
        string email
        string full_name
        string role
        timestamp created_at
    }
    COURSES {
        string code PK
        string name
        string department
    }
    TUTOR_PROFILES {
        uuid id PK
        uuid user_id FK
        string course_code FK
        decimal hourly_rate
        decimal rating_avg
        boolean is_verified
    }
    BOOKINGS {
        uuid id PK
        uuid student_id FK
        uuid tutor_id FK
        timestamp start_time
        timestamp end_time
        string status
        string meet_link
    }
    STUDY_MATERIALS {
        uuid id PK
        string course_code FK
        uuid uploader_id FK
        string title
        string r2_key
        int download_count
    }
    REVIEWS {
        uuid id PK
        uuid booking_id FK
        int rating
        string comment
    }
    FLASHCARD_DECKS {
        uuid id PK
        uuid booking_id FK
        uuid student_id FK
        json cards
        timestamp created_at
    }
```

---

## 4. Key Workflows (Mermaid Flows)
*Author: Hao Lam | Review: Dat Nguyen | Edit: Tri Le*

Here is how the main user actions flow through our zero-cost architecture:

### 4.1 Student Login & University Domain Gate
Only students with verified `@clc.fitus.edu.vn` Google accounts can access Mentora.

```mermaid
sequenceDiagram
    autonumber
    actor Student
    participant Pages as Cloudflare Pages (Next.js)
    participant Worker as Cloudflare Worker (Edge)
    participant API as FastAPI (DigitalOcean)
    participant DB as PostgreSQL (Supabase)

    Student->>Pages: Sign in with Google (@clc.fitus.edu.vn)
    Pages->>Worker: Forward Google OAuth token
    Worker->>Worker: Check domain suffix == "@clc.fitus.edu.vn"
    alt Invalid non-university email
        Worker-->>Pages: 403 Forbidden ("University email required")
        Pages-->>Student: Show friendly error banner
    else Valid University Email
        Worker->>API: POST /api/auth/google-login
        API->>DB: Find or create user record
        DB-->>API: User profile data
        API-->>Worker: Issue secure JWT access token
        Worker-->>Pages: Set HTTP-only auth cookie
        Pages-->>Student: Redirect to student dashboard
    end
```

### 4.2 Booking a Peer Tutoring Session
Prevents double-booking using a fast database transaction lock.

```mermaid
sequenceDiagram
    autonumber
    actor Student
    participant Pages as Cloudflare Pages
    participant Worker as Cloudflare Worker
    participant API as FastAPI (DigitalOcean)
    participant DB as PostgreSQL (Supabase)
    actor Tutor

    Student->>Pages: Pick tutor, subject & time slot
    Pages->>Worker: POST /api/bookings
    Worker->>API: Route request with JWT
    API->>DB: Begin transaction: check tutor slot availability
    alt Slot already booked
        DB-->>API: Conflict found
        API-->>Pages: 409 Conflict ("Slot was just taken")
        Pages-->>Student: Prompt to pick another slot
    else Slot available
        API->>DB: Insert booking (status: Confirmed) & commit
        DB-->>API: Booking ID created
        API->>API: Generate Google Meet session link
        API-->>Worker: 201 Created (Booking details + Meet link)
        Worker-->>Pages: Return confirmed booking
        API-->>Tutor: Send notification to tutor calendar
        Pages-->>Student: Show confirmed booking on calendar
    end
```

### 4.3 Socratic AI Companion (Guided Learning)
Instead of spitting out full homework solutions, the Prompt Guard ensures the AI responds with guiding questions.

```mermaid
sequenceDiagram
    autonumber
    actor Student
    participant Pages as Cloudflare Pages
    participant Worker as Cloudflare Worker
    participant API as FastAPI (DigitalOcean)
    participant Gemini as Google AI Studio (Gemini 4 Argon)

    Student->>Pages: "Write my SQL query for Lab 3"
    Pages->>Worker: POST /api/ai/socratic-chat (SSE Stream)
    Worker->>API: Stream request to backend
    API->>API: Prompt Guard injects system prompt:<br>"Never give direct code answers.<br>Ask leading questions to guide the student."
    API->>Gemini: Stream prompt + conversation history
    loop Token Streaming (Zero Wait Time)
        Gemini-->>API: Stream token chunks
        API-->>Worker: Stream SSE chunk
        Worker-->>Pages: Stream chunk to client
        Pages-->>Student: Types out: "What tables hold the data you need to join?"
    end
```

### 4.4 Direct-to-R2 Study Material Upload
Uploads large PDF slide decks directly to Cloudflare R2, bypassing our backend RAM to keep server requirements tiny.

```mermaid
sequenceDiagram
    autonumber
    actor Tutor
    participant Pages as Cloudflare Pages
    participant Worker as Cloudflare Worker
    participant API as FastAPI (DigitalOcean)
    participant R2 as Cloudflare R2 (Free Tier)
    participant DB as PostgreSQL (Supabase)

    Tutor->>Pages: Select "Calculus_Cheatsheet.pdf" (5 MB)
    Pages->>Worker: POST /api/materials/presigned-url
    Worker->>API: Request presigned PUT URL for R2
    API->>API: Sign temporary AWS S3 compatible URL (expires in 10 mins)
    API-->>Pages: Return presigned R2 upload URL
    Pages->>R2: HTTP PUT file directly to R2 (Zero backend RAM used)
    R2-->>Pages: 200 OK (Upload complete)
    Pages->>Worker: POST /api/materials (Save metadata)
    Worker->>API: Forward metadata (title, course_code, r2_key)
    API->>DB: INSERT INTO STUDY_MATERIALS
    DB-->>API: Material record saved
    API-->>Pages: Material live in course library
    Pages-->>Tutor: Display "Upload successful!"
```

### 4.5 Post-Session Summary & Automatic Flashcard Generation
At the end of a tutoring session, Gemini Flash analyzes the shared notes and outputs 3 to 5 study flashcards.

```mermaid
sequenceDiagram
    autonumber
    actor Tutor
    participant Pages as Cloudflare Pages
    participant Worker as Cloudflare Worker
    participant API as FastAPI (DigitalOcean)
    participant Gemini as Google AI Studio (Gemini 3.8 Flash)
    participant DB as PostgreSQL (Supabase)
    actor Student

    Tutor->>Pages: End session & submit rough meeting notes
    Pages->>Worker: POST /api/sessions/{id}/complete
    Worker->>API: Process session notes
    API->>Gemini: Request summary + 3 JSON flashcards
    Gemini-->>API: Return structured JSON flashcards
    API->>DB: INSERT INTO FLASHCARD_DECKS (cards JSON, student_id)
    DB-->>API: Saved successfully
    API-->>Pages: Session archived
    Pages-->>Tutor: "Session completed. Flashcards created."
    Pages-->>Student: Notification: "New flashcards ready to review in your deck!"
```

---

## 5. Security & Student Cost Control
*Author: Hao Lam | Review: Dat Nguyen | Edit: Duc Van*

- **Zero-cost guarantee:** Everything is hosted on free quotas (Cloudflare Pages, Cloudflare Workers, DigitalOcean Student Pack, Supabase, Cloudflare R2, Google AI Studio). No credit card overage risks.
- **University domain lock:** All logins are verified at the Cloudflare Worker edge to restrict access to `@clc.fitus.edu.vn`.
- **Direct storage upload:** Files upload straight to Cloudflare R2 with temporary presigned URLs. The backend never handles raw file bytes in memory.
- **Row-Level Security (RLS):** Supabase database policies isolate private student bookings and tutor earnings.
- **No secrets in code:** All tokens, keys, and credentials are read from environment variables and excluded from Git.
