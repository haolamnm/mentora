"""Shared identity, role, catalogue and import-audit foundation tests (T003)."""

import psycopg
import pytest
from helpers import login

from mentora import main
from mentora.core.db import db
from mentora.features.auth.demo import ACCOUNTS


def fresh_client():
    main.initialize()
    with db() as conn:
        conn.execute("TRUNCATE bookings, slots, sessions CASCADE")
    main.initialize()
    return main.app


@pytest.fixture()
def client():
    from fastapi.testclient import TestClient

    app = fresh_client()
    with TestClient(app) as c:
        yield c


def test_role_backfill_and_membership(client):
    """Demo accounts get a user_roles row and /api/me reports roles as data."""
    login(client, "mentor-hao")
    me = client.get("/api/me").json()
    assert me["roles"] == ["mentor"]
    assert me["role"] == "mentor"
    assert me["status"] == "active"
    with db() as conn:
        rows = conn.execute(
            "SELECT role FROM user_roles WHERE user_id='mentor-hao' ORDER BY role"
        ).fetchall()
    assert [r["role"] for r in rows] == ["mentor"]


def test_initialization_is_idempotent_and_backfills_roles():
    main.initialize()
    main.initialize()
    with db() as conn:
        count = conn.execute(
            "SELECT count(*) AS n FROM user_roles JOIN users ON users.id=user_roles.user_id"
        ).fetchone()["n"]
    assert count >= len(ACCOUNTS)


def test_users_status_check_rejects_invalid_values():
    with pytest.raises(psycopg.errors.CheckViolation):
        with db() as conn:
            conn.execute(
                "INSERT INTO users(id,name,role,status) VALUES ('bad-status','X','learner','ghost')"
            )


def test_subject_and_level_catalogues_enforce_uniqueness_and_categories():
    with db() as conn:
        conn.execute("DELETE FROM subject_aliases WHERE label='Toán Mẫu'")
        conn.execute("DELETE FROM subjects WHERE name='Toán Mẫu'")
        conn.execute("INSERT INTO subjects(name) VALUES ('Toán Mẫu')")
    with pytest.raises(psycopg.errors.UniqueViolation):
        with db() as conn:
            conn.execute("INSERT INTO subjects(name) VALUES ('Toán Mẫu')")
    with pytest.raises(psycopg.errors.CheckViolation):
        with db() as conn:
            conn.execute(
                """INSERT INTO teaching_levels(name,category)
                VALUES ('Cấp Mẫu','satellite')"""
            )


def test_area_names_unique_within_parent_scope():
    with db() as conn:
        conn.execute("DELETE FROM area_aliases WHERE label='Quận Mẫu'")
        conn.execute("DELETE FROM areas WHERE name IN ('Thành Phố Mẫu','Quận Mẫu')")
        city = conn.execute(
            "INSERT INTO areas(name) VALUES ('Thành Phố Mẫu') RETURNING id"
        ).fetchone()["id"]
        conn.execute(
            "INSERT INTO areas(name,parent_id) VALUES ('Quận Mẫu',%s)", (city,)
        )
        with pytest.raises(psycopg.errors.UniqueViolation):
            conn.execute(
                "INSERT INTO areas(name,parent_id) VALUES ('Quận Mẫu',%s)", (city,)
            )


def test_aliases_unique_after_normalization():
    with db() as conn:
        conn.execute("DELETE FROM subjects WHERE name='Môn Mẫu'")
        subject = conn.execute(
            "INSERT INTO subjects(name) VALUES ('Môn Mẫu') RETURNING id"
        ).fetchone()["id"]
        conn.execute(
            """INSERT INTO subject_aliases(subject_id,label,normalized)
            VALUES (%s,'Môn Mẫu Nhất','mon mau nhat')""",
            (subject,),
        )
    with pytest.raises(psycopg.errors.UniqueViolation):
        with db() as conn:
            conn.execute(
                """INSERT INTO subject_aliases(subject_id,label,normalized)
                VALUES ((SELECT id FROM subjects WHERE name='Môn Mẫu'),'môn mẫu nhất','mon mau nhat')"""
            )
    with db() as conn:
        conn.execute("DELETE FROM subjects WHERE name='Môn Mẫu'")


def test_import_batch_states_are_checked():
    with pytest.raises(psycopg.errors.CheckViolation):
        with db() as conn:
            conn.execute(
                """INSERT INTO import_batches(file_checksum,state)
                VALUES ('abc','teleported')"""
            )


def test_mentor_role_from_user_roles_gates_profile_publish(client):
    """Learners cannot publish profiles because authorization reads user_roles."""
    login(client, "learner-tri")
    payload = {
        "bio": "not allowed",
        "courses": [],
        "subjects": [],
        "school_level": "university",
        "published": True,
    }
    assert client.put("/api/mentors/me/profile", json=payload).status_code == 403
