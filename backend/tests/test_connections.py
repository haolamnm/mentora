"""Acceptance tests for mentor connections and the booking gate (spec 008, SCRUM-107)."""

from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from helpers import first_slot, login

from mentora import main
from mentora.core.db import db, participant_db
from mentora.core.security import SESSION_COOKIE, hash_token


@pytest.fixture(autouse=True)
def clean_connections(client):
    """Start every connection test with zero connections in the test DB."""
    with db() as conn:
        conn.execute("DELETE FROM connections")


def _ask(client, mentor_id="mentor-hao", message="AVL tree rotations", course="CS162"):
    return client.post(
        "/api/connections",
        json={"mentor_id": mentor_id, "message": message, "course": course},
    )


def test_authentication_required(client):
    assert client.get("/api/connections").status_code == 401
    assert _ask(client).status_code == 401
    assert (
        client.post(
            "/api/connections/00000000-0000-0000-0000-000000000001/accept"
        ).status_code
        == 401
    )
    assert (
        client.post(
            "/api/connections/00000000-0000-0000-0000-000000000001/decline"
        ).status_code
        == 401
    )
    assert (
        client.delete(
            "/api/connections/00000000-0000-0000-0000-000000000001"
        ).status_code
        == 401
    )


def test_create_idempotent_role_and_validation(client):
    # Mentor and admin cannot request connections.
    for role_user in ("mentor-hao", "admin-demo"):
        login(client, role_user)
        denied = _ask(client)
        assert denied.status_code == 403
        assert denied.json()["detail"]["code"] == "learners_only"

    login(client, "learner-tri")

    # Unknown, non-mentor, and unpublished mentor return 404.
    for bad_mentor in ("missing-mentor", "learner-minh"):
        missing = _ask(client, mentor_id=bad_mentor)
        assert missing.status_code == 404
        assert missing.json()["detail"]["code"] == "mentor_not_found"

    with db() as conn:
        conn.execute(
            "INSERT INTO users(id,name,role,onboarded_at) VALUES ('mentor-draft','Draft Mentor','mentor',now())"
        )
        conn.execute(
            "INSERT INTO mentor_profiles(user_id,bio,published) VALUES ('mentor-draft','Hidden',false)"
        )
    unpublished = _ask(client, mentor_id="mentor-draft")
    assert unpublished.status_code == 404
    assert unpublished.json()["detail"]["code"] == "mentor_not_found"

    # Validation bounds.
    assert _ask(client, message="x" * 501).status_code == 422
    assert _ask(client, course="c" * 101).status_code == 422

    # First create returns 201 and trims whitespace.
    created = _ask(client, message="  AVL help  ", course="  cs162  ")
    assert created.status_code == 201
    data = created.json()
    assert data["status"] == "pending"
    assert data["message"] == "AVL help"
    assert data["course"] == "cs162"
    assert data["learner"]["id"] == "learner-tri"
    assert data["mentor"]["id"] == "mentor-hao"
    assert data["responded_at"] is None

    # Repeat while pending returns 200 with the same id.
    repeat = _ask(client, message="Different text", course="CS101")
    assert repeat.status_code == 200
    assert repeat.json()["id"] == data["id"]

    # Accept, then repeat while accepted also returns 200 with the same id.
    login(client, "mentor-hao")
    accepted = client.post(f"/api/connections/{data['id']}/accept")
    assert accepted.status_code == 200
    assert accepted.json()["status"] == "accepted"
    assert accepted.json()["responded_at"] is not None

    login(client, "learner-tri")
    repeat_accepted = _ask(client)
    assert repeat_accepted.status_code == 200
    assert repeat_accepted.json()["id"] == data["id"]


def test_concurrent_requests_create_one_row(client):
    login(client, "learner-tri")
    with TestClient(main.app) as other:
        other.cookies.update(client.cookies)
        with ThreadPoolExecutor(2) as pool:
            responses = list(pool.map(lambda c: _ask(c), [client, other]))
    assert sorted(r.status_code for r in responses) == [200, 201]
    assert responses[0].json()["id"] == responses[1].json()["id"]
    with db() as conn:
        assert (
            conn.execute(
                "SELECT count(*) AS n FROM connections WHERE learner_id='learner-tri' AND mentor_id='mentor-hao'"
            ).fetchone()["n"]
            == 1
        )


def test_accept_decline_permissions_and_reask_replaces_declined(client):
    login(client, "learner-tri")
    cid = _ask(client).json()["id"]

    # Non-target users (learner, another mentor, admin) and malformed UUIDs get 404.
    assert client.post(f"/api/connections/{cid}/accept").status_code == 404
    assert client.post(f"/api/connections/{cid}/decline").status_code == 404
    assert client.post("/api/connections/not-a-uuid/accept").status_code == 404

    with db() as conn:
        conn.execute(
            "INSERT INTO users(id,name,role,onboarded_at) VALUES ('mentor-other','Other Mentor','mentor',now())"
        )
        token = f"tok-{uuid4().hex}"
        conn.execute(
            "INSERT INTO sessions(token_hash,user_id,expires_at) VALUES (%s,'mentor-other',now()+interval '1 hour')",
            (hash_token(token),),
        )
    with TestClient(main.app) as other_client:
        other_client.cookies.set(SESSION_COOKIE, token)
        res_other = other_client.post(f"/api/connections/{cid}/accept")
        assert res_other.status_code == 404
        assert res_other.json()["detail"]["code"] == "connection_not_found"

    login(client, "admin-demo")
    res_admin = client.post(f"/api/connections/{cid}/accept")
    assert res_admin.status_code == 404
    assert res_admin.json()["detail"]["code"] == "connection_not_found"

    # Named mentor declines; answering a second time returns 409 not_pending.
    login(client, "mentor-hao")
    declined = client.post(f"/api/connections/{cid}/decline")
    assert declined.status_code == 200
    assert declined.json()["status"] == "declined"
    assert declined.json()["responded_at"] is not None

    again_accept = client.post(f"/api/connections/{cid}/accept")
    assert again_accept.status_code == 409
    assert again_accept.json()["detail"]["code"] == "not_pending"

    again_decline = client.post(f"/api/connections/{cid}/decline")
    assert again_decline.status_code == 409
    assert again_decline.json()["detail"]["code"] == "not_pending"

    # Re-asking after a decline replaces the declined row (still 1 row for the pair).
    login(client, "learner-tri")
    reasked = _ask(client, message="Asking again after studying", course="CS162")
    assert reasked.status_code == 201
    new_data = reasked.json()
    assert new_data["id"] != cid
    assert new_data["status"] == "pending"
    assert new_data["responded_at"] is None
    with db() as conn:
        rows = conn.execute(
            "SELECT id::text AS id, status FROM connections WHERE learner_id='learner-tri' AND mentor_id='mentor-hao'"
        ).fetchall()
    assert len(rows) == 1
    assert rows[0]["id"] == new_data["id"] and rows[0]["status"] == "pending"


def test_list_scoping_persistence_and_delete_rules(client):
    login(client, "learner-tri")
    first = _ask(client, message="First need").json()

    login(client, "learner-minh")
    second = _ask(client, message="Second need").json()

    # Learner sees only their own request; persistence survives a new TestClient.
    with TestClient(main.app) as restarted:
        restarted.cookies.update(client.cookies)
        rows = restarted.get("/api/connections").json()
    assert [r["id"] for r in rows] == [second["id"]]

    # Mentor sees both, newest first.
    login(client, "mentor-hao")
    mentor_rows = client.get("/api/connections").json()
    assert [r["id"] for r in mentor_rows] == [second["id"], first["id"]]

    # Admin gets an empty list without 403.
    login(client, "admin-demo")
    assert client.get("/api/connections").json() == []

    # Mentor cannot delete a pending request; learner can withdraw it.
    login(client, "mentor-hao")
    assert client.delete(f"/api/connections/{first['id']}").status_code == 404

    login(client, "learner-minh")
    assert client.delete(f"/api/connections/{first['id']}").status_code == 404
    login(client, "learner-tri")
    assert client.delete(f"/api/connections/{first['id']}").status_code == 204
    assert client.get("/api/connections").json() == []

    # Mentor accepts second, then removes it.
    login(client, "mentor-hao")
    assert client.post(f"/api/connections/{second['id']}/accept").status_code == 200
    assert client.delete(f"/api/connections/{second['id']}").status_code == 204
    assert client.delete(f"/api/connections/{second['id']}").status_code == 404


def test_booking_gate_enforcement_and_rls(client):
    with db() as conn:
        slot_id = conn.execute(
            "SELECT id FROM slots WHERE mentor_id='mentor-hao' ORDER BY starts_at LIMIT 1"
        ).fetchone()["id"]

    # Mentor and admin still see slots; unconnected learner sees none and gets 404.
    login(client, "mentor-hao")
    assert len(client.get("/api/slots").json()) >= 1
    login(client, "admin-demo")
    assert len(client.get("/api/slots").json()) >= 1

    login(client, "learner-tri")
    assert client.get("/api/slots").json() == []
    assert client.post(f"/api/slots/{slot_id}/hold").status_code == 404
    assert (
        client.post(
            "/api/bookings", json={"slot_id": slot_id, "topic": "Bypass gate"}
        ).status_code
        == 404
    )

    # Pending connection keeps slots hidden and hold/confirm blocked.
    cid = _ask(client).json()["id"]
    assert client.get("/api/slots").json() == []
    assert client.post(f"/api/slots/{slot_id}/hold").status_code == 404

    # Declined connection also keeps slots hidden and hold/confirm blocked.
    login(client, "mentor-hao")
    assert client.post(f"/api/connections/{cid}/decline").status_code == 200
    login(client, "learner-tri")
    assert client.get("/api/slots").json() == []
    assert client.post(f"/api/slots/{slot_id}/hold").status_code == 404

    # Re-ask and accept -> learner sees slots, can hold, and confirm.
    cid = _ask(client).json()["id"]
    login(client, "mentor-hao")
    assert client.post(f"/api/connections/{cid}/accept").status_code == 200

    # Direct RLS check under participant_db.
    with participant_db({"id": "learner-minh"}) as conn:
        assert conn.execute("SELECT * FROM connections").fetchall() == []
        assert (
            conn.execute("SELECT connection_party_name('learner-tri') AS n").fetchone()[
                "n"
            ]
            is None
        )
    with participant_db({"id": "learner-tri"}) as conn:
        assert len(conn.execute("SELECT * FROM connections").fetchall()) == 1
        assert (
            conn.execute("SELECT connection_party_name('mentor-hao') AS n").fetchone()[
                "n"
            ]
            == "Hao Lam (demo)"
        )
    with participant_db({"id": "mentor-hao"}) as conn:
        assert len(conn.execute("SELECT * FROM connections").fetchall()) == 1
        assert (
            conn.execute("SELECT connection_party_name('learner-tri') AS n").fetchone()[
                "n"
            ]
            == "Anh Tri (demo)"
        )

    login(client, "learner-tri")
    slots = client.get("/api/slots").json()
    assert len(slots) >= 2
    held_slot = first_slot(client)
    assert client.post(f"/api/slots/{held_slot}/hold").status_code == 200

    # If the connection is removed while holding, GET /slots still shows held_by_you,
    # but POST /bookings rejects with 404.
    login(client, "mentor-hao")
    assert client.delete(f"/api/connections/{cid}").status_code == 204
    login(client, "learner-tri")
    visible_while_held = client.get("/api/slots").json()
    assert [s["id"] for s in visible_while_held] == [held_slot]
    assert visible_while_held[0]["state"] == "held_by_you"
    assert (
        client.post(
            "/api/bookings", json={"slot_id": held_slot, "topic": "After removal"}
        ).status_code
        == 404
    )

    # Re-connect, confirm a booking, then remove connection: confirmed booking stays.
    cid = _ask(client).json()["id"]
    login(client, "mentor-hao")
    assert client.post(f"/api/connections/{cid}/accept").status_code == 200
    login(client, "learner-tri")
    assert client.post(f"/api/slots/{held_slot}/hold").status_code == 200
    confirmed = client.post(
        "/api/bookings", json={"slot_id": held_slot, "topic": "Confirmed session"}
    )
    assert confirmed.status_code == 201
    booking_id = confirmed.json()["id"]

    login(client, "mentor-hao")
    assert client.delete(f"/api/connections/{cid}").status_code == 204

    login(client, "learner-tri")
    assert client.get("/api/slots").json() == []
    assert client.post(f"/api/slots/{held_slot}/hold").status_code == 404
    bookings = client.get("/api/bookings").json()
    assert any(b["id"] == booking_id and b["status"] == "confirmed" for b in bookings)
