# Implementation Plan: Study feed (Deferred)
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

**Branch**: `feature/sprint4-tri-social-feed` | **Date**: 2026-11-28 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/011-social-feed/spec.md`; API contract [contracts/feed-api.md](contracts/feed-api.md)

## Summary

The feed is **deferred**. Only the screens exist, and they show an unavailable state because `GET /api/feed` is not implemented. This plan records what exists and what a later sprint would build, so the folder is complete and nobody reads the screens as a delivered feature.

## Technical Context

**Language/Version**: TypeScript (Next.js 16.4.6, React 19.3.0); the backend part would be Python 3.14 and FastAPI

**Primary Dependencies**: Existing `frontend/src/lib/api.ts` client

**Storage**: None yet. The planned tables (posts, replies, helpful marks) are listed in `contracts/feed-api.md`; there is no migration.

**Testing**: None for the feed. The mentor profile page is tested under `004-mentor-profile`.

**Target Platform**: Web

**Project Type**: Web application

**Performance Goals**: Not applicable while deferred

**Constraints**: The page must not invent posts (FR-001)

**Scale/Scope**: Screens only

## Constitution Check

| Rule (`specs/constitution.md`) | Result |
| --- | --- |
| Rule 5.1: private data under RLS | Not applicable yet. A future posts table must have RLS before it ships. |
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
frontend/src/app/feed/page.tsx           # three-column shell, unavailable state
frontend/src/components/feed/            # Composer, PostCard
frontend/src/lib/feed-api.ts             # typed client for the contract
```

**Structure Decision**: If the feed is built, it becomes a new package `backend/mentora/features/feed/` (`api → service → repository`) with its own migration, following `AGENTS.md`.
