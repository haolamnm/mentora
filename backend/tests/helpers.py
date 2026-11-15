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
