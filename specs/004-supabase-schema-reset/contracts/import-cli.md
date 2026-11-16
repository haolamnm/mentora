# Contract: data-foundation import CLI

**Entry point**: `scripts/import_data_foundation.py` (run with `uv run --project backend python ...`)
**Service seam**: `mentora.features.admin.imports.ImportService`

## Command surface

| Flag | Required | Behaviour |
|---|---|---|
| `--dry-run` | default | Parse and report; never writes. |
| `--apply` | one of the two modes | Persist the import. Requires `MENTORA_IMPORT_DATABASE_URL` and `--approve-status-mapping`. |
| `--approve-status-mapping` | with `--apply` | Confirms the reviewed open/assigned mapping. Without it, `--apply` exits with a usage error. |
| `--rollback <batch-id>` | no | Preview (`--apply` absent) or apply a batch rollback. |
| `--roster <path>` | at least one | `Data/raw/user.csv`. |
| `--tutors <path>` | at least one | `Data/raw/tutor.csv`. |
| `--classes <path>` | at least one | `Data/raw/course.csv`. |

Environment:

- `MENTORA_IMPORT_DATABASE_URL` — isolated non-production database for `--apply`/`--rollback`. The CLI refuses `mentora_s4`.
- Credentials are never accepted as command-line arguments and never appear in output or logs.

Exit codes: `0` success/report; `1` rollback target not found; `2` missing environment, refused demo database, or missing mode/approval.

## Dry-run report (JSON, stdout)

```json
{
  "dry_run": true,
  "status_totals": {"open": 248, "assigned": 270},
  "roster": {"input": 1811, "valid": 1811, "rejected": 0},
  "tutors": {"input": 420, "valid": 420, "rejected": 0, "unknown_graduation_years": 11},
  "classes": {"input": 518, "valid": 518, "rejected": 0},
  "issues": [
    {"row_number": 12, "entity": "class", "field": "subject", "code": "unmapped_subject"}
  ]
}
```

Rules:

- `issues` contains only `row_number`, `entity`, `field`, `code` and the aggregate label where the spec allows it. It never contains names, student numbers, emails, addresses, raw student context, salaries or connection strings.
- `status_totals` is present whenever classes are parsed.
- Counts for the supplied files must be 1,811 / 420 / 518, with 248 open and 270 assigned and 11 unknown graduation years before `--apply` is allowed.

## Apply report (JSON, stdout)

Adds per-dataset `batch_id`, `checksum`, `inserted`, `updated`, `unchanged`, plus top-level `state` and `unchanged`:

```json
{
  "dry_run": false,
  "state": "completed",
  "unchanged": false,
  "status_totals": {"open": 248, "assigned": 270},
  "roster": {"input": 1811, "valid": 1811, "rejected": 0, "batch_id": "...", "checksum": "...", "inserted": 1811, "updated": 0, "unchanged": false},
  "tutors": {"input": 420, "valid": 420, "rejected": 0, "unknown_graduation_years": 11, "batch_id": "...", "checksum": "...", "inserted": 420, "updated": 0, "unchanged": false},
  "classes": {"input": 518, "valid": 518, "rejected": 0, "batch_id": "...", "checksum": "...", "inserted": 518, "updated": 0, "unchanged": false},
  "issues": []
}
```

Idempotency contract:

- Re-running the same file content (same checksum) after a `completed` batch with zero issues reports `unchanged: true`, `inserted: 0`, `updated: 0`, and writes nothing.
- A batch that ended `partial` is not short-circuited; it re-runs so newly added aliases can resolve unresolved labels.
- Every file must be independently repeatable; a partial run must identify affected rows by `row_number`.

## Rollback report

Returns the batch identity, deletable counts and conflict counts, and `applied: false` for a preview. A rollback removes only rows whose first and last batch equal the target and that have no owner/user activity; it records `rollback_conflict` issues instead of deleting protected rows.
