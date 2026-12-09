# Implementation Plan: Study feed (Deferred)
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

**Branch**: `feature/sprint4-tri-social-feed` | **Date**: 2026-11-28 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/011-social-feed/spec.md`; API contract [contracts/feed-api.md](contracts/feed-api.md)

## Summary

The feed is **implemented**. The screens call the live API: `GET /api/feed` lists posts with author cards, Helpful and reply counts, and a mentor offer reads the next free slot from stored rows. `POST /api/posts`, the Helpful toggle, replies and author soft-delete follow `contracts/feed-api.md`, with role/kind rules and length limits enforced on the server.

## Technical Context

**Language/Version**: TypeScript (Next.js 16.4.6, React 19.3.0); Python 3.14 and FastAPI on the server

**Primary Dependencies**: `frontend/src/lib/api.ts` client through `frontend/src/lib/feed-api.ts`; FastAPI, Pydantic and psycopg on the server

**Storage**: PostgreSQL `posts`, `replies` and `post_helpfuls` (`backend/migrations/013_feed.sql`), with RLS and aggregate functions for author cards, Helpful totals and the next open slot

**Testing**: `backend/tests/test_feed.py` through HTTP (role kinds, limits, pagination, author-only delete, RLS, persistence); the mentor profile page is tested under `004-mentor-profile`

**Target Platform**: Web

**Project Type**: Web application

**Performance Goals**: The feed is a bounded page (`limit` ≤ 50, newest first with a `before` cursor); indexes cover the created-at and author listings

**Constraints**: Only signed-in users read or write; text is rendered as text; Helpful totals never reveal who reacted

**Scale/Scope**: One feed page, post composer, replies and Helpful; no images, notifications or ranking

## Constitution Check

| Rule (`specs/constitution.md`) | Result |
| --- | --- |
| Rule 5.1: private data under RLS | Pass. `posts`, `replies` and `post_helpfuls` have RLS; writes are owner-only and Helpful marks are readable only by their owner, while totals use a `SECURITY DEFINER` aggregate. |
| Rule 2.2: no homework solving by Meowtor | Pass. The feed adds no AI. |

## Project Structure

### Documentation (this feature)

```text
specs/011-social-feed/
├── spec.md
├── plan.md
├── tasks.md
└── contracts/feed-api.md
```

### Source Code (repository root)

```text
backend/mentora/features/feed/          # api → service → repository (+ models)
backend/migrations/013_feed.sql         # posts, replies, post_helpfuls, RLS, helpers
backend/tests/test_feed.py              # HTTP acceptance and RLS tests
frontend/src/app/feed/page.tsx           # three-column shell
frontend/src/components/feed/            # Composer, PostCard
frontend/src/lib/feed-api.ts             # typed client for the contract
```

**Structure Decision**: A dedicated `backend/mentora/features/feed/` package with its own migration follows the layered feature pattern in `AGENTS.md`; it is not added to the graded functional groups.
