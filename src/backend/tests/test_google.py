"""US5 Google sign-in: ID-token endpoint and Authorization Code + PKCE flow (verification mocked)."""

from __future__ import annotations

from urllib.parse import parse_qs, urlsplit

import pytest

from app.services import google_oauth
from app.services.auth_service import Identity
from tests.conftest import CLIENT_ID, ORIGIN


@pytest.fixture
def fake_google(monkeypatch):
    """Tokens of the form 'good:<email>' verify; anything else is rejected."""
    seen: dict = {}

    def verify(settings, token, *, nonce=None):
        seen["nonce"] = nonce
        if not token.startswith("good:"):
            raise google_oauth.GoogleAuthError("bad token")
        email = token.split(":", 1)[1]
        return Identity(email=email, name="Google User", method="google")

    def exchange(settings, *, code, code_verifier):
        seen["code"], seen["verifier"] = code, code_verifier
        if code == "bad-code":
            raise google_oauth.GoogleAuthError("exchange failed")
        return f"good:{code}@gmail.com"

    monkeypatch.setattr(google_oauth, "verify_id_token", verify)
    monkeypatch.setattr(google_oauth, "exchange_code", exchange)
    return seen


# ------------------------------------------------------------ POST google-login


def test_google_login_invalid_token_400(client, fake_google):
    resp = client.post("/api/auth/google-login", json={"credential": "forged-token-value"})
    assert resp.status_code == 400
    assert resp.json()["code"] == "oauth_failed"
    assert resp.json()["message"] == "Sign-in failed, please try again."
    assert "mentora_session" not in client.cookies


def test_google_login_valid_token_creates_pending_user(client, fake_google):
    resp = client.post("/api/auth/google-login", json={"credential": "good:new@gmail.com"})
    assert resp.status_code == 200
    assert resp.json()["redirect_to"] == "/onboarding"
    assert "mentora_session" in client.cookies


def test_real_verifier_rejects_garbage(client, monkeypatch):
    """The real wrapper maps google-auth failures to 400 (no network: library call patched)."""

    def boom(*a, **k):
        raise ValueError("Wrong number of segments in token")

    monkeypatch.setattr(google_oauth.google_id_token, "verify_oauth2_token", boom)
    resp = client.post("/api/auth/google-login", json={"credential": "not-a-jwt-at-all"})
    assert resp.status_code == 400


def test_real_verifier_rejects_unverified_email(client, monkeypatch):
    captured = {}

    def fake_verify(token, request, audience):
        captured["audience"] = audience
        return {"iss": "https://accounts.google.com", "email": "u@gmail.com", "email_verified": False}

    monkeypatch.setattr(google_oauth.google_id_token, "verify_oauth2_token", fake_verify)
    resp = client.post("/api/auth/google-login", json={"credential": "header.payload.sig"})
    assert resp.status_code == 400
    assert captured["audience"] == CLIENT_ID


def test_real_verifier_accepts_any_domain(client, monkeypatch):
    monkeypatch.setattr(
        google_oauth.google_id_token,
        "verify_oauth2_token",
        lambda t, r, audience: {
            "iss": "accounts.google.com",
            "email": "minhtran2009@yahoo.com",
            "email_verified": True,
            "name": "Minh",
        },
    )
    resp = client.post("/api/auth/google-login", json={"credential": "header.payload.sig"})
    assert resp.status_code == 200
    assert resp.json()["user"]["email"] == "minhtran2009@yahoo.com"


# ------------------------------------------------------------ code + PKCE flow


def _start(client, next_path=None):
    params = {"next": next_path} if next_path else {}
    return client.get("/api/auth/google/start", params=params, follow_redirects=False)


def test_start_redirects_to_google_with_state_pkce_nonce(client):
    resp = _start(client, "/mentee")
    assert resp.status_code == 302
    url = urlsplit(resp.headers["location"])
    assert url.netloc == "accounts.google.com"
    q = parse_qs(url.query)
    assert q["client_id"] == [CLIENT_ID]
    assert q["redirect_uri"] == [f"{ORIGIN}/api/auth/google/callback"]
    assert q["code_challenge_method"] == ["S256"]
    assert q["state"][0] and q["nonce"][0] and q["code_challenge"][0]
    assert q["scope"] == ["openid email profile"]
    cookie = resp.headers["set-cookie"]
    assert cookie.startswith("mentora_oauth=")
    assert "HttpOnly" in cookie and "SameSite=lax" in cookie and "Path=/api/auth/google" in cookie


def test_callback_success_sets_session_and_redirects(client, fake_google):
    start = _start(client, "/mentee")
    q = parse_qs(urlsplit(start.headers["location"]).query)
    resp = client.get(
        "/api/auth/google/callback",
        params={"code": "fresh", "state": q["state"][0]},
        follow_redirects=False,
    )
    assert resp.status_code == 303
    # new user -> onboarding, original deep link preserved
    assert resp.headers["location"] == f"{ORIGIN}/onboarding?next=%2Fmentee"
    assert "mentora_session" in client.cookies
    assert fake_google["nonce"] == q["nonce"][0]
    assert google_oauth.pkce_challenge(fake_google["verifier"]) == q["code_challenge"][0]


def test_callback_state_mismatch_fails(client, fake_google):
    _start(client)
    resp = client.get(
        "/api/auth/google/callback",
        params={"code": "fresh", "state": "attacker-state"},
        follow_redirects=False,
    )
    assert resp.status_code == 303
    assert resp.headers["location"] == f"{ORIGIN}/login?error=oauth_failed"
    assert "mentora_session" not in client.cookies


def test_callback_without_state_cookie_fails(client, fake_google):
    resp = client.get(
        "/api/auth/google/callback", params={"code": "x", "state": "y"}, follow_redirects=False
    )
    assert resp.headers["location"] == f"{ORIGIN}/login?error=oauth_failed"


def test_callback_user_denied_consent(client, fake_google):
    start = _start(client)
    state = parse_qs(urlsplit(start.headers["location"]).query)["state"][0]
    resp = client.get(
        "/api/auth/google/callback",
        params={"error": "access_denied", "state": state},
        follow_redirects=False,
    )
    assert resp.headers["location"] == f"{ORIGIN}/login?error=oauth_failed"


def test_callback_exchange_failure(client, fake_google):
    start = _start(client)
    state = parse_qs(urlsplit(start.headers["location"]).query)["state"][0]
    resp = client.get(
        "/api/auth/google/callback",
        params={"code": "bad-code", "state": state},
        follow_redirects=False,
    )
    assert resp.headers["location"] == f"{ORIGIN}/login?error=oauth_failed"


def test_callback_suspended_user(client, fake_google, make_user):
    make_user("banned@gmail.com", status="suspended")
    start = _start(client)
    state = parse_qs(urlsplit(start.headers["location"]).query)["state"][0]
    resp = client.get(
        "/api/auth/google/callback",
        params={"code": "banned", "state": state},
        follow_redirects=False,
    )
    assert resp.headers["location"] == f"{ORIGIN}/suspended"
    assert "mentora_session" not in client.cookies


def test_start_without_google_config(tmp_path):
    from fastapi.testclient import TestClient

    from app.factory import create_app
    from tests.conftest import make_settings

    app = create_app(make_settings(tmp_path, google_client_id="", google_client_secret=""))
    with TestClient(app) as c:
        resp = c.get("/api/auth/google/start", follow_redirects=False)
        assert resp.headers["location"] == f"{ORIGIN}/login?error=oauth_unavailable"
        assert c.get("/api/auth/config").json()["google_enabled"] is False
