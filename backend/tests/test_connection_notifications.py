"""Tests for connection unread badge (spec 016, SCRUM-128).

Acceptance scenarios covered:
  SC-001  GET /connections/unread returns correct count for mentor / 0 for others.
  SC-002  Count drops to 0 after mentor fetches the pending list.
  spec 016 US-1 scenario 1–5.
"""

import pytest
from helpers import login

from mentora.core.db import db


@pytest.fixture(autouse=True)
def clean_connections(client):
    """Delete all connections at the start of each notification test.

    Depends on `client` explicitly so pytest sets up the seeded database first,
    then we clear it. Without this dependency, pytest may run clean_connections
    before the conftest seed, leaving an accepted row that makes _ask() return
    'accepted' instead of creating a new 'pending' request.
    """
    with db() as conn:
        conn.execute("DELETE FROM connections")


def _ask(client, mentor_id="mentor-hao", message="help", course="CS101"):
    return client.post(
        "/api/connections",
        json={"mentor_id": mentor_id, "message": message, "course": course},
    )


def _unread(client):
    r = client.get("/api/connections/unread")
    assert r.status_code == 200
    return r.json()["unread"]


# ---------------------------------------------------------------------------
# T-01 (baseline): mentor with no requests → 0
# ---------------------------------------------------------------------------


def test_unread_zero_when_no_requests(client):
    login(client, "mentor-hao")
    assert _unread(client) == 0


# ---------------------------------------------------------------------------
# SC-001: unread increases when a learner asks
# ---------------------------------------------------------------------------


def test_unread_increases_on_new_request(client):
    login(client, "learner-tri")
    r = _ask(client)
    assert r.status_code in (200, 201), r.text
    assert r.json()["status"] == "pending"

    # verify the row is in the DB and unviewed
    with db() as conn:
        row = conn.execute(
            "SELECT status, viewed_by_mentor_at FROM connections WHERE mentor_id = 'mentor-hao' AND status = 'pending'"
        ).fetchone()
    assert row is not None, "pending connection row not found in DB"
    assert row["viewed_by_mentor_at"] is None

    login(client, "mentor-hao")
    assert _unread(client) == 1


# ---------------------------------------------------------------------------
# SC-002: listing connections clears the badge
# ---------------------------------------------------------------------------


def test_listing_connections_clears_badge(client):
    login(client, "learner-tri")
    _ask(client)

    login(client, "mentor-hao")
    assert _unread(client) == 1

    client.get("/api/connections")  # mentor opens Network
    assert _unread(client) == 0


# ---------------------------------------------------------------------------
# US-1 scenario 3: accepting a request clears it from unread
# (badge counts only pending+unviewed; accepted rows are not pending)
# ---------------------------------------------------------------------------


def test_accepting_clears_unread(client):
    login(client, "learner-tri")
    r = _ask(client)
    cid = r.json()["id"]

    login(client, "mentor-hao")
    assert _unread(client) == 1

    client.post(f"/api/connections/{cid}/accept")
    # accepted rows are no longer pending → not counted
    assert _unread(client) == 0


# ---------------------------------------------------------------------------
# US-1 scenario 4: learner withdraws before mentor views → count drops
# ---------------------------------------------------------------------------


def test_withdraw_before_view_drops_count(client):
    login(client, "learner-tri")
    r = _ask(client)
    cid = r.json()["id"]

    login(client, "mentor-hao")
    assert _unread(client) == 1

    login(client, "learner-tri")
    client.delete(f"/api/connections/{cid}")

    login(client, "mentor-hao")
    assert _unread(client) == 0


# ---------------------------------------------------------------------------
# US-1 scenario 5: learner and admin always get 0
# ---------------------------------------------------------------------------


def test_unread_zero_for_non_mentor(client):
    login(client, "learner-tri")
    assert _unread(client) == 0

    login(client, "admin-demo")
    assert _unread(client) == 0


# ---------------------------------------------------------------------------
# Authentication required
# ---------------------------------------------------------------------------


def test_unread_requires_auth(client):
    assert client.get("/api/connections/unread").status_code == 401
