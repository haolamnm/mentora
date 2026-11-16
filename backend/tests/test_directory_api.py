"""Public directory projections and private class details (US2)."""

import secrets

import pytest
from helpers import login

from mentora.core.db import db
from mentora.core.security import SESSION_COOKIE, hash_token

PUBLIC_FORBIDDEN = {
    "address",
    "source",
    "source_id",
    "source_url",
    "requirements",
    "schedule",
}


@pytest.fixture()
def directory(client):
    with db() as conn:
        conn.execute("DELETE FROM classes WHERE source_id IN (1,2,3)")
        conn.execute("DELETE FROM mentor_profiles WHERE user_id LIKE 'ext-%'")
        subject = conn.execute("SELECT id FROM subjects WHERE name='Toán'").fetchone()[
            "id"
        ]
        other = conn.execute("SELECT id FROM subjects WHERE name='Lý'").fetchone()["id"]
        level = conn.execute(
            "SELECT id FROM teaching_levels WHERE name='Lớp 11'"
        ).fetchone()["id"]
        area = conn.execute("SELECT id FROM areas WHERE name='Quận 3'").fetchone()["id"]
        for source_id, status, requester in (
            (1, "open", "learner-minh"),
            (2, "assigned", "learner-minh"),
            (3, "open", None),
        ):
            class_id = conn.execute(
                """INSERT INTO classes
                (source_id,status,requester_id,area_id,
                 sessions_per_week,schedule_summary,
                 address,schedule,requirements)
                VALUES (%s,%s,%s,%s,2,'2 buổi/tuần',
                 '12 đường Mẫu, Quận 3','T2,4','Sinh Viên Nữ')
                RETURNING id""",
                (source_id, status, requester, area),
            ).fetchone()["id"]
            conn.execute(
                "INSERT INTO class_subjects(class_id,subject_id) VALUES (%s,%s)",
                (class_id, subject),
            )
            conn.execute(
                "INSERT INTO class_levels(class_id,level_id) VALUES (%s,%s)",
                (class_id, level),
            )
        for name, publication, review in (
            ("Gia Sư Công Khai", "published", "approved"),
            ("Gia Sư Ẩn", "hidden", "approved"),
            ("Gia Sư Chờ Duyệt", "draft", "pending"),
        ):
            conn.execute(
                """INSERT INTO mentor_profiles
                (user_id,public_name,publication_state,review_state)
                VALUES (NULL,%s,%s,%s)""",
                (name, publication, review),
            )
        conn.execute(
            """INSERT INTO mentor_profile_subjects(profile_id,subject_id)
            SELECT id,%s FROM mentor_profiles WHERE public_name='Gia Sư Công Khai'""",
            (subject,),
        )
        conn.execute(
            """INSERT INTO mentor_profile_subjects(profile_id,subject_id)
            SELECT id,%s FROM mentor_profiles WHERE public_name='Gia Sư Công Khai'""",
            (other,),
        )
    yield
    with db() as conn:
        conn.execute("DELETE FROM classes WHERE source_id IN (1,2,3)")
        conn.execute("DELETE FROM mentor_profiles WHERE user_id LIKE 'ext-%'")


def test_public_classes_are_open_only_and_omit_private_fields(client, directory):
    login(client)
    response = client.get("/api/classes")
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 2
    statuses = {item["status"] for item in body["items"]}
    assert statuses == {"open"}
    for item in body["items"]:
        assert not PUBLIC_FORBIDDEN & set(item)
        assert item["area"] == "Quận 3"
        assert item["subjects"] == ["Toán"]
        assert item["levels"] == ["Lớp 11"]
        assert item["schedule_summary"] == "2 buổi/tuần"


def test_class_filters_and_empty_results(client, directory):
    login(client)
    assert client.get("/api/classes", params={"subject": "toán"}).json()["total"] == 2
    assert client.get("/api/classes", params={"subject": "lý"}).json()["total"] == 0
    empty = client.get("/api/classes", params={"area": "Không Có"}).json()
    assert empty == {"items": [], "total": 0, "limit": 20, "offset": 0}


def test_private_details_are_requester_or_admin_only(client, directory):
    with db() as conn:
        ids = {
            row["source_id"]: row["id"]
            for row in conn.execute(
                "SELECT id,source_id FROM classes WHERE source_id IN (1,2,3)"
            ).fetchall()
        }
    login(client, "learner-minh")
    response = client.get(f"/api/classes/{ids[1]}/private")
    assert response.status_code == 200
    assert response.json()["address"] == "12 đường Mẫu, Quận 3"

    login(client, "learner-tri")
    assert client.get(f"/api/classes/{ids[1]}/private").status_code == 404
    assert client.get(f"/api/classes/{ids[3]}/private").status_code == 404


def test_admin_can_read_private_details(client, directory):
    with db() as conn:
        conn.execute(
            "INSERT INTO users(id,name,role,status) VALUES ('admin-test','Admin',"
            "'admin','active') ON CONFLICT DO NOTHING"
        )
        conn.execute(
            "INSERT INTO user_roles(user_id,role) VALUES ('admin-test','admin')"
            " ON CONFLICT DO NOTHING"
        )
        token = secrets.token_urlsafe(32)
        conn.execute(
            "INSERT INTO sessions VALUES (%s,'admin-test',now()+interval '1 hour')",
            (hash_token(token),),
        )
    client.cookies.set(SESSION_COOKIE, token)
    class_id = client.get("/api/classes").json()["items"][0]["id"]
    response = client.get(f"/api/classes/{class_id}/private")
    assert response.status_code == 200
    assert response.json()["source_url"] == "https://example.test/class"


def test_mentor_discovery_exposes_unclaimed_imports_without_private_fields(
    client, directory
):
    login(client)
    body = client.get("/api/mentors").json()
    imported = [item for item in body["items"] if item["name"].startswith("Gia Sư")]
    assert [item["name"] for item in imported] == ["Gia Sư Công Khai"]
    item = imported[0]
    assert item["user_id"] is None
    assert item["is_imported"] is True
    assert item["is_verified"] is False
    assert "source_url" not in item and "source_id" not in item
    assert item["subjects"] == ["Lý", "Toán"]
