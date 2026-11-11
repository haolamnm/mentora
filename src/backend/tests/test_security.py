"""Cookie flags, logout, CSRF Origin check, safe_next, dev-login gating."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.factory import create_app
from app.security import safe_next
from tests.conftest import ORIGIN, dev_login, make_settings, set_cookie_headers


def _session_cookie(resp) -> str:
    return next(h for h in set_cookie_headers(resp) if h.startswith("mentora_session="))


def test_session_cookie_flags(client):
    cookie = _session_cookie(dev_login(client, "flags@gmail.com"))
    assert "HttpOnly" in cookie
    assert "SameSite=lax" in cookie
    assert "Path=/" in cookie
    assert "Max-Age=3600" in cookie
    assert "Secure" not in cookie  # COOKIE_SECURE=false in tests (http://testserver)


def test_session_cookie_secure_when_enabled(tmp_path):
    app = create_app(make_settings(tmp_path, cookie_secure=True))
    with TestClient(app, base_url="https://testserver", headers={"Origin": ORIGIN}) as c:
        cookie = _session_cookie(dev_login(c, "secure@gmail.com"))
        assert "Secure" in cookie and "HttpOnly" in cookie and "SameSite=lax" in cookie


def test_token_never_in_response_body(client):
    resp = dev_login(client, "body@gmail.com")
    assert client.cookies["mentora_session"] not in resp.text


def test_logout_clears_cookie(client, make_user, audit_actions):
    make_user("bye@gmail.com")
    dev_login(client, "bye@gmail.com")
    assert client.get("/api/auth/me").status_code == 200
    resp = client.post("/api/auth/logout")
    assert resp.status_code == 204
    cookie = _session_cookie(resp)
    assert "Max-Age=0" in cookie and "HttpOnly" in cookie
    assert "mentora_session" not in client.cookies
    assert client.get("/api/auth/me").status_code == 401
    assert audit_actions("bye@gmail.com")[-1] == "auth.logout"


def test_logout_without_session_is_ok(client):
    assert client.post("/api/auth/logout").status_code == 204


@pytest.mark.parametrize(
    "headers",
    [
        {"Origin": "https://evil.example"},
        {"Origin": "null"},
        {"Referer": "https://evil.example/page"},
        {},
    ],
)
def test_csrf_rejects_cross_site_posts(app, headers):
    with TestClient(app) as c:  # no default Origin header
        resp = c.post("/api/auth/dev-login", json={"email": "c@gmail.com", "name": "C"}, headers=headers)
        assert resp.status_code == 403
        assert resp.json()["code"] == "csrf_failed"


def test_csrf_accepts_same_origin_referer(app):
    with TestClient(app) as c:
        resp = c.post(
            "/api/auth/dev-login",
            json={"email": "r@gmail.com", "name": "R"},
            headers={"Referer": f"{ORIGIN}/login?next=/mentee"},
        )
        assert resp.status_code == 200


def test_csrf_does_not_block_get(app):
    with TestClient(app) as c:
        assert c.get("/api/auth/config").status_code == 200


def test_cors_allows_only_frontend_origin(client):
    ok = client.options(
        "/api/auth/me",
        headers={"Origin": ORIGIN, "Access-Control-Request-Method": "GET"},
    )
    assert ok.headers.get("access-control-allow-origin") == ORIGIN
    assert ok.headers.get("access-control-allow-credentials") == "true"
    bad = client.options(
        "/api/auth/me",
        headers={"Origin": "https://evil.example", "Access-Control-Request-Method": "GET"},
    )
    assert bad.headers.get("access-control-allow-origin") is None


@pytest.mark.parametrize(
    ("value", "role", "expected"),
    [
        ("/mentee", "mentee", "/mentee"),
        ("/mentee/x?y=1", "mentee", "/mentee/x?y=1"),
        ("/admin", "mentee", None),
        ("/mentor/x", "mentee", None),
        ("/mentorship-tips", "mentee", "/mentorship-tips"),
        ("//evil.example", None, None),
        ("https://evil.example", None, None),
        ("/\\evil.example", None, None),
        ("/api/auth/logout", None, None),
        ("/login", None, None),
        ("mentee", None, None),
        ("", None, None),
        (None, None, None),
    ],
)
def test_safe_next(value, role, expected):
    assert safe_next(value, role) == expected


def test_dev_login_disabled_returns_404(tmp_path):
    app = create_app(make_settings(tmp_path, auth_dev_login_enabled=False))
    with TestClient(app, headers={"Origin": ORIGIN}) as c:
        resp = dev_login(c, "dev@gmail.com")
        assert resp.status_code == 404
        assert c.get("/api/auth/config").json()["dev_login_enabled"] is False


def test_production_refuses_dev_login(tmp_path):
    with pytest.raises(ValidationError, match="AUTH_DEV_LOGIN_ENABLED"):
        make_settings(
            tmp_path,
            environment="production",
            auth_dev_login_enabled=True,
            cookie_secure=True,
            jwt_secret="x" * 40,
        )


def test_production_requires_strong_secret(tmp_path):
    with pytest.raises(ValidationError, match="JWT_SECRET"):
        make_settings(
            tmp_path, environment="production", auth_dev_login_enabled=False, jwt_secret="short"
        )
