# Implementation Plan: Revision Assets

**Branch**: `docs/007-revision-assets` | **Date**: 2026-11-16 | **Spec**: `specs/007-revision-assets/spec.md`

**Input**: Feature specification from `specs/007-revision-assets/spec.md`

## Summary

Deliver the Revision Assets capability as a hardening and completion increment of the existing learning-core revision pipeline. The repository already generates, validates, persists and displays source-linked revision assets behind participant consent; this plan closes the remaining specification gaps rather than creating a second subsystem.

The increment will:

1. Audit the existing `/api/workspaces/{id}/revisions` lifecycle against the specification and record any gaps.
2. Keep the existing consent, source-version, idempotency, rate-limit and failure-preservation contracts; add or align deterministic tests for every required failure path.
3. Verify the connected `/learn` view shows the summary, three-day plan, quiz, flashcards, source version/provider/model/prompt metadata, source identity and the “not proof of mastery” disclosure.
4. Keep generated sets immutable and append-only; regeneration adds a new set and preserves older labels.
5. Produce real API, database, browser and negative-path evidence without a live provider.

No new data model is required for the first version. The existing `workspace_versions`, `workspace_consents`, `revision_requests` and `revision_assets` tables remain the source of truth.

## Technical Context

**Language/Version**: Python 3.11+ (the repository pins and runs a newer Python via `uv`); TypeScript 5 with React 19.

**Primary Dependencies**: FastAPI, Pydantic, psycopg, PostgreSQL row-level security; Next.js 16.4.1 App Router, React 19, Tailwind CSS 4. Existing server-only provider Adapter and deterministic test provider.

**Storage**: PostgreSQL 17. Reuse `002_learning.sql` tables: workspaces, workspace versions, consents, revision requests and revision assets. No second asset store is introduced.

**Testing**: pytest integration tests through FastAPI and the disposable PostgreSQL database; direct RLS checks; Playwright browser journeys against a real Next/FastAPI stack; Ruff for Python; ESLint and the production build for the frontend.

**Target Platform**: Client–server web application; local Docker PostgreSQL, FastAPI on loopback, Next.js in the browser. Desktop and 390px mobile layouts are in scope for the connected learning view.

**Project Type**: Web application with a Next.js client and a FastAPI service.

**Performance Goals**: A generation call is bounded by the configured provider timeout (20 seconds default, 45 seconds maximum); at most one pending request per workspace and three attempts per minute. Saved assets must appear immediately on refresh without another provider call.

**Constraints**: No live provider in regression; no automatic retries; no audio/video; no new revision subsystem; no provider output rendered as HTML; no secrets in logs or evidence; private data protected by RLS and participant checks. Provider success, cost and data-policy quality remain separate gates.

**Scale/Scope**: Course-project scale. One workspace per booking; three-day plans; three to five quiz items; three to ten flashcards; multiple immutable generations per workspace. Live inference is opt-in and outside the regression suite.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Gate | Result |
|---|---|---|
| Pedagogical primacy of the human peer mentor | The UI must present generated content as a suggestion for mentor-led review, not a replacement tutor or proof of mastery | PASS — the specification and existing `/learn` copy require mentor review and reject mastery claims |
| Meowtor as an active-learning booster, not a solver | Output is structured study material; complete homework, exam answers and finished code are refused; unsafe source handling is explicit | PASS — typed content contract, provider instruction and input checks enforce the boundary; heuristic coverage remains documented as limited |
| Distraction-free two-person workspace; no recording | The feature reads saved notes only and must not record audio or video | PASS — no media capture is introduced |
| Universal academic inclusivity | The learner-facing surface must remain readable without markdown knowledge and disclose answers accessibly | PASS — plain-text rendering and disclosure controls; accessibility check is part of verification |
| Security, privacy and zero-cost architecture | Participant-only access, explicit consent, RLS, no public training, provider optional | PASS — existing workspace consent and RLS are reused; no paid service is required for tests |
| Technology stack boundaries | Reuse Next.js/React/FastAPI/PostgreSQL and the server-only Adapter | PASS — no stack change |
| Governance | No constitutional amendment is required | PASS — feature work only; constitution untouched |

No constitutional violations or exceptions are required. The Complexity Tracking section is therefore empty.

**Post-design re-check (2026-11-16)**: PASS. The research, data-model and contract artifacts reuse the existing consent, source-pinning, RLS and provider boundaries; no new principle conflict was introduced.

## Project Structure

### Documentation (this feature)

```text
specs/007-revision-assets/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── revision-assets.md
├── checklists/
│   └── requirements.md
└── tasks.md              # created later by /speckit-tasks
```

### Source Code (repository root)

```text
backend/
├── mentora/
│   ├── ai/
│   │   └── adapter.py                 # provider Protocol, source checks, configured provider
│   └── features/
│       └── learning/
│           ├── api.py                 # workspace, consent, completion and revision routes
│           ├── service.py             # authorization, transactions, idempotency, failure handling
│           ├── repository.py          # workspace/version/consent/request/asset queries
│           └── models.py              # RevisionContent and lifecycle contracts
├── migrations/
│   └── 002_learning.sql               # existing private workspace and revision tables
└── tests/
    ├── test_learning.py               # consent, source, idempotency, failures, RLS
    ├── test_ai_failure_paths.py       # timeout/malformed/stale/retry (S4-29 branch)
    └── e2e/
        └── browser_learning.py        # two-account browser rehearsal

frontend/
└── src/
    ├── app/learn/page.tsx             # connected revision view and consent controls
    └── lib/learning-api.ts            # typed workspace/revision client

docs/
└── pa4-implementation/
    └── api-contracts.md               # canonical teammate-facing contract
```

**Structure Decision**: Reuse the existing learning feature and its typed endpoints. The feature is a client–server slice: the Next.js `/learn` view reads a saved workspace snapshot, while FastAPI owns identity, consent, source pinning, transaction scope, provider access and persistence. No new package or migration is planned.

## Complexity Tracking

No constitutional violations. No exceptional complexity requires justification.

The only deliberate reuse is the existing learning-core revision lifecycle rather than a new subsystem; this keeps one source of truth for consent, source identity and failure handling.
