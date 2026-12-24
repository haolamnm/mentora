"""Account suspension (UC-16, specs/015-account-suspension)."""

from concurrent.futures import ThreadPoolExecutor

import pytest
from fastapi.testclient import TestClient
from helpers import book, first_slot, login

from mentora import main
from mentora.core.db import act_as, db


@pytest.fixture()
def admin(client):
    with TestClient(main.app) as other:
        login(other, "admin-demo")
        yield other


def change(admin, account, action="suspend", reason="Repeated abuse in the feed."):
    return admin.post(
        f"/api/admin/accounts/{account}/status",
        json={"action": action, "reason": reason},
    )


def rows(query, params=()):
    with db() as conn:
        return conn.execute(query, params).fetchall()


def test_suspension_blocks_open_sessions_and_new_sign_ins(client, admin):
    login(client)
    assert change(admin, "learner-tri").json()["status"] == "suspended"
    for response in (
        client.get("/api/me"),
        client.get("/api/bookings"),
        client.post("/api/demo/login", json={"user_id": "learner-tri"}),
    ):
        assert response.status_code == 403
        assert response.json()["detail"]["code"] == "suspended"

    assert (
        change(admin, "learner-tri", "restore", "Appeal accepted.").status_code == 200
    )
    assert client.get("/api/me").json()["status"] == "active"


def test_suspension_cancels_future_sessions_and_holds(client, admin):
    login(client)
    slot, booking = book(client)
    held = first_slot(client)
    client.post(f"/api/slots/{held}/hold")
    assert change(admin, "learner-tri").json()["cancelled_bookings"] == 1
    assert rows("SELECT status FROM bookings WHERE id=%s", (booking,)) == [
        {"status": "cancelled"}
    ]
    assert rows("SELECT held_by FROM slots WHERE id=%s", (held,)) == [{"held_by": None}]
    login(client, "learner-minh")
    assert client.post(f"/api/slots/{slot}/hold").status_code == 200


def test_suspended_mentor_disappears(client, admin):
    login(client, "mentor-hao")
    client.post("/api/posts", json={"kind": "tip", "body": "Draw it", "tags": []})
    login(client)
    slot = first_slot(client)
    client.post(f"/api/slots/{slot}/hold")
    change(admin, "mentor-hao")
    ids = [m["user_id"] for m in client.get("/api/mentors").json()["items"]]
    assert "mentor-hao" not in ids
    assert client.get("/api/mentors/mentor-hao").status_code == 404
    assert client.get("/api/slots").json() == []
    assert client.get("/api/feed").json()["items"] == []
    assert client.post(f"/api/slots/{slot}/hold").status_code == 404
    confirm = {"slot_id": slot, "topic": "AVL trees"}
    assert client.post("/api/bookings", json=confirm).status_code == 404
    login(client, "learner-minh")
    asked = client.post("/api/connections", json={"mentor_id": "mentor-hao"})
    assert asked.status_code == 404


def test_only_administrators_review_accounts(client, admin):
    for user in ("learner-tri", "mentor-hao"):
        login(client, user)
        assert client.get("/api/admin/accounts").status_code == 403
        assert change(client, "learner-minh").status_code == 403
    assert change(admin, "admin-demo").json()["detail"]["code"] == "admin_protected"
    assert change(admin, "nobody").status_code == 404
    assert change(admin, "learner-tri", reason="no").status_code == 422
    assert change(admin, "learner-tri", "delete").status_code == 422
    assert rows("SELECT 1 FROM account_actions") == []


def test_repeat_is_a_conflict_and_every_change_is_audited(client, admin):
    assert change(admin, "learner-tri", "restore").status_code == 409
    assert change(admin, "learner-tri").status_code == 200
    assert change(admin, "learner-tri").status_code == 409
    assert (
        change(admin, "learner-tri", "restore", "Appeal accepted.").status_code == 200
    )
    audit = rows("SELECT action,decided_by FROM account_actions ORDER BY decided_at")
    assert [(a["action"], a["decided_by"]) for a in audit] == [
        ("suspend", "admin-demo"),
        ("restore", "admin-demo"),
    ]
    with db() as conn:  # RLS: the audit is for administrators only
        act_as(conn, "learner-tri")
        assert conn.execute("SELECT 1 FROM account_actions").fetchall() == []


def test_accounts_are_searchable_by_name_email_and_status(client, admin):
    change(admin, "learner-tri", reason="Spam posts.")
    found = admin.get("/api/admin/accounts", params={"status": "suspended"}).json()
    assert [(a["id"], a["last_reason"]) for a in found["items"]] == [
        ("learner-tri", "Spam posts.")
    ]
    everyone = admin.get("/api/admin/accounts").json()["items"]
    name = next(a["name"] for a in everyone if a["id"] == "mentor-hao")
    found = admin.get("/api/admin/accounts", params={"q": name.upper()}).json()
    assert [a["id"] for a in found["items"]] == ["mentor-hao"]
    # "%" is text, not a pattern that matches everyone.
    assert admin.get("/api/admin/accounts", params={"q": "%"}).json()["total"] == 0


def test_confirming_while_the_mentor_is_suspended_leaves_no_session(client, admin):
    for _ in range(5):
        login(client)
        slot = first_slot(client)
        client.post(f"/api/slots/{slot}/hold")
        body = {"slot_id": slot, "topic": "AVL trees"}
        with ThreadPoolExecutor(2) as pool:
            booked = pool.submit(client.post, "/api/bookings", json=body)
            suspended = pool.submit(change, admin, "mentor-hao")
        assert booked.result().status_code in (201, 404, 409)
        assert suspended.result().status_code == 200
        assert rows("SELECT 1 FROM bookings WHERE status='confirmed'") == []
        change(admin, "mentor-hao", "restore", "Next round.")
