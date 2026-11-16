# Implementation Plan: Database schema reconciliation and as-built diagram

**Branch**: `design_data` | **Date**: 2026-11-16 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `specs/005-schema-reconciliation/spec.md`

## Summary

Make the repository the single canonical description of the Mentora database and prove the supplied ER diagram against it. The plan adds a machine-checked schema catalogue test, a reconciliation record for every object that differs between the supplied diagram and the migrations, and a structured as-built data model. No runtime behaviour changes, no frontend change, no new tables from the old diagram. `Data/raw` mappings already implemented in spec 004 are documented and verified, not re-implemented. Live database corrections stay behind the spec-004 owner gate.

## Technical Context

**Language/Version**: Python 3.14 (pinned), SQL (PostgreSQL 15+)

**Primary Dependencies**: FastAPI/psycopg backend (unchanged), pytest, `scripts/db_ops.py` inventory from spec 004

**Storage**: PostgreSQL — local disposable `mentora_pa3_test` for verification; managed Supabase only read-only for inventory, writes gated

**Testing**: pytest schema-catalogue assertions in `backend/tests/test_schema_catalog.py`; existing booking/learning/data-foundation suites

**Target Platform**: Developer/operator host; Supabase dashboard for evidence; no new deploy target

**Project Type**: Web service with documentation/verification deliverables

**Performance Goals**: Verification is a single `information_schema` query plus one pytest run; no user-facing latency change

**Constraints**: Frontend untouched; no response-shape change; every `public` table keeps RLS; repository migrations are canonical; diagram-only objects are not created; live DDL gated

**Scale/Scope**: 27 public tables (plus the `class_listings` view) after migrations `001`–`009`; 3 CSV files (1,811 / 420 / 518 rows)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Check | Result |
|---|---|---|
| 1. Human peer mentor authority | No instructional behaviour is added; only schema documentation | PASS |
| 2. Meowtor AI booster only | No AI behaviour changes | PASS |
| 3. Two-person private workspace | Workspace and revision tables are documented and preserved unchanged | PASS |
| 4. Universal academic inclusivity | Catalogues cover grades 1–12, preschool, exam prep, languages | PASS |
| 5.1 RLS protects private data | Access notes must match `pg_policies`; the catalogue test asserts RLS on every table | PASS |
| 5.2 No personal data in public corpora | Roster and private details are explicitly admin/owner-only in the model | PASS |
| 5.3 Zero-cost architecture | No paid tooling or new service | PASS |
| Stack boundaries | No frontend change; backend/Supabase only | PASS |
| Amendment protocol | No constitutional change | PASS |

No violations; Complexity Tracking stays empty.

## Project Structure

### Documentation (this feature)

```text
specs/005-schema-reconciliation/
├── plan.md
├── spec.md                  # corrected Mermaid diagrams + reconciliation + data mapping
├── research.md              # Phase 0 decisions
├── data-model.md            # canonical table catalogue with access notes
├── quickstart.md            # verification runbook
├── contracts/
│   ├── schema-inventory.md  # expected public objects and key types
│   └── reconciliation-record.md # decision-record format
└── tasks.md                 # Phase 2 output (not created here)
```

### Source Code (repository root)

```text
backend/
├── migrations/
│   ├── 001_baseline.sql
│   ├── 002_learning.sql
│   ├── 003_data_foundation.sql
│   ├── 004_tutor_directory_classes.sql
│   ├── 005_claims_applications.sql
│   ├── 006_resources.sql            # created then dropped by 007
│   ├── 007_trim_unused_tables.sql   # drops auth_identities, claims, applications, resources
│   ├── 008_trim_unused_columns.sql  # drops verified_user_id, resolved, sort_order
│   └── 009_merge_class_details.sql  # merges private class fields, adds class_listings view
├── mentora/                          # unchanged
└── tests/
    ├── test_schema_catalog.py        # NEW: exact public table/column/key-type catalogue
    └── (existing suites unchanged)
scripts/
└── db_ops.py                         # reused for live inventory, unchanged
frontend/                             # UNCHANGED — verified by git diff
```

**Structure Decision**: Keep the existing layout. This feature is documentation plus one verification test; no service, router or migration is introduced unless the reconciliation record reveals a defect that existing migrations do not cover.

## Phase 0: Research decisions

See [research.md](./research.md). Key decisions:

1. **Canonical = repository migrations.** The supplied diagram is live-database evidence, corrected in the spec.
2. **No diagram-only objects.** `credentials`, `credential_decisions`, `application_events`, `courses` table, `oauth_states`, `signup_tickets`, `users.email`, `onboarded_at`, `teaching_scope`, `out_of_scope`, `mentor_contact`, `mentor_credential_status` are documented as absent. A future consumer creates them.
3. **Renames, not parallel tables.** `identities` → `auth_identities`, `mentor_areas` → `mentor_profile_areas`, inline provenance → `mentor_profile_sources`, `student_info` → `student_context`, `uploaded_by` → `contributor_user_id`.
4. **Key-type corrections.** `areas.id` and all catalogue keys are `uuid`, not `int`; `mentor_profiles.id` is the PK and `user_id` is a unique owner.
5. **Arrays retained.** `courses`/`subjects` stay documented as an intentional non-1NF exception for backend compatibility.
6. **Verification is executable.** A pytest catalogue test fails when a table, key column, key type or RLS flag drifts from the spec.
7. **Data mapping is verified, not rebuilt.** Spec 004's importer already implements the mapping; this feature checks counts and exclusions.
8. **Live changes gated.** Inventory may read the live project; DDL needs written approval, backup and rehearsal.

## Phase 1: Design artifacts

- [data-model.md](./data-model.md) — canonical catalogue: table, PK type, key FKs, state columns, access note, diagram status.
- [contracts/schema-inventory.md](./contracts/schema-inventory.md) — the expected set of `public` objects and key column types.
- [contracts/reconciliation-record.md](./contracts/reconciliation-record.md) — fields every reconciliation decision must carry.
- [quickstart.md](./quickstart.md) — run migrations, dump the catalogue, compare, run tests, verify data mapping.

## Post-design Constitution re-check

| Gate | Post-design result |
|---|---|
| Human mentor authority | PASS — documentation only |
| Workspace privacy | PASS — access notes include the existing participant rules |
| RLS on every public table | PASS — asserted by `test_schema_catalog.py` |
| Frontend contract | PASS — no frontend change; existing suites remain authoritative |
| Zero cost / no Docker for live | PASS — local test DB only; Supabase reads via `db_ops.py` |

## Risks and mitigations

| Risk | Mitigation |
|---|---|
| The diagram drifts again | `test_schema_catalog.py` compares the code-produced schema with the catalogue on every run |
| A live-only object is dropped by a future reset | Reconciliation table names every one and its status |
| Renaming an object breaks a reader | Canonical names are the repository's; no rename of anything the code reads |
| Data mapping silently diverges | Dry-run counts (1,811 / 420 / 518, 248/270, 11) are part of verification |
| Diagram-only table is mistaken for real | Explicit "absent today" status in the spec and the catalogue |
