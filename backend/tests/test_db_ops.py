"""Operator guard tests for scripts/db_ops.py (no network, no Docker)."""

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts import db_ops  # noqa: E402

SUPABASE = (
    "postgresql://postgres.ref:secret@aws-0-ap-southeast-1.pooler.supabase.com:5432/postgres"
    "?sslmode=require"
)


def test_confirm_ref_is_required():
    with pytest.raises(db_ops.OpsError, match="confirm-ref"):
        db_ops.validate_target(SUPABASE, None)


def test_demo_database_is_refused():
    with pytest.raises(db_ops.OpsError, match="demo"):
        db_ops.validate_target(
            "postgresql://postgres@127.0.0.1:55440/mentora_s4", "ref"
        )


def test_tls_is_required_for_remote_hosts():
    with pytest.raises(db_ops.OpsError, match="sslmode=require"):
        db_ops.validate_target(SUPABASE.replace("?sslmode=require", ""), "ref")


def test_local_target_may_skip_tls():
    url = "postgresql://postgres@127.0.0.1:55440/mentora_pa3_test"
    assert db_ops.validate_target(url, "local") == url


def test_ref_mismatch_never_echoes_the_password():
    with pytest.raises(db_ops.OpsError) as error:
        db_ops.validate_target(SUPABASE, "other-ref", expected_ref="expected-ref")
    assert "secret" not in str(error.value)


def test_backup_command_is_custom_schema_public():
    command = db_ops.build_backup_command(SUPABASE, Path("/tmp/b.dump"))
    assert "--format=custom" in command
    assert "--schema=public" in command
    assert "--no-owner" in command
    assert "--no-privileges" in command
    assert command[-1] == SUPABASE


def test_restore_check_lists_the_dump_first():
    command = db_ops.build_restore_list_command(Path("/tmp/b.dump"))
    assert command[:2] == ["pg_restore", "--list"]


def test_wipe_sql_enumerates_objects_and_skips_extensions():
    sql = (ROOT / "scripts" / "wipe_public_schema.sql").read_text(encoding="utf-8")
    assert "DROP SCHEMA" not in sql.upper()
    for kind in ("VIEW", "MATERIALIZED VIEW", "TABLE", "ROUTINE", "TYPE"):
        assert f"DROP {kind}" in sql
    assert sql.count("deptype = 'e'") == 5


def test_inventory_covers_every_object_kind_and_excludes_extensions():
    sql = db_ops.INVENTORY_SQL
    for kind in ("table", "view", "matview", "routine", "type"):
        assert f"'{kind}'" in sql
    assert "deptype='e'" in sql
