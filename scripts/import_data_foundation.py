"""Server-side CSV import for the data foundation (dry-run by default).

Usage:
  uv run --project backend python scripts/import_data_foundation.py --dry-run \
      --roster "Data/raw/user.csv" --tutors "Data/raw/tutor.csv" --classes "Data/raw/course.csv"
  uv run --project backend python scripts/import_data_foundation.py --apply \
      --approve-status-mapping --roster ... --tutors ... --classes ...
  uv run --project backend python scripts/import_data_foundation.py --rollback <batch-id> [--apply]

``--apply`` requires MENTORA_IMPORT_DATABASE_URL in the environment and never
accepts credentials on the command line. The demo database ``mentora_s4`` is
refused. Reports are aggregate-only.
"""

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

DEMO_DB = "mentora_s4"


def configure_database() -> None:
    url = os.getenv("MENTORA_IMPORT_DATABASE_URL")
    if not url:
        print(
            "ERROR: --apply/--rollback requires MENTORA_IMPORT_DATABASE_URL "
            "(an isolated non-production database).",
            file=sys.stderr,
        )
        sys.exit(2)
    if url.rsplit("/", 1)[-1] == DEMO_DB:
        print(f"ERROR: refusing to import into the demo database {DEMO_DB}.", file=sys.stderr)
        sys.exit(2)
    os.environ["DATABASE_URL"] = url


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Mentora data-foundation CSV import")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="Parse and report only (default).")
    mode.add_argument("--apply", action="store_true", help="Persist the import.")
    parser.add_argument(
        "--approve-status-mapping",
        action="store_true",
        help="Confirm the reviewed open/assigned status mapping before --apply.",
    )
    parser.add_argument("--rollback", metavar="BATCH_ID", help="Preview or apply a batch rollback.")
    parser.add_argument("--roster", help="Path to user.csv")
    parser.add_argument("--tutors", help="Path to tutor.csv")
    parser.add_argument("--classes", help="Path to course.csv")
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    sources = {}
    for key, value in (("roster", args.roster), ("tutors", args.tutors), ("classes", args.classes)):
        if value:
            sources[key] = Path(value)

    if args.rollback:
        configure_database()
        from mentora.core.db import db
        from mentora.features.admin.imports import ImportService

        try:
            result = ImportService(db).rollback(args.rollback, apply=args.apply)
        except LookupError as ex:
            print(json.dumps({"error": str(ex)}), file=sys.stderr)
            sys.exit(1)
        print(json.dumps(result, indent=2, default=str))
        return

    if not sources:
        parser.error("Provide at least one of --roster, --tutors or --classes.")

    if args.apply:
        if not args.approve_status_mapping:
            parser.error("--apply requires --approve-status-mapping to confirm the status mapping.")
        configure_database()
    from mentora.core.db import db
    from mentora.features.admin.imports import ImportService

    service = ImportService(db)
    if not args.apply:
        report = service.parse_report(sources)
    else:
        report = service.apply(
            sources["roster"],
            sources["tutors"],
            sources["classes"],
            approve_status_mapping=args.approve_status_mapping,
            operator=os.getenv("USER", "cli"),
        )
    print(json.dumps(report, indent=2, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
