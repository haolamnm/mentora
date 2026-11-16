"""Supabase Auth bridge: pending identity, onboarding, then a normal app user."""

from fastapi.testclient import TestClient

from mentora import main
from mentora.core import security
from mentora.core.db import db

SUPABASE_USER = {
    "id": "8f5d6c1e-3a2b-4c5d-9e8f-0123456789ab",
    "email": "supabase.student@example.test",
    "user_metadata": {"full_name": "Supabase Student"},
}


def test_supabase_user_is_pending_until_onboarding(client, monkeypatch):
    monkeypatch.setattr(security, "supabase_user", lambda token: SUPABASE_USER)
    headers = {"Authorization": "Bearer test-token"}

    me = client.get("/api/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["id"] == SUPABASE_USER["id"]
    assert me.json()["status"] == "pending"

    blocked = client.get("/api/mentors", headers=headers)
    assert blocked.status_code == 403

    onboarded = client.post(
        "/api/auth/onboarding",
        headers=headers,
        json={"role": "learner", "display_name": "Supabase Student"},
    )
    assert onboarded.status_code == 200
    body = onboarded.json()
    assert body["user"]["id"] == SUPABASE_USER["id"]
    assert body["user"]["status"] == "active"

    active = client.get("/api/me", headers=headers)
    assert active.status_code == 200
    assert active.json()["status"] == "active"


def test_invalid_supabase_token_is_rejected(client, monkeypatch):
    from fastapi import HTTPException

    def reject(_token):
        raise HTTPException(401, "invalid_token")

    monkeypatch.setattr(security, "supabase_user", reject)

    response = client.get("/api/me", headers={"Authorization": "Bearer bad"})
    assert response.status_code == 401


def test_supabase_onboarding_is_idempotent(client, monkeypatch):
    monkeypatch.setattr(security, "supabase_user", lambda token: SUPABASE_USER)
    headers = {"Authorization": "Bearer test-token"}

    first = client.post(
        "/api/auth/onboarding",
        headers=headers,
        json={"role": "learner", "display_name": "Supabase Student"},
    )
    assert first.status_code == 200
    second = client.post(
        "/api/auth/onboarding",
        headers=headers,
        json={"role": "mentor", "display_name": "Changed"},
    )
    assert second.status_code == 409
    assert second.json()["detail"]["code"] == "already_onboarded"


def test_supabase_links_an_existing_email_account(client, monkeypatch):
    with db() as conn:
        conn.execute(
            """INSERT INTO users(id,name,role,email,onboarded_at)
            VALUES ('legacy-email-user','Legacy Email','learner','legacy@example.test',now())"""
        )
    identity = {
        "id": "supabase-legacy-sub",
        "email": "legacy@example.test",
        "user_metadata": {"full_name": "Legacy Email"},
    }
    monkeypatch.setattr(security, "supabase_user", lambda token: identity)
    headers = {"Authorization": "Bearer test-token"}

    onboarded = client.post(
        "/api/auth/onboarding",
        headers=headers,
        json={"role": "learner", "display_name": "Legacy Email"},
    )
    assert onboarded.status_code == 200
    assert onboarded.json()["user"]["id"] == "legacy-email-user"

    active = client.get("/api/me", headers=headers)
    assert active.status_code == 200
    assert active.json()["id"] == "legacy-email-user"


def test_legacy_demo_session_still_works(client):
    assert (
        client.post("/api/demo/login", json={"user_id": "learner-tri"}).status_code
        == 200
    )
    assert client.get("/api/me").json()["role"] == "learner"


def test_app_starts_without_supabase_configuration(monkeypatch):
    # The demo/manual path must not require Supabase credentials.
    monkeypatch.setattr(main.settings, "supabase_url", "")
    monkeypatch.setattr(main.settings, "supabase_anon_key", "")
    with TestClient(main.app) as client:
        assert client.get("/api/auth/config").json()["google_enabled"] is False
