"""Rebuilt schema invariants: columns, constraints, RLS and migration order."""

from pathlib import Path

from mentora.core.db import db

MIGRATIONS = Path(__file__).resolve().parents[1] / "migrations"


def column(conn, table, name):
    return conn.execute(
        """SELECT data_type,is_nullable FROM information_schema.columns
        WHERE table_schema='public' AND table_name=%s AND column_name=%s""",
        (table, name),
    ).fetchone()


def test_booking_class_link_is_optional_uuid(client):
    with db() as conn:
        found = column(conn, "bookings", "class_id")
        assert found == {"data_type": "uuid", "is_nullable": "YES"}
        fk = conn.execute(
            """SELECT confrelid::regclass::text AS target
            FROM pg_constraint WHERE conname='bookings_class_id_fkey'"""
        ).fetchone()
        assert fk["target"] == "classes"


def test_legacy_role_column_and_cleanup_migration_are_untouched(client):
    with db() as conn:
        assert column(conn, "users", "role") is not None
    assert not (MIGRATIONS / "007_role_cleanup.sql").exists()


def test_every_public_table_has_row_level_security(client):
    with db() as conn:
        rows = conn.execute(
            """SELECT tablename FROM pg_tables
            WHERE schemaname='public' AND rowsecurity=false ORDER BY tablename"""
        ).fetchall()
    assert [r["tablename"] for r in rows] == []


def test_trimmed_tables_are_gone(client):
    with db() as conn:
        tables = {
            row["tablename"]
            for row in conn.execute(
                "SELECT tablename FROM pg_tables WHERE schemaname='public'"
            ).fetchall()
        }
        function = conn.execute(
            "SELECT 1 FROM pg_proc WHERE proname='claim_mentor_profile'"
        ).fetchone()
    assert not (
        {"auth_identities", "mentor_profile_claims", "class_applications", "resources"}
        & tables
    )
    assert function is None
