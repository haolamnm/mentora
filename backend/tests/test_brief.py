"""FG5-1: learner-owned pre-session brief, tied to a booking, no AI dependency."""

from helpers import book, login

BRIEF = {
    "goal": "Understand AVL double rotations",
    "background": "Comfortable with BSTs",
    "stuck_points": "When to pick left-right vs right-left",
}


def booked(client):
    login(client)
    _, booking_id = book(client)
    return booking_id


def test_learner_saves_and_mentor_reads(client):
    bid = booked(client)
    saved = client.put(f"/api/bookings/{bid}/brief", json=BRIEF)
    assert saved.status_code == 200, saved.text
    assert saved.json()["goal"] == BRIEF["goal"]
    login(client, "mentor-hao")
    seen = client.get(f"/api/bookings/{bid}/brief")
    assert (
        seen.status_code == 200 and seen.json()["stuck_points"] == BRIEF["stuck_points"]
    )


def test_save_is_an_upsert(client):
    bid = booked(client)
    client.put(f"/api/bookings/{bid}/brief", json=BRIEF)
    again = client.put(f"/api/bookings/{bid}/brief", json={**BRIEF, "goal": "Revised"})
    assert again.status_code == 200
    assert client.get(f"/api/bookings/{bid}/brief").json()["goal"] == "Revised"


def test_missing_brief_is_404_and_empty_goal_rejected(client):
    bid = booked(client)
    assert client.get(f"/api/bookings/{bid}/brief").status_code == 404
    assert (
        client.put(f"/api/bookings/{bid}/brief", json={"goal": ""}).status_code == 422
    )


def test_outsiders_get_404(client):
    bid = booked(client)
    client.put(f"/api/bookings/{bid}/brief", json=BRIEF)
    login(client, "learner-minh")
    assert client.get(f"/api/bookings/{bid}/brief").status_code == 404
    assert client.put(f"/api/bookings/{bid}/brief", json=BRIEF).status_code == 404


def test_mentor_cannot_edit(client):
    bid = booked(client)
    login(client, "mentor-hao")
    response = client.put(f"/api/bookings/{bid}/brief", json=BRIEF)
    assert response.status_code == 403


def test_cancelled_booking_rejects_brief(client):
    bid = booked(client)
    assert client.post(f"/api/bookings/{bid}/cancel").status_code == 200
    assert client.put(f"/api/bookings/{bid}/brief", json=BRIEF).status_code == 409


def test_completed_session_rejects_brief_edit(client):
    bid = booked(client)
    assert client.put(f"/api/bookings/{bid}/brief", json=BRIEF).status_code == 200
    wid = client.post(f"/api/bookings/{bid}/workspace").json()["id"]
    assert (
        client.put(
            f"/api/workspaces/{wid}/notes",
            json={"expected_version": 0, "notes": "Final notes"},
        ).status_code
        == 200
    )
    assert client.post(f"/api/workspaces/{wid}/complete").status_code == 200

    res = client.put(
        f"/api/bookings/{bid}/brief", json={**BRIEF, "goal": "After completion"}
    )
    assert res.status_code == 409
    assert res.json()["detail"]["code"] == "workspace_completed"
    assert client.get(f"/api/bookings/{bid}/brief").json()["goal"] == BRIEF["goal"]
