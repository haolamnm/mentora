"""Executable as-built schema catalogue (spec 005).

The diagram in specs/005-schema-reconciliation/spec.md must match what the
migrations produce. Any drift fails here before it reaches a reader.
"""

import re
from pathlib import Path

import schema_manifest as manifest
from helpers import catalog_snapshot

from mentora.core.db import db

FEATURE = Path(__file__).resolve().parents[2] / "specs" / "005-schema-reconciliation"
SPEC = FEATURE / "spec.md"
DATA_MODEL = FEATURE / "data-model.md"
MIGRATIONS = Path(__file__).resolve().parents[1] / "migrations"


def public_tables(conn):
    return {
        row["tablename"]
        for row in conn.execute(
            "SELECT tablename FROM pg_tables WHERE schemaname='public'"
        ).fetchall()
    }


def mermaid_blocks():
    text = SPEC.read_text(encoding="utf-8")
    return "\n".join(re.findall(r"```mermaid(.*?)```", text, re.S))


def test_public_table_set_matches_manifest(client):
    with db() as conn:
        tables = public_tables(conn)
    assert tables == manifest.EXPECTED_TABLES


def test_key_column_types(client):
    with db() as conn:
        snapshot = catalog_snapshot(conn)
    for (table, column), expected in manifest.KEY_COLUMNS.items():
        assert snapshot["columns"][table][column] == expected, f"{table}.{column}"


def test_every_public_table_has_row_level_security(client):
    with db() as conn:
        snapshot = catalog_snapshot(conn)
    without = [table for table, enabled in snapshot["rls"].items() if not enabled]
    assert without == []


def test_absent_objects_stay_absent(client):
    with db() as conn:
        tables = public_tables(conn)
        columns = {
            (row["table_name"], row["column_name"])
            for row in conn.execute(
                "SELECT table_name,column_name FROM information_schema.columns"
                " WHERE table_schema='public'"
            ).fetchall()
        }
    assert manifest.ABSENT_TABLES & tables == set()
    assert manifest.ABSENT_COLUMNS & columns == set()


def test_diagram_covers_every_public_table(client):
    diagram = mermaid_blocks()
    missing = sorted(
        table
        for table in manifest.EXPECTED_TABLES
        if not re.search(rf"\b{table}\b", diagram)
    )
    assert missing == []


def test_reconciliation_table_names_every_absent_object():
    text = SPEC.read_text(encoding="utf-8")
    missing = sorted(name for name in manifest.ABSENT_TABLES if name not in text)
    assert missing == []


def test_canonical_names_exist_and_old_names_do_not(client):
    with db() as conn:
        tables = public_tables(conn)
    for canonical, legacy in manifest.CANONICAL_NAMES.items():
        assert canonical in tables
        assert not (legacy & tables)


def test_legacy_role_column_and_cleanup_migration(client):
    with db() as conn:
        assert ("users", "role") in {
            (row["table_name"], row["column_name"])
            for row in conn.execute(
                "SELECT table_name,column_name FROM information_schema.columns"
                " WHERE table_schema='public' AND table_name='users'"
            ).fetchall()
        }
    assert not (MIGRATIONS / "007_role_cleanup.sql").exists()


def test_every_entity_has_an_access_note_in_the_data_model(client):
    text = DATA_MODEL.read_text(encoding="utf-8")
    missing = sorted(t for t in manifest.EXPECTED_TABLES if f"`{t}`" not in text)
    assert missing == []


def test_server_only_tables_have_no_runtime_policy(client):
    with db() as conn:
        policies = conn.execute(
            "SELECT tablename,roles,qual FROM pg_policies WHERE schemaname='public'"
        ).fetchall()
    runtime = {
        row["tablename"] for row in policies if "mentora_app" in (row["roles"] or [])
    }
    assert manifest.SERVER_ONLY & runtime == set()


def test_never_public_tables_have_no_unconditional_policy(client):
    with db() as conn:
        policies = conn.execute(
            "SELECT tablename,qual FROM pg_policies WHERE schemaname='public'"
        ).fetchall()
    unconditional = {
        row["tablename"]
        for row in policies
        if row["tablename"] in manifest.NEVER_PUBLIC and (row["qual"] or "") == "true"
    }
    assert unconditional == set()


def test_every_other_table_has_a_runtime_policy(client):
    with db() as conn:
        policies = conn.execute(
            "SELECT tablename,roles FROM pg_policies WHERE schemaname='public'"
        ).fetchall()
    runtime = {
        row["tablename"] for row in policies if "mentora_app" in (row["roles"] or [])
    }
    expected = manifest.EXPECTED_TABLES - manifest.SERVER_ONLY
    assert expected - runtime == set()


def test_mentor_profiles_ordered_view_starts_with_id_name_email(client):
    with db() as conn:
        columns = [
            row["column_name"]
            for row in conn.execute(
                """SELECT column_name FROM information_schema.columns
                WHERE table_schema='public' AND table_name='mentor_profiles_ordered'
                ORDER BY ordinal_position"""
            ).fetchall()
        ]
    assert columns[:3] == ["id", "name", "email"]
