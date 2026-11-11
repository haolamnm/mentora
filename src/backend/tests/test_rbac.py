"""US3 role-protected endpoints."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import jwt
import pytest

from app.security import create_session_token
from tests.conftest import dev_login

PROTECTED = ["/api/mentee/dashboard", "/api/mentor/dashboard", "/api/admin/overview", "/api/auth/me"]


@pytest.mark.parametrize("path", PROTECTED)
def test_unauthenticated_gets_401(client, path):
    resp = client.get(path)
    assert resp.status_code == 401
    assert resp.json()["code"] == "not_authenticated"


@pytest.mark.parametrize("path", ["/api/mentor/dashboard", "/api/admin/overview"])
def test_mentee_cannot_reach_other_roles(client, make_user, path):
    make_user("mentee@gmail.com", role="mentee")
    dev_login(client, "mentee@gmail.com")
    resp = client.get(path)
    assert resp.status_code == 403
    assert resp.json()["code"] == "forbidden_role"


def test_mentor_cannot_reach_mentee_or_admin(client, make_user):
    make_user("mentor@gmail.com", role="mentor")
    dev_login(client, "mentor@gmail.com")
    assert client.get("/api/mentor/dashboard").status_code == 200
    assert client.get("/api/mentee/dashboard").status_code == 403
    assert client.get("/api/admin/overview").status_code == 403


def test_admin_overview(client, make_user):
    make_user("admin@example.com", role="admin")
    make_user("m1@gmail.com", role="mentee")
    make_user("s1@gmail.com", role="mentee", status="suspended")
    dev_login(client, "admin@example.com")
    resp = client.get("/api/admin/overview")
    assert resp.status_code == 200
    body = resp.json()
    assert body["users_by_role"]["admin"] == 1
    assert body["users_by_status"]["suspended"] == 1
    assert client.get("/api/mentee/dashboard").status_code == 403


def test_tampered_token_is_401(client, settings, make_user):
    uid = make_user("t@gmail.com", role="admin")
    forged = jwt.encode(
        {"sub": str(uid), "role": "admin", "status": "active", "iss": "mentora-api",
         "iat": datetime.now(UTC), "exp": datetime.now(UTC) + timedelta(hours=1)},
        "not-the-real-secret-but-long-enough-to-pass",
        algorithm="HS256",
    )
    client.cookies.set("mentora_session", forged)
    assert client.get("/api/admin/overview").status_code == 401


def test_expired_token_is_401(client, settings, make_user):
    uid = make_user("exp@gmail.com", role="mentee")
    token = jwt.encode(
        {"sub": str(uid), "role": "mentee", "status": "active", "iss": "mentora-api",
         "iat": datetime.now(UTC) - timedelta(hours=2),
         "exp": datetime.now(UTC) - timedelta(hours=1)},
        settings.jwt_secret,
        algorithm="HS256",
    )
    client.cookies.set("mentora_session", token)
    resp = client.get("/api/mentee/dashboard")
    assert resp.status_code == 401
    assert resp.headers["set-cookie"].startswith("mentora_session=")


def test_role_comes_from_database_not_token_claims(client, settings, make_user):
    """A token claiming admin for a mentee must not grant admin access."""
    uid = make_user("liar@gmail.com", role="mentee")
    token = create_session_token(settings, user_id=uid, role="admin", status="active")
    client.cookies.set("mentora_session", token)
    assert client.get("/api/admin/overview").status_code == 403
