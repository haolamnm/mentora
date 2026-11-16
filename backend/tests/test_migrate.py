"""Startup migrations must be safe when several instances boot at once (serverless cold starts)."""

from concurrent.futures import ThreadPoolExecutor

from helpers import catalog_snapshot

from mentora.core.db import db, migrate


def test_concurrent_migrations_from_a_blank_schema(database):
    with db() as conn:
        conn.execute("DROP SCHEMA public CASCADE")
        conn.execute("CREATE SCHEMA public")

    with ThreadPoolExecutor(max_workers=6) as pool:
        futures = [pool.submit(migrate) for _ in range(6)]
        for future in futures:
            future.result()  # re-raises any error from a racing instance

    with db() as conn:
        tables = {
            row["tablename"]
            for row in conn.execute(
                "SELECT tablename FROM pg_tables WHERE schemaname = 'public'"
            )
        }
    assert {"users", "slots", "bookings"} <= tables


def test_migrations_are_idempotent(client):
    """A second startup leaves the catalogue exactly as it was."""
    with db() as conn:
        before = catalog_snapshot(conn)
    migrate()
    with db() as conn:
        after = catalog_snapshot(conn)
    assert before == after
