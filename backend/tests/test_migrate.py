"""Startup migrations must be safe when several instances boot at once (serverless cold starts)."""

from concurrent.futures import ThreadPoolExecutor

import psycopg
import pytest
from helpers import book, login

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


def test_workspace_history_and_rate_limit_queries_can_use_indexes(client):
    with db() as conn:
        conn.execute("SET LOCAL enable_seqscan = off")
        history = conn.execute(
            "EXPLAIN SELECT version FROM workspace_versions WHERE author_id=%s",
            ("learner-tri",),
        ).fetchall()
        rate_limit = conn.execute(
            """EXPLAIN SELECT created_at FROM revision_requests
            WHERE workspace_id=%s AND created_at > now() - interval '1 hour'
            ORDER BY created_at DESC""",
            ("workspace",),
        ).fetchall()
        courses = conn.execute(
            "EXPLAIN SELECT user_id FROM mentor_profiles WHERE courses @> ARRAY['cs162']::text[]"
        ).fetchall()
        subjects = conn.execute(
            "EXPLAIN SELECT user_id FROM mentor_profiles WHERE subjects @> ARRAY['math']::text[]"
        ).fetchall()
    assert "workspace_versions_author_idx" in " ".join(
        row["QUERY PLAN"] for row in history
    )
    assert "revision_requests_workspace_created_idx" in " ".join(
        row["QUERY PLAN"] for row in rate_limit
    )
    assert "mentor_profiles_courses_gin" in " ".join(
        row["QUERY PLAN"] for row in courses
    )
    assert "mentor_profiles_subjects_gin" in " ".join(
        row["QUERY PLAN"] for row in subjects
    )


def test_rerunning_additive_migrations_preserves_pa3_booking_and_notes(client):
    login(client)
    _, booking_id = book(client)
    opened = client.post(f"/api/bookings/{booking_id}/workspace")
    workspace_id = opened.json()["id"]
    saved = client.put(
        f"/api/workspaces/{workspace_id}/notes",
        json={"expected_version": 0, "notes": "Preserve this PA4 note."},
    )
    assert saved.status_code == 200

    migrate()

    with db() as conn:
        booking = conn.execute(
            "SELECT status FROM bookings WHERE id=%s", (booking_id,)
        ).fetchone()
        note = conn.execute(
            "SELECT notes FROM workspace_versions WHERE workspace_id=%s AND version=1",
            (workspace_id,),
        ).fetchone()
    assert booking["status"] == "confirmed"
    assert note["notes"] == "Preserve this PA4 note."
    assert (
        client.get(f"/api/workspaces/{workspace_id}").json()["notes"] == note["notes"]
    )


def test_broken_cross_group_foreign_keys_are_rejected(client):
    with pytest.raises(psycopg.errors.ForeignKeyViolation):
        with db() as conn:
            conn.execute(
                "INSERT INTO workspaces(id,booking_id) VALUES ('dangling','missing-booking')"
            )

    with pytest.raises(psycopg.errors.ForeignKeyViolation):
        with db() as conn:
            conn.execute(
                """INSERT INTO resources(mentor_id,course_code,title,filename,
                content_type,size_bytes,storage_key)
                VALUES ('mentor-hao','missing-course','Title','file.pdf',
                        'application/pdf',10,'dangling-object')"""
            )
