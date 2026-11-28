# Implementation Plan: Study progress (FG8, UC-09)
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

**Branch**: `feat/scrum-85-reviews-progress` | **Date**: 2026-11-28 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/014-progress-analytics/spec.md`

> Retro-specified on 2026-11-28 from the merged implementation.

## Summary

`GET /api/progress` aggregates the user's completed sessions on each request. No table is added: the repository reads bookings, slots, workspaces and revision assets under the user's RLS identity, and the service sums durations and collects topics.

## Technical Context

**Language/Version**: Python 3.14, TypeScript (Next.js 16.4.6, React 19.3.0)

**Primary Dependencies**: FastAPI, Pydantic, psycopg 3

**Storage**: Reads existing tables only (`bookings`, `slots`, `workspaces`, `revision_assets`)

**Testing**: `backend/tests/test_reviews_progress.py`; `backend/tests/e2e/browser_reviews_progress.py`

**Target Platform**: Web

**Project Type**: Web application

**Performance Goals**: Not measured; computed per request

**Constraints**: Own data only; no mastery claims

**Scale/Scope**: All-time totals for one user

## Constitution Check

| Rule (`specs/constitution.md`) | Result |
| --- | --- |
| Rule 5.1: private records under RLS | Pass. Queries run after `act_as(user)`. |
| Rule 1.1: the mentor evaluates mastery | Pass. The summary reports activity, not mastery. |

## Project Structure

### Documentation (this feature)

```text
specs/014-progress-analytics/
├── spec.md
├── plan.md
└── tasks.md
```

### Source Code (repository root)

```text
backend/mentora/features/progress/   # api.py, models.py, service.py, repository.py
backend/tests/test_reviews_progress.py
frontend/src/app/progress/page.tsx
frontend/src/lib/review-api.ts       # getProgress
```

**Structure Decision**: Feature package `features/progress/` following `api → service → repository`.
