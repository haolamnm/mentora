"""Small API helpers shared by test modules (import with ``from helpers import ...``)."""


def login(client, user="learner-tri"):
    assert client.post("/api/demo/login", json={"user_id": user}).status_code == 200


def first_slot(client):
    return client.get("/api/slots").json()[0]["id"]


def book(client):
    """Hold and confirm the first open slot as the logged-in learner."""
    slot = first_slot(client)
    assert client.post(f"/api/slots/{slot}/hold").status_code == 200
    response = client.post(
        "/api/bookings",
        json={
            "slot_id": slot,
            "topic": "AVL tree rotations",
            "notes": "Explain double rotations.",
        },
    )
    assert response.status_code == 201, response.text
    return slot, response.json()["id"]


def book_available(client):
    """Hold and confirm the next available slot as the logged-in learner."""
    slots = client.get("/api/slots").json()
    slot = next(row["id"] for row in slots if row["state"] == "available")
    assert client.post(f"/api/slots/{slot}/hold").status_code == 200
    response = client.post(
        "/api/bookings",
        json={"slot_id": slot, "topic": "Revision acceptance"},
    )
    assert response.status_code == 201, response.text
    return slot, response.json()["id"]


def completed_workspace(client, notes=None):
    """Create a completed session with one saved note version."""
    login(client)
    _, booking_id = book_available(client)
    opened = client.post(f"/api/bookings/{booking_id}/workspace")
    assert opened.status_code == 200, opened.text
    workspace_id = opened.json()["id"]
    saved = client.put(
        f"/api/workspaces/{workspace_id}/notes",
        json={
            "expected_version": 0,
            "notes": notes
            or (
                "An AVL tree maintains heights. A balance factor is left height "
                "minus right height. Rotations rewire pointers in constant time."
            ),
        },
    )
    assert saved.status_code == 200, saved.text
    completed = client.post(f"/api/workspaces/{workspace_id}/complete")
    assert completed.status_code == 200, completed.text
    return booking_id, workspace_id


def consent_both(client, workspace_id):
    """Record consent for both seeded participants and restore the learner."""
    for user in ("learner-tri", "mentor-hao"):
        login(client, user)
        response = client.put(
            f"/api/workspaces/{workspace_id}/ai-consent", json={"allowed": True}
        )
        assert response.status_code == 200, response.text
    login(client)
