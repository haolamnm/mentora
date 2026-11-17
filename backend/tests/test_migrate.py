"""Startup migrations must be safe when several instances boot at once (serverless cold starts)."""

from concurrent.futures import ThreadPoolExecutor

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


def test_learning_lookup_indexes_exist(client):
    with db() as conn:
        indexes = {
            row["indexname"]
            for row in conn.execute(
                "SELECT indexname FROM pg_indexes WHERE schemaname = 'public'"
            )
        }
    assert {
        "workspace_versions_author_idx",
        "revision_requests_workspace_created_idx",
    } <= indexes
