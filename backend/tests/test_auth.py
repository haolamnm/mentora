"""Authentication tests: real identity contract with a deterministic provider fake.

Identity assertions go through HTTP and the database, never through internals.
"""

import urllib.parse

import pytest
from helpers import login

from mentora import main
from mentora.core.config import settings
from mentora.core.db import db
from mentora.core.security import SESSION_COOKIE, hash_token
from mentora.features.auth import provider as identity_provider
from mentora.features.auth.models import PublicUser
from mentora.features.auth.provider import GoogleIdentity, GoogleProvider


class FakeProvider:
    """Deterministic stand-in for Google; only external network is faked."""

    name = "google"
    configured = True

    def __init__(self, identity=None, error=None):
        self.identity = identity
        self.error = error
        self.state = None

    def authorize_url(self, state):
        self.state = state
        return f"https://accounts.google.test/o/oauth2/v2/auth?state={state}"

    def exchange(self, code):
        assert code == "test-code", "the code must come from the provider redirect"
        if self.error:
            raise self.error
        return self.identity


def use_provider(monkeypatch, identity=None, error=None):
    fake = FakeProvider(identity, error)
    monkeypatch.setattr(main.auth, "provider_factory", lambda: fake)
    return fake


def google_identity(**overrides):
    values = {
        "subject": "google-sub-001",
        "email": "new.learner@example.test",
        "email_verified": True,
        "name": "New Learner",
    }
    values.update(overrides)
    return GoogleIdentity(**values)


def start(client):
    response = client.get("/api/auth/google/start", follow_redirects=False)
    assert response.status_code == 302
    return urllib.parse.parse_qs(
        urllib.parse.urlparse(response.headers["location"]).query
    )["state"][0]


def callback(client, state, code="test-code"):
    return client.get(
        "/api/auth/google/callback",
        params={"code": code, "state": state},
        follow_redirects=False,
    )


def location_query(response):
    return urllib.parse.parse_qs(
        urllib.parse.urlparse(response.headers["location"]).query
    )


def onboard(client, ticket, role="learner"):
    return client.post("/api/auth/onboarding", json={"ticket": ticket, "role": role})


def new_ticket(client, monkeypatch, identity):
    use_provider(monkeypatch, identity)
    response = callback(client, start(client))
    assert response.status_code == 302
    return location_query(response)["ticket"][0]


def test_new_google_account_completes_server_owned_onboarding(client, monkeypatch):
    use_provider(monkeypatch, google_identity())
    response = callback(client, start(client))
    assert response.status_code == 302
    assert response.headers["location"].startswith(
        "http://127.0.0.1:3039/onboarding?ticket="
    )
    ticket = location_query(response)["ticket"][0]

    # No account or session exists before the role choice is submitted server-side.
    assert client.get("/api/me").status_code == 401

    created = onboard(client, ticket, "learner")
    assert created.status_code == 201, created.text
    user = PublicUser.model_validate(created.json())
    assert user.role == "learner"
    assert user.email == "new.learner@example.test"
    assert user.onboarded is True
    assert user.id.startswith("u-")

    me = client.get("/api/me")
    assert me.status_code == 200
    assert me.json()["id"] == user.id
    assert me.json()["role"] == "learner"


def test_returning_account_signs_in_without_onboarding(client, monkeypatch):
    use_provider(monkeypatch, google_identity())
    ticket = location_query(callback(client, start(client)))["ticket"][0]
    first = onboard(client, ticket).json()
    client.post("/api/auth/logout")
    assert client.get("/api/me").status_code == 401

    again = callback(client, start(client))
    assert again.status_code == 302
    assert again.headers["location"] == "http://127.0.0.1:3039/learn"
    me = client.get("/api/me")
    assert me.status_code == 200
    assert me.json()["id"] == first["id"]


def test_verified_email_links_a_provisioned_account(client, monkeypatch):
    # Accounts provisioned outside Google (for example a seeded administrator)
    # have no identity yet; a verified email links on first Google sign-in.
    with db() as conn:
        conn.execute(
            """INSERT INTO users(id,name,role,email,onboarded_at)
            VALUES ('u-provisioned','Provisioned Mentor','mentor','new.learner@example.test',now())"""
        )
    use_provider(monkeypatch, google_identity())
    linked = callback(client, start(client))
    assert linked.status_code == 302
    assert linked.headers["location"] == "http://127.0.0.1:3039/learn"
    assert client.get("/api/me").json()["id"] == "u-provisioned"
    assert db_user("u-provisioned")["role"] == "mentor"


def test_second_google_identity_cannot_take_over_an_account(client, monkeypatch):
    use_provider(monkeypatch, google_identity())
    ticket = location_query(callback(client, start(client)))["ticket"][0]
    first = onboard(client, ticket).json()
    client.post("/api/auth/logout")

    # Google recycles the address to a different person: refuse instead of
    # silently signing them into the existing account.
    recycled = google_identity(subject="google-sub-002")
    use_provider(monkeypatch, recycled)
    response = callback(client, start(client))
    assert location_query(response)["error"] == ["account_exists"]
    assert client.get("/api/me").status_code == 401
    assert db_user(first["id"])["email"] == "new.learner@example.test"


def test_unverified_email_cannot_take_over_an_account(client, monkeypatch):
    use_provider(monkeypatch, google_identity())
    ticket = location_query(callback(client, start(client)))["ticket"][0]
    first = onboard(client, ticket).json()
    client.post("/api/auth/logout")

    unverified = google_identity(subject="google-sub-003", email_verified=False)
    use_provider(monkeypatch, unverified)
    response = callback(client, start(client))
    assert "ticket" in location_query(response)  # a new account, never a takeover
    onboarding_ticket = location_query(response)["ticket"][0]
    # The duplicate email is refused rather than merged into the existing account.
    assert onboard(client, onboarding_ticket).status_code == 409
    assert client.get("/api/me").status_code == 401
    assert db_user(first["id"])["email"] == "new.learner@example.test"


def test_forged_role_and_identity_fields_are_rejected(client, monkeypatch):
    ticket = new_ticket(client, monkeypatch, google_identity())

    for body in (
        {"ticket": ticket, "role": "admin"},
        {"ticket": ticket, "role": "learner", "user_id": "mentor-hao"},
        {"ticket": ticket, "role": "learner", "name": "Hao Lam"},
        {"role": "learner"},
    ):
        assert client.post("/api/auth/onboarding", json=body).status_code == 422

    # Rejected bodies must not consume the single-use ticket.
    assert onboard(client, ticket).status_code == 201
    assert client.get("/api/me").json()["role"] == "learner"


def test_onboarding_ticket_is_single_use(client, monkeypatch):
    ticket = new_ticket(client, monkeypatch, google_identity())
    assert onboard(client, ticket).status_code == 201
    client.post("/api/auth/logout")
    second = onboard(client, ticket)
    assert second.status_code == 409
    assert second.json()["detail"]["code"] == "ticket_invalid"
    assert client.get("/api/me").status_code == 401


def test_expired_ticket_is_refused(client, monkeypatch):
    ticket = new_ticket(client, monkeypatch, google_identity())
    with db() as conn:
        conn.execute(
            "UPDATE signup_tickets SET expires_at=now()-interval '1 second' WHERE token_hash=%s",
            (hash_token(ticket),),
        )
    response = onboard(client, ticket)
    assert response.status_code == 409
    assert response.json()["detail"]["code"] == "ticket_invalid"


def test_duplicate_identity_cannot_become_a_second_account(client, monkeypatch):
    identity = google_identity()
    # Two tabs opened before the role choice: two live tickets, one identity.
    first_ticket = new_ticket(client, monkeypatch, identity)
    second_ticket = new_ticket(client, monkeypatch, identity)
    assert onboard(client, first_ticket).status_code == 201
    client.post("/api/auth/logout")

    conflict = onboard(client, second_ticket)
    assert conflict.status_code == 409
    assert conflict.json()["detail"]["code"] == "account_exists"
    assert client.get("/api/me").status_code == 401


def test_state_is_single_use_and_expires(client, monkeypatch):
    use_provider(monkeypatch, google_identity())
    state = start(client)
    assert callback(client, state).status_code == 302
    replay = callback(client, state)
    assert location_query(replay)["error"] == ["invalid_state"]

    use_provider(monkeypatch, google_identity(subject="google-sub-009"))
    expired_state = start(client)
    with db() as conn:
        conn.execute(
            "UPDATE oauth_states SET expires_at=now()-interval '1 second' WHERE token_hash=%s",
            (hash_token(expired_state),),
        )
    stale = callback(client, expired_state)
    assert location_query(stale)["error"] == ["invalid_state"]
    assert client.get("/api/me").status_code == 401


def test_provider_failure_is_reported_without_leaking_details(client, monkeypatch):
    use_provider(
        monkeypatch,
        error=identity_provider.ProviderError("provider_unavailable", 503),
    )
    response = callback(client, start(client))
    assert response.status_code == 302
    assert location_query(response)["error"] == ["provider_unavailable"]
    assert "provider" not in response.text.lower()
    assert client.get("/api/me").status_code == 401


def test_unconfigured_provider_is_explicit(client, monkeypatch):
    monkeypatch.setattr(
        main.auth, "provider_factory", lambda: GoogleProvider("", "", "")
    )
    assert client.get("/api/auth/providers").json() == {"google": False, "demo": True}
    assert (
        client.get("/api/auth/google/start", follow_redirects=False).status_code == 503
    )
    response = callback(client, "any-state")
    assert location_query(response)["error"] == ["provider_not_configured"]


def test_expired_session_is_rejected(client):
    login(client)
    token = client.cookies.get(SESSION_COOKIE)
    with db() as conn:
        conn.execute(
            "UPDATE sessions SET expires_at=now()-interval '1 second' WHERE token_hash=%s",
            (hash_token(token),),
        )
    response = client.get("/api/me")
    assert response.status_code == 401
    assert client.get("/api/slots").status_code == 401


def test_logout_revokes_only_the_current_session(client):
    login(client)
    first = client.cookies.get(SESSION_COOKIE)
    login(client)
    second = client.cookies.get(SESSION_COOKIE)

    assert client.post("/api/auth/logout").status_code == 200
    assert client.get("/api/me").status_code == 401
    client.cookies.set(SESSION_COOKIE, second)
    assert client.get("/api/me").status_code == 401
    client.cookies.set(SESSION_COOKIE, first)
    assert client.get("/api/me").status_code == 200


def test_session_cookie_is_http_only(client):
    login(client)
    cookie = client.post("/api/demo/login", json={"user_id": "learner-tri"})
    assert cookie.status_code == 200
    set_cookie = cookie.headers["set-cookie"].lower()
    assert "httponly" in set_cookie
    assert "samesite=strict" in set_cookie


def test_providers_endpoint_reflects_demo_flag(client):
    assert client.get("/api/auth/providers").status_code == 200
    config = client.get("/api/auth/config")
    assert config.status_code == 200
    assert config.json() == {
        "google_enabled": False,
        "demo_enabled": True,
        "dispute_url": None,
        "supabase_google_enabled": False,
    }
    login(client)
    assert client.get("/api/me").json()["status"] == "active"
    settings.demo_auth = False
    try:
        assert client.get("/api/auth/providers").json()["demo"] is False
        assert client.get("/api/demo/accounts").status_code == 404
        assert client.get("/api/auth/config").json()["demo_enabled"] is False
    finally:
        settings.demo_auth = True


def test_google_provider_rejects_missing_configuration():
    unconfigured = GoogleProvider("", "", "")
    assert unconfigured.configured is False
    with pytest.raises(identity_provider.ProviderError) as error:
        unconfigured.exchange("code")
    assert error.value.status == 503


def test_google_provider_rejects_a_missing_email_verified_claim(monkeypatch):
    provider = GoogleProvider("client", "secret", "https://example.test/callback")
    responses = iter(
        [
            {"access_token": "token"},
            {"sub": "google-1", "email": "student@example.test"},
        ]
    )
    monkeypatch.setattr(provider, "_request", lambda *args, **kwargs: next(responses))

    with pytest.raises(identity_provider.ProviderError) as raised:
        provider.exchange("code")

    assert raised.value.status == 403
    assert raised.value.code == "email_not_verified"


def test_google_authorize_url_carries_state_and_scope():
    provider = GoogleProvider("id.apps.googleusercontent.com", "secret", "http://cb")
    url = urllib.parse.urlparse(provider.authorize_url("state-123"))
    query = urllib.parse.parse_qs(url.query)
    assert url.netloc == "accounts.google.com"
    assert query["state"] == ["state-123"]
    assert query["client_id"] == ["id.apps.googleusercontent.com"]
    assert query["redirect_uri"] == ["http://cb"]
    assert query["response_type"] == ["code"]
    assert "email" in query["scope"][0]


def db_user(user_id):
    with db() as conn:
        return conn.execute("SELECT * FROM users WHERE id=%s", (user_id,)).fetchone()


def test_google_refusal_returns_to_login_with_access_denied(client):
    response = client.get(
        "/api/auth/google/callback",
        params={"error": "access_denied", "state": "anything"},
        follow_redirects=False,
    )
    assert response.status_code == 302
    assert location_query(response)["error"] == ["access_denied"]


def test_onboarding_keeps_the_name_the_person_typed(client, monkeypatch):
    use_provider(monkeypatch, google_identity())
    ticket = location_query(callback(client, start(client)))["ticket"][0]
    created = client.post(
        "/api/auth/onboarding",
        json={"ticket": ticket, "role": "learner", "display_name": "An Pham"},
    )
    assert created.json()["name"] == "An Pham"


def test_a_suspended_google_account_returns_to_login(client, monkeypatch):
    use_provider(monkeypatch, google_identity())
    ticket = location_query(callback(client, start(client)))["ticket"][0]
    onboard(client, ticket)
    with db() as conn:
        conn.execute("UPDATE users SET suspended_at=now() WHERE email IS NOT NULL")
    client.cookies.clear()
    response = callback(client, start(client))
    assert location_query(response)["error"] == ["suspended"]
    assert "set-cookie" not in response.headers
