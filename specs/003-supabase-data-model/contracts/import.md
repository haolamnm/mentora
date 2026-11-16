# CSV Import Contract

**Entry point**: Server-side command, not a public HTTP endpoint. The implementation is planned as `scripts/import_data_foundation.py` and delegates database writes to the feature service/repository layer.

## Invocation contract

```bash
uv run --project backend python scripts/import_data_foundation.py \
  --dry-run \
  --roster "Data/raw/user.csv" \
  --tutors "Data/raw/tutor.csv" \
  --classes "Data/raw/course.csv"
```

- `--dry-run` is the default and performs no database writes.
- `--apply` is explicit, server-side, and requires the operator to confirm the reviewed source/status mapping before a publishable import.
- `--rollback <batch-id>` previews rollback by default; `--rollback <batch-id> --apply` performs the batch rollback after the administrator reviews conflicts.
- An identical source/checksum replay returns the existing result without duplicate writes.
- A file with changed content creates a new batch and updates source-controlled attributes only. It never overwrites profile ownership, claim decisions, moderation state, or user-managed content.
- The command does not run against the production Supabase project by default and does not accept database credentials on the command line.

## Input handling

1. Decode UTF-8/UTF-8-with-BOM and parse CSV quoting before splitting list-valued cells.
2. Identify source rows by source plus external ID; derive class source from the URL host.
3. Normalize taxonomy labels through unique approved aliases. Retain safe original labels and report unmapped/ambiguous labels. Do not guess areas, subjects, or levels.
4. Treat student numbers as text, lowercase roster email, and treat graduation year `0` as unknown.
5. Map both unassigned class statuses to `open`, and the assigned status to `assigned`, only after the data owner approves the mapping.
6. Drop salary columns before staging, reporting, logging, or persistence. No salary value may appear in a database row, error message, or report.
7. Store exact address, student context, source URL, and detailed requirements only in the protected class-detail relation.
8. Keep imported profiles and resources unpublished until required ownership/source/privacy review is complete.
9. Do not create accounts from roster rows or automatically link records by name/email.

## Report contract

Return a machine-readable summary containing:

- source name, file checksum, dry-run/applied status, and batch ID when applied;
- input, inserted, updated, unchanged, rejected, and ignored counts;
- duplicate source IDs, invalid years, unmapped aliases, and row numbers for failed records;
- class status totals;
- no names, student numbers, emails, salaries, exact addresses, raw student descriptions, tokens, or connection strings.

The report identifies rows by source and row number; administrators can inspect the source file locally. A batch rollback removes only unclaimed/unmodified records first introduced and last seen by that batch. Records claimed or edited by real users, or seen in later imports, are hidden/flagged for review rather than cascaded away.

Study materials are imported by the separate resource workflow in [api.md](api.md) and the resource user-story tasks. It inventories the 240 PDFs and one HTML file without uploading or publishing them until source and redistribution review is complete.
