"""Real connection lifecycle and booking gate (specs/008-mentor-connections)."""

import pytest
from helpers import book, login, sign_in

from mentora.core.db import db, participant_db


@pytest.fixture(autouse=True)
def no_default_connections(client):
    """Each case starts unconnected; the client fixture seeds a booking pair."""
    with db() as conn:
        conn.execute("DELETE FROM connections")


def ask(client, learner="learner-tri", mentor="mentor-hao", message="AVL rotations"):
    login(client, learner)
    response = client.post(
        "/api/connections",
        json={"mentor_id": mentor, "message": message, "course": "CS162"},
    )
    assert response.status_code == 201, response.text
    return response.json()


def accept(client, connection_id, mentor="mentor-hao"):
    login(client, mentor)
    response = client.post(f"/api/connections/{connection_id}/accept")
    assert response.status_code == 200, response.text
    return response.json()


def connect(client, learner="learner-tri", mentor="mentor-hao"):
    item = ask(client, learner, mentor)
    accept(client, item["id"], mentor)
    login(client, learner)
    return item["id"]


def test_connections_require_a_session(client):
    assert client.get("/api/connections").status_code == 401
    assert (
        client.post("/api/connections", json={"mentor_id": "mentor-hao"}).status_code
        == 401
    )


def test_request_is_idempotent_while_live(client):
    item = ask(client)
    assert item["status"] == "pending"
    assert item["learner"]["id"] == "learner-tri"
    assert item["mentor"]["id"] == "mentor-hao"
    assert item["responded_at"] is None

    again = client.post(
        "/api/connections",
        json={"mentor_id": "mentor-hao", "message": "Changed text", "course": "CS162"},
    )
    assert again.status_code == 200
    assert again.json()["id"] == item["id"]
    assert again.json()["message"] == "AVL rotations"


def test_only_a_learner_can_request_a_published_mentor(client):
    login(client, "mentor-hao")
    # Role is checked before mentor existence: a mentor can never create a request.
    assert (
        client.post("/api/connections", json={"mentor_id": "learner-tri"}).status_code
        == 403
    )
    assert (
        client.post("/api/connections", json={"mentor_id": "missing"}).status_code
        == 403
    )

    login(client)
    assert (
        client.post("/api/connections", json={"mentor_id": "missing"}).status_code
        == 404
    )
    with db() as conn:
        conn.execute(
            "INSERT INTO users(id,name,role,onboarded_at) VALUES ('mentor-hidden','Hidden','mentor',now())"
        )
        conn.execute(
            """INSERT INTO mentor_profiles(user_id,bio,published)
            VALUES ('mentor-hidden','',false)"""
        )
    assert (
        client.post("/api/connections", json={"mentor_id": "mentor-hidden"}).status_code
        == 404
    )


def test_the_named_mentor_accepts_once_and_outsiders_get_404(client):
    item = ask(client)
    login(client, "mentor-hao")
    listed = client.get("/api/connections").json()
    assert [row["id"] for row in listed] == [item["id"]]

    accepted = client.post(f"/api/connections/{item['id']}/accept")
    assert accepted.status_code == 200
    assert accepted.json()["status"] == "accepted"
    assert accepted.json()["responded_at"]
    assert client.post(f"/api/connections/{item['id']}/accept").status_code == 409

    login(client)
    assert client.post(f"/api/connections/{item['id']}/accept").status_code == 404

    with db() as conn:
        conn.execute(
            "INSERT INTO users(id,name,role,onboarded_at) VALUES ('mentor-other','Other','mentor',now())"
        )
    sign_in(client, "mentor-other")
    assert client.post(f"/api/connections/{item['id']}/accept").status_code == 404


def test_decline_then_ask_again_replaces_the_row(client):
    item = ask(client, message="First ask")
    login(client, "mentor-hao")
    assert client.post(f"/api/connections/{item['id']}/decline").status_code == 200
    assert client.post(f"/api/connections/{item['id']}/accept").status_code == 409

    login(client)
    again = client.post(
        "/api/connections",
        json={"mentor_id": "mentor-hao", "message": "Second ask", "course": "CS162"},
    )
    assert again.status_code == 201
    assert again.json()["status"] == "pending"
    assert again.json()["responded_at"] is None
    with db() as conn:
        rows = conn.execute(
            "SELECT id,status FROM connections WHERE learner_id='learner-tri' AND mentor_id='mentor-hao'"
        ).fetchall()
    assert len(rows) == 1 and rows[0]["status"] == "pending"
    assert str(rows[0]["id"]) == again.json()["id"]


def test_list_and_row_level_security_isolate_connections(client):
    item = ask(client)
    login(client, "learner-minh")
    assert client.get("/api/connections").json() == []

    login(client, "mentor-hao")
    assert [row["id"] for row in client.get("/api/connections").json()] == [item["id"]]

    with participant_db({"id": "learner-minh"}) as conn:
        assert conn.execute("SELECT * FROM connections").fetchall() == []


def test_remove_blocks_new_holds_but_keeps_confirmed_bookings(client):
    connection_id = connect(client)
    slot, booking_id = book(client)
    assert client.delete(f"/api/connections/{connection_id}").status_code == 204
    assert client.get("/api/connections").json() == []

    with db() as conn:
        assert (
            conn.execute(
                "SELECT status FROM bookings WHERE id=%s", (booking_id,)
            ).fetchone()["status"]
            == "confirmed"
        )
        open_slot = conn.execute(
            "SELECT id FROM slots WHERE mentor_id='mentor-hao' AND starts_at>now() ORDER BY starts_at LIMIT 1"
        ).fetchone()["id"]
    assert client.post(f"/api/slots/{open_slot}/hold").status_code == 404
    assert (
        client.post(
            "/api/bookings",
            json={"slot_id": open_slot, "topic": "Blocked after removal"},
        ).status_code
        == 404
    )
    assert slot


def test_outsider_cannot_remove_a_connection(client):
    connection_id = connect(client)
    login(client, "learner-minh")
    assert client.delete(f"/api/connections/{connection_id}").status_code == 404
    with db() as conn:
        assert conn.execute(
            "SELECT 1 FROM connections WHERE id=%s", (connection_id,)
        ).fetchone()


def test_gate_hides_slots_and_blocks_hold_and_confirm(client):
    login(client)
    assert client.get("/api/slots").json() == []

    with db() as conn:
        slot = conn.execute(
            "SELECT id FROM slots WHERE mentor_id='mentor-hao' AND starts_at>now() ORDER BY starts_at LIMIT 1"
        ).fetchone()["id"]
    assert client.post(f"/api/slots/{slot}/hold").status_code == 404
    assert (
        client.post(
            "/api/bookings", json={"slot_id": slot, "topic": "Not connected"}
        ).status_code
        == 404
    )
    with db() as conn:
        assert conn.execute("SELECT count(*) AS n FROM bookings").fetchone()["n"] == 0

    connection_id = connect(client)
    assert any(row["id"] == slot for row in client.get("/api/slots").json())
    assert client.post(f"/api/slots/{slot}/hold").status_code == 200
    confirmed = client.post(
        "/api/bookings", json={"slot_id": slot, "topic": "Accepted connection"}
    )
    assert confirmed.status_code == 201, confirmed.text
    assert connection_id
