# Implementation Plan: Session reviews and mentor reputation (FG7, UC-08)
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

**Branch**: `feat/scrum-85-reviews-progress` | **Date**: 2026-11-28 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/013-reviews-reputation/spec.md`

> Retro-specified on 2026-11-28 from the merged implementation.

## Summary

A `reviews` table with one row per booking stores three 1–5 ratings and a comment. The service checks role, ownership, completion and duplicates. RLS repeats the ownership and completion checks in the database. A `SECURITY DEFINER` function computes per-mentor averages without exposing other learners' rows.

## Technical Context

**Language/Version**: Python 3.14, TypeScript (Next.js 16.4.6, React 19.3.0)

**Primary Dependencies**: FastAPI, Pydantic (`extra="forbid"` contracts), psycopg 3

**Storage**: PostgreSQL table `reviews` and function `mentor_reputation` in `backend/migrations/009_reviews_progress.sql`

**Testing**: `backend/tests/test_reviews_progress.py`; browser journey `backend/tests/e2e/browser_reviews_progress.py`

**Target Platform**: Web

**Project Type**: Web application

**Performance Goals**: Not measured; reputation uses the index `reviews_mentor_created`

**Constraints**: One review per booking; outsiders get 404

**Scale/Scope**: Three fixed criteria

## Constitution Check

| Rule (`specs/constitution.md`) | Result |
| --- | --- |
| Rule 5.1: private records under RLS | Pass. Policies `review_read` and `review_insert`. |
| Rule 1.1: the human mentor is the authority | Pass. Reviews rate a human mentor; no AI is involved. |

## Project Structure

### Documentation (this feature)

```text
specs/013-reviews-reputation/
├── spec.md
├── plan.md
└── tasks.md
```

### Source Code (repository root)

```text
backend/
├── migrations/009_reviews_progress.sql
├── mentora/features/reviews/       # api.py, models.py, service.py, repository.py
└── tests/test_reviews_progress.py, e2e/browser_reviews_progress.py
frontend/src/
├── app/reviews/page.tsx            # eligible sessions, rating form, mentor reputation
├── app/mentors/[id]/page.tsx       # reputation on the public profile
└── lib/review-api.ts
```

**Structure Decision**: The feature package `features/reviews/` follows `api → service → repository` (`AGENTS.md`).
