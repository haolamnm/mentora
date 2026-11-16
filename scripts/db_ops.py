"""Safe operator commands for the one-time Supabase schema reset.

Runs on the operator host: PostgreSQL client tools for backup/restore, psycopg
for inventory and the wipe preview. Never uses Docker. Every command requires
``--confirm-ref`` and refuses the shared demo database.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parents[1]
WIPE_SQL = Path(__file__).resolve().parent / "wipe_public_schema.sql"
DEMO_DB = "mentora_s4"
DEFAULT_EXPORT_DIR = Path.home() / "mentora-backups"

INVENTORY_SQL = """
SELECT 'table' AS kind, tablename AS name
FROM pg_tables WHERE schemaname='public'
UNION ALL
SELECT 'view', viewname FROM pg_views WHERE schemaname='public'
UNION ALL
SELECT 'matview', matviewname FROM pg_matviews WHERE schemaname='public'
UNION ALL
SELECT 'routine', p.oid::regprocedure::text
FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
WHERE n.nspname='public' AND p.prokind IN ('f','p')
  AND NOT EXISTS (SELECT 1 FROM pg_depend d WHERE d.objid=p.oid AND d.deptype='e')
UNION ALL
SELECT 'type', t.typname
FROM pg_type t JOIN pg_namespace n ON n.oid=t.typnamespace
WHERE n.nspname='public' AND t.typtype IN ('e','d')
  AND NOT EXISTS (SELECT 1 FROM pg_depend d WHERE d.objid=t.oid AND d.deptype='e')
ORDER BY kind, name
"""


class OpsError(RuntimeError):
    """Operator error with a message safe to print (no credentials)."""


def database_name(url: str) -> str:
    return urlparse(url).path.rsplit("/", 1)[-1]


def ssl_mode(url: str) -> str:
    return (parse_qs(urlparse(url).query).get("sslmode") or [""])[0]


def is_local(url: str) -> bool:
    host = urlparse(url).hostname or ""
    return host in ("127.0.0.1", "localhost", "::1")


def validate_target(url: str | None, confirm_ref: str | None, expected_ref: str | None = None):
    """Return the URL or raise an OpsError. Never echo the password."""
    if not confirm_ref:
        raise OpsError("--confirm-ref is required; pass the Supabase project ref you intend to change")
    if not url:
        raise OpsError("MENTORA_DATABASE_URL is not set")
    name = database_name(url)
    if name == DEMO_DB:
        raise OpsError(f"refusing to operate on the shared demo database {DEMO_DB}")
    if expected_ref:
        host = urlparse(url).hostname or ""
        if expected_ref not in host and expected_ref != confirm_ref:
            raise OpsError("--confirm-ref does not match MENTORA_SUPABASE_REF")
    if confirm_ref and expected_ref and confirm_ref != expected_ref:
        raise OpsError("--confirm-ref does not match MENTORA_SUPABASE_REF")
    if ssl_mode(url) != "require" and not is_local(url):
        raise OpsError("MENTORA_DATABASE_URL must set sslmode=require")
    return url


def build_backup_command(url: str, out: Path) -> list[str]:
    return [
        "pg_dump",
        "--format=custom",
        "--schema=public",
        "--no-owner",
        "--no-privileges",
        f"--file={out}",
        url,
    ]


def build_restore_list_command(dump: Path) -> list[str]:
    return ["pg_restore", "--list", str(dump)]


def build_restore_command(url: str, dump: Path) -> list[str]:
    return ["pg_restore", "--no-owner", "--no-privileges", f"--dbname={url}", str(dump)]


def export_path(prefix: str, out: str | None) -> Path:
    if out:
        path = Path(out).expanduser()
    else:
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        path = DEFAULT_EXPORT_DIR / f"{prefix}-{stamp}"
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def connect(url: str):
    import psycopg
    from psycopg.rows import dict_row

    return psycopg.connect(url, row_factory=dict_row, connect_timeout=10)


def list_public_objects(url: str) -> list[dict]:
    with connect(url) as conn:
        return conn.execute(INVENTORY_SQL).fetchall()


def table_counts(url: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    with connect(url) as conn:
        tables = conn.execute(
            "SELECT tablename FROM pg_tables WHERE schemaname='public' ORDER BY tablename"
        ).fetchall()
        for row in tables:
            name = row["tablename"]
            counts[name] = conn.execute(
                'SELECT count(*) AS n FROM public."{}"'.format(name.replace('"', '""'))
            ).fetchone()["n"]
    return counts


def write_json(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def run(command: list[str]) -> None:
    completed = subprocess.run(command, check=False)
    if completed.returncode != 0:
        raise OpsError(f"command failed: {command[0]}")


def inventory(args) -> None:
    url = validate_target(os.getenv("MENTORA_DATABASE_URL"), args.confirm_ref, args.expected_ref)
    objects = list_public_objects(url)
    counts = table_counts(url)
    payload = {
        "database": database_name(url),
        "captured_at": datetime.now(timezone.utc).isoformat(),
        "objects": objects,
        "row_counts": counts,
    }
    out = export_path("inventory", args.out)
    write_json(out, payload)
    print(f"public objects: {len(objects)}")
    for row in objects:
        if row["kind"] == "table":
            print(f"  table {row['name']}: {counts.get(row['name'], 0)} rows")
        else:
            print(f"  {row['kind']} {row['name']}")
    print(f"inventory written to {out}")


def backup(args) -> None:
    url = validate_target(os.getenv("MENTORA_DATABASE_URL"), args.confirm_ref, args.expected_ref)
    out = export_path("backup", args.out)
    run(build_backup_command(url, out))
    print(f"backup written to {out}")


def restore_check(args) -> None:
    dump = Path(args.dump).expanduser()
    if not dump.is_file():
        raise OpsError(f"dump not found: {dump}")
    run(build_restore_list_command(dump))
    into = args.into
    validate_target(into, args.confirm_ref, None)
    before = table_counts(into)
    run(build_restore_command(into, dump))
    after = table_counts(into)
    if before != after:
        print(json.dumps({"before": before, "after": after}, indent=2))
        raise OpsError("restore changed counts unexpectedly; inspect before/after")
    print(f"restore-check passed for {len(after)} tables")


def wipe(args) -> None:
    url = validate_target(os.getenv("MENTORA_DATABASE_URL"), args.confirm_ref, args.expected_ref)
    objects = list_public_objects(url)
    print("objects to drop:")
    for row in objects:
        print(f"  {row['kind']} {row['name']}")
    if not args.apply:
        print("preview only; re-run with --apply to drop these objects")
        return
    command = [
        "psql",
        url,
        "--single-transaction",
        "--set=ON_ERROR_STOP=1",
        "--file",
        str(WIPE_SQL),
    ]
    run(command)
    remaining = list_public_objects(url)
    if remaining:
        raise OpsError(f"wipe incomplete: {len(remaining)} public objects remain")
    print("wipe complete: public schema is empty")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Mentora Supabase reset operations")
    parser.add_argument("--confirm-ref", required=True, help="Supabase project ref you intend to change")
    parser.add_argument("--expected-ref", default=os.getenv("MENTORA_SUPABASE_REF"))
    sub = parser.add_subparsers(dest="command", required=True)

    p_inventory = sub.add_parser("inventory", help="List public objects and row counts")
    p_inventory.add_argument("--out")
    p_inventory.set_defaults(func=inventory)

    p_backup = sub.add_parser("backup", help="Write a custom-format schema=public dump")
    p_backup.add_argument("--out")
    p_backup.set_defaults(func=backup)

    p_restore = sub.add_parser("restore-check", help="List and restore a dump, then compare counts")
    p_restore.add_argument("--dump", required=True)
    p_restore.add_argument("--into", required=True)
    p_restore.set_defaults(func=restore_check)

    p_wipe = sub.add_parser("wipe", help="Preview or drop every non-extension object in public")
    p_wipe.add_argument("--apply", action="store_true")
    p_wipe.set_defaults(func=wipe)
    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        args.func(args)
    except OpsError as ex:
        print(f"ERROR: {ex}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
