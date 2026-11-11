"""US1 first-time onboarding, US2 returning users, US4 suspended accounts."""

from __future__ import annotations

from tests.conftest import dev_login, set_cookie_headers


def test_first_time_login_onboarding_to_dashboard(client, audit_actions):
    resp = dev_login(client, "Minh.Tran2009@Gmail.com", "Minh Tran")
    assert resp.status_code == 200
    body = resp.json()
    assert body["first_login"] is True
    assert body["redirect_to"] == "/onboarding"
    assert body["user"]["status"] == "pending"
    assert body["user"]["email"] == "minh.tran2009@gmail.com"
    assert "mentora_session" in client.cookies

    me = client.get("/api/auth/me")
    assert me.status_code == 200 and me.json()["status"] == "pending"

    # pending users cannot reach dashboards yet
    blocked = client.get("/api/mentee/dashboard")
    assert blocked.status_code == 403
    assert blocked.json()["code"] == "onboarding_required"

    done = client.post(
        "/api/auth/onboarding", json={"role": "mentee", "school_level": "high_school"}
    )
    assert done.status_code == 200, done.text
    assert done.json()["redirect_to"] == "/mentee"
    assert done.json()["user"]["role"] == "mentee"
    assert done.json()["user"]["status"] == "active"
    assert done.json()["user"]["school_level"] == "high_school"
    assert any("mentora_session=" in h for h in set_cookie_headers(done))  # re-issued

    dash = client.get("/api/mentee/dashboard")
    assert dash.status_code == 200
    assert dash.json()["greeting"] == "Welcome back, Minh Tran!"

    assert audit_actions("minh.tran2009@gmail.com") == [
        "auth.user_created",
        "auth.login",
        "auth.onboarding_completed",
    ]


def test_onboarding_as_mentor_marks_unverified_mentor(client):
    dev_login(client, "linh@hcmus.edu.vn", "Linh")
    resp = client.post(
        "/api/auth/onboarding",
        json={"role": "mentor", "school_level": "university", "display_name": "Linh N."},
    )
    assert resp.status_code == 200
    assert resp.json()["redirect_to"] == "/mentor"
    dash = client.get("/api/mentor/dashboard")
    assert dash.status_code == 200
    assert dash.json()["verified"] is False
    assert dash.json()["greeting"] == "Welcome back, Linh N.!"


def test_onboarding_cannot_pick_admin(client):
    dev_login(client, "sneaky@gmail.com")
    resp = client.post("/api/auth/onboarding", json={"role": "admin", "school_level": "university"})
    assert resp.status_code == 422
    assert resp.json()["code"] == "validation_error"
    assert client.get("/api/auth/me").json()["status"] == "pending"


def test_onboarding_rejects_invalid_school_level(client):
    dev_login(client, "x@gmail.com")
    resp = client.post("/api/auth/onboarding", json={"role": "mentee", "school_level": "phd"})
    assert resp.status_code == 422


def test_onboarding_only_once(client):
    dev_login(client, "once@gmail.com")
    assert client.post(
        "/api/auth/onboarding", json={"role": "mentee", "school_level": "university"}
    ).status_code == 200
    again = client.post("/api/auth/onboarding", json={"role": "mentor", "school_level": "university"})
    assert again.status_code == 409
    assert again.json()["code"] == "already_onboarded"
    assert client.get("/api/auth/me").json()["role"] == "mentee"


def test_onboarding_requires_session(client):
    resp = client.post("/api/auth/onboarding", json={"role": "mentee", "school_level": "university"})
    assert resp.status_code == 401


def test_returning_user_goes_to_dashboard(client, make_user, audit_actions):
    make_user("returning@gmail.com", role="mentor")
    resp = dev_login(client, "RETURNING@gmail.com")
    assert resp.status_code == 200
    assert resp.json()["first_login"] is False
    assert resp.json()["redirect_to"] == "/mentor"
    assert client.get("/api/mentor/dashboard").status_code == 200
    assert audit_actions("returning@gmail.com") == ["auth.login"]


def test_returning_user_honours_safe_next(client, make_user):
    make_user("deep@gmail.com", role="mentee")
    resp = dev_login(client, "deep@gmail.com", next="/mentee/sessions?id=4")
    assert resp.json()["redirect_to"] == "/mentee/sessions?id=4"


def test_returning_user_ignores_foreign_or_unsafe_next(client, make_user):
    make_user("deep2@gmail.com", role="mentee")
    assert dev_login(client, "deep2@gmail.com", next="/admin").json()["redirect_to"] == "/mentee"
    assert dev_login(client, "deep2@gmail.com", next="//evil.example").json()["redirect_to"] == "/mentee"
    assert (
        dev_login(client, "deep2@gmail.com", next="https://evil.example/x").json()["redirect_to"]
        == "/mentee"
    )


def test_first_time_next_carried_through_onboarding(client):
    resp = dev_login(client, "newdeep@gmail.com", next="/mentor/requests")
    assert resp.json()["redirect_to"] == "/onboarding?next=%2Fmentor%2Frequests"
    done = client.post(
        "/api/auth/onboarding",
        json={"role": "mentor", "school_level": "university", "next": "/mentor/requests"},
    )
    assert done.json()["redirect_to"] == "/mentor/requests"


def test_abandoned_onboarding_resumes(client):
    dev_login(client, "abandon@gmail.com")
    client.cookies.clear()
    resp = dev_login(client, "abandon@gmail.com")
    assert resp.json()["redirect_to"] == "/onboarding"
    assert resp.json()["first_login"] is True


def test_suspended_login_denied_with_dispute_url(client, make_user, audit_actions):
    make_user("bad@gmail.com", status="suspended")
    resp = dev_login(client, "bad@gmail.com")
    assert resp.status_code == 403
    assert resp.json() == {
        "code": "account_suspended",
        "message": "Your account is under review.",
        "dispute_url": "mailto:review@mentora.test",
    }
    assert "mentora_session" not in client.cookies
    assert audit_actions("bad@gmail.com") == ["auth.login_denied_suspended"]


def test_suspended_mid_session_blocked_and_cookie_cleared(client, make_user, set_status):
    make_user("later@gmail.com", role="mentee")
    dev_login(client, "later@gmail.com")
    assert client.get("/api/mentee/dashboard").status_code == 200

    set_status("later@gmail.com", "suspended")

    resp = client.get("/api/mentee/dashboard")
    assert resp.status_code == 403
    assert resp.json()["code"] == "account_suspended"
    assert resp.json()["dispute_url"] == "mailto:review@mentora.test"
    cleared = [h for h in set_cookie_headers(resp) if h.startswith("mentora_session=")]
    assert cleared and "Max-Age=0" in cleared[0]

    me = client.get("/api/auth/me")
    assert me.status_code in (401, 403)
