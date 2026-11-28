"""Mentor profile tests: owner editing, public-safe reads and credential status.

Seeded mentor-hao has a profile from ``features.auth.demo``; extra accounts and
credential rows are created directly so the external provider is not involved.
"""

import secrets

from helpers import login

from mentora.core.db import db
from mentora.core.security import SESSION_COOKIE, hash_token

PUBLIC_FIELDS = {
    "user_id",
    "name",
    "bio",
    "courses",
    "subjects",
    "school_level",
    "teaching_scope",
    "out_of_scope",
    "headline",
    "experience",
    "languages",
    "avatar_url",
    "member_since",
    "track_record",
    "available_slots",
    "credential_status",
    "match",
}

PROFILE = {
    "bio": "Second-year CS mentor, AVL rotations and recursion.",
    "courses": ["CS162"],
    "subjects": ["Computer Science"],
    "school_level": "university",
    "published": True,
    "teaching_scope": ["AVL trees", "Recursion"],
    "out_of_scope": ["Exam answers"],
    "headline": "Third-year computer science student",
    "experience": "Passed CS162 and helped classmates review trees.",
    "languages": ["Vietnamese", "English"],
}


def sign_in(client, user_id):
    """Issue a session for a test account that the demo selector does not expose."""
    token = secrets.token_urlsafe(32)
    with db() as conn:
        conn.execute(
            "INSERT INTO sessions(token_hash,user_id,expires_at) VALUES (%s,%s,now()+interval '1 hour')",
            (hash_token(token), user_id),
        )
    client.cookies.clear()
    client.cookies.set(SESSION_COOKIE, token)


def create_user(user_id, role, email=None):
    with db() as conn:
        conn.execute(
            "INSERT INTO users(id,name,role,email,onboarded_at) VALUES (%s,%s,%s,%s,now())",
            (user_id, user_id.title(), role, email),
        )


def save(client, **overrides):
    response = client.put("/api/mentors/me/profile", json={**PROFILE, **overrides})
    assert response.status_code == 200, response.text
    return response.json()


def test_owner_read_returns_unpublished_profile_fields(client):
    login(client, "mentor-hao")
    saved = save(client, published=False, teaching_scope=["Graphs"])
    assert saved["published"] is False
    assert saved["teaching_scope"] == ["Graphs"]
    assert saved["credential_status"] == "unverified"

    # A fresh request proves persistence, not a cached response.
    read = client.get("/api/mentors/me/profile")
    assert read.status_code == 200
    body = read.json()
    assert body["published"] is False
    assert body["teaching_scope"] == ["Graphs"]
    assert body["out_of_scope"] == ["Exam answers"]
    assert body["courses"] == ["cs162"]  # tags are normalized once
    assert body["headline"] == "Third-year computer science student"
    assert body["experience"].startswith("Passed CS162")
    assert body["languages"] == ["Vietnamese", "English"]


def test_owner_read_returns_defaults_before_the_first_save(client):
    create_user("mentor-new", "mentor")
    sign_in(client, "mentor-new")
    body = client.get("/api/mentors/me/profile").json()
    assert body["user_id"] == "mentor-new"
    assert body["published"] is False
    assert body["bio"] == ""
    assert body["headline"] == ""
    assert body["experience"] == ""
    assert body["languages"] == []
    assert body["credential_status"] == "unverified"


def test_only_mentors_have_an_owner_profile(client):
    login(client)  # learner-tri
    assert client.get("/api/mentors/me/profile").status_code == 403
    assert client.put("/api/mentors/me/profile", json=PROFILE).status_code == 403


def test_one_mentor_cannot_edit_another_profile(client):
    create_user("mentor-other", "mentor")
    login(client, "mentor-hao")
    save(client, bio="Hao's own biography")

    sign_in(client, "mentor-other")
    save(client, bio="Other mentor biography")
    # The body cannot carry a target id, and the extra field is rejected outright.
    forged = client.put(
        "/api/mentors/me/profile",
        json={**PROFILE, "user_id": "mentor-hao", "bio": "forged"},
    )
    assert forged.status_code == 422

    login(client, "mentor-hao")
    assert client.get("/api/mentors/me/profile").json()["bio"] == "Hao's own biography"


def test_public_read_is_public_safe_and_published_only(client):
    login(client, "mentor-hao")
    save(client)

    login(client)  # a different learner reads it
    response = client.get("/api/mentors/mentor-hao")
    assert response.status_code == 200
    body = response.json()
    assert set(body) == PUBLIC_FIELDS
    assert "published" not in body  # editorial state stays private
    assert "email" not in body
    assert "evidence" not in body and "decision_reason" not in body
    assert body["teaching_scope"] == ["AVL trees", "Recursion"]
    assert body["headline"] == PROFILE["headline"]
    assert body["languages"] == ["Vietnamese", "English"]
    assert body["match"]["max_points"] == {
        "course": 60,
        "goal": 30,
        "availability": 10,
    }
    assert body["track_record"] == {
        "sessions_completed": 0,
        "learners_helped": 0,
        "returning_learners": 0,
        "hours_taught": 0,
        "bookings_last_30_days": 0,
    }

    login(client, "mentor-hao")
    save(client, published=False)
    login(client)
    assert client.get("/api/mentors/mentor-hao").status_code == 404


def test_public_read_rejects_unknown_and_non_mentor_accounts(client):
    login(client)
    assert client.get("/api/mentors/mentor-missing").status_code == 404
    # A learner has no published mentor profile even if someone guesses the id.
    assert client.get("/api/mentors/learner-tri").status_code == 404


def test_credential_status_reflects_stored_review_records(client):
    # admin-demo is seeded by features.auth.demo; it only acts as the reviewer FK here.
    login(client, "mentor-hao")
    save(client)

    with db() as conn:
        conn.execute(
            """INSERT INTO credentials(id,mentor_id,kind,evidence)
            VALUES (gen_random_uuid(),'mentor-hao','degree','Synthetic degree scan')"""
        )
    login(client)
    assert (
        client.get("/api/mentors/mentor-hao").json()["credential_status"] == "pending"
    )
    discovery = client.get("/api/mentors", params={"course": "CS162"}).json()
    assert discovery["items"][0]["match"]["credential_status"] == "pending"

    with db() as conn:
        conn.execute(
            """UPDATE credentials SET status='approved',reviewed_by='admin-demo',
            reviewed_at=now(),decision_reason='Evidence checked (synthetic test data)'
            WHERE mentor_id='mentor-hao'"""
        )
    assert (
        client.get("/api/mentors/mentor-hao").json()["credential_status"] == "verified"
    )

    with db() as conn:
        conn.execute(
            """INSERT INTO credentials(id,mentor_id,kind,evidence,status,reviewed_by,reviewed_at,decision_reason)
            VALUES (gen_random_uuid(),'mentor-hao','certificate','Synthetic certificate',
            'rejected','admin-demo',now(),'Unreadable evidence')"""
        )
    # One approved credential is enough to be verified; a rejected one never downgrades it.
    assert (
        client.get("/api/mentors/mentor-hao").json()["credential_status"] == "verified"
    )


def test_credential_decisions_require_an_administrator(client):
    # admin-demo is seeded by features.auth.demo; a mentor never decides.
    login(client, "mentor-hao")
    with db() as conn:
        conn.execute(
            """INSERT INTO credentials(id,mentor_id,kind,evidence)
            VALUES (gen_random_uuid(),'mentor-hao','degree','Synthetic degree scan')"""
        )
    # A mentor cannot approve their own credential through the restricted role.
    from mentora.core.db import participant_db

    with participant_db({"id": "mentor-hao"}) as conn:
        changed = conn.execute(
            """UPDATE credentials SET status='approved',reviewed_by='mentor-hao',
            reviewed_at=now(),decision_reason='self approved' WHERE mentor_id='mentor-hao'"""
        ).rowcount
    # RLS filters the row out of the update rather than trusting the client.
    assert changed == 0
    with db() as conn:
        assert (
            conn.execute(
                "SELECT status FROM credentials WHERE mentor_id='mentor-hao'"
            ).fetchone()["status"]
            == "pending"
        )


def test_scope_validation_is_bounded(client):
    login(client, "mentor-hao")
    assert (
        client.put(
            "/api/mentors/me/profile", json={**PROFILE, "teaching_scope": [""]}
        ).status_code
        == 422
    )
    assert (
        client.put(
            "/api/mentors/me/profile", json={**PROFILE, "teaching_scope": ["x" * 201]}
        ).status_code
        == 422
    )
    assert (
        client.put(
            "/api/mentors/me/profile",
            json={**PROFILE, "teaching_scope": ["Graphs"] * 21},
        ).status_code
        == 422
    )
    deduped = save(client, teaching_scope=["Graphs", "Graphs ", "Trees"])
    assert deduped["teaching_scope"] == ["Graphs", "Trees"]


def test_detail_fields_are_bounded(client):
    login(client, "mentor-hao")
    assert (
        client.put(
            "/api/mentors/me/profile", json={**PROFILE, "headline": "x" * 121}
        ).status_code
        == 422
    )
    assert (
        client.put(
            "/api/mentors/me/profile", json={**PROFILE, "experience": "x" * 1001}
        ).status_code
        == 422
    )
    assert (
        client.put(
            "/api/mentors/me/profile", json={**PROFILE, "languages": [""]}
        ).status_code
        == 422
    )
    assert (
        client.put(
            "/api/mentors/me/profile", json={**PROFILE, "languages": ["x" * 61]}
        ).status_code
        == 422
    )
    assert (
        client.put(
            "/api/mentors/me/profile",
            json={**PROFILE, "languages": [f"Language {n}" for n in range(11)]},
        ).status_code
        == 422
    )


def test_an_older_client_omitting_details_preserves_them(client):
    login(client, "mentor-hao")
    save(client)
    legacy = {
        key: PROFILE[key]
        for key in (
            "bio",
            "courses",
            "subjects",
            "school_level",
            "published",
            "teaching_scope",
            "out_of_scope",
        )
    }
    response = client.put("/api/mentors/me/profile", json=legacy)
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["headline"] == PROFILE["headline"]
    assert body["experience"] == PROFILE["experience"]
    assert body["languages"] == PROFILE["languages"]
    # Explicit empty values still clear a field.
    cleared = save(client, headline="", languages=[])
    assert cleared["headline"] == ""
    assert cleared["languages"] == []
