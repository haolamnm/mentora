"""Small API helpers shared by test modules (import with ``from helpers import ...``)."""

import secrets

from mentora.core.db import db
from mentora.core.security import SESSION_COOKIE, hash_token


def login(client, user="learner-tri"):
    assert client.post("/api/demo/login", json={"user_id": user}).status_code == 200


def sign_in(client, user_id):
    """Issue a session for a test account the demo selector does not expose."""
    token = secrets.token_urlsafe(32)
    with db() as conn:
        conn.execute(
            "INSERT INTO sessions(token_hash,user_id,expires_at) VALUES (%s,%s,now()+interval '1 hour')",
            (hash_token(token), user_id),
        )
    client.cookies.clear()
    client.cookies.set(SESSION_COOKIE, token)


def first_slot(client):
    rows = client.get("/api/slots").json()
    return next(row["id"] for row in rows if row["state"] == "available")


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
