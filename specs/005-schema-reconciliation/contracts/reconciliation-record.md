# Contract: reconciliation record

Every object that differs between the supplied diagram and the repository carries one row in the reconciliation table in `spec.md`. A row is complete only when all fields below are present.

| Field | Required | Meaning |
|---|---|---|
| Object | yes | The diagram name exactly as supplied (`identities`, `credentials`, `mentor_areas`, …). |
| Repository reality | yes | What actually exists, or `does not exist`. |
| Canonical name | when it exists | The name the code and migrations use. |
| Status | yes | `as-built`, `renamed`, `moved`, `key-corrected`, `absent`, `scheduled`, `retained-exception`. |
| Reason | yes | Why this status, in one sentence. |
| Consumer | when retained or renamed | The route, service, test or migration that reads it, or `none`. |
| Resolution | yes | The migration or documentation change that makes the two descriptions agree. |
| Live action | yes | `none`, `inventory-only`, or `gated-ddl` (requires spec-004 approval). |

## Rules

1. `absent` means no migration creates the object and no consumer reads it. It must not be silently recreated.
2. `renamed`/`moved` must point to the existing object, and the spec must not draw both names as separate tables.
3. `scheduled` requires a named future spec; it is out of scope here.
4. `retained-exception` must state the compensating safeguard (for example, legacy arrays kept for the API, with a normalized join table as the source of truth).
5. Any `gated-ddl` row blocks live application until written owner approval, a verified backup and a passed rehearsal are recorded.

## Completeness check

- Count of diagram objects = count of reconciliation rows.
- Zero rows with an empty `Consumer` where status is `renamed`, `moved` or `retained-exception`.
- Zero rows with status `absent` that also appear in the as-built diagrams.
