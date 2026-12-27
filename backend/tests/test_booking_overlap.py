"""A learner cannot be in two sessions at once, and open times stay within a year."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from helpers import login

from mentora import main
from mentora.core.db import db

START = (datetime.now(timezone.utc) + timedelta(days=20)).replace(
    minute=0, second=0, microsecond=0
)


@pytest.fixture()
def two_mentors(client):
    """Same hour with two mentors, and the hour right after with the second one."""
    with db() as conn:
        conn.execute(
            "INSERT INTO users(id,name,role,onboarded_at) VALUES ('mentor-two','Two','mentor',now())"
        )
        conn.execute(
            """INSERT INTO connections(learner_id,mentor_id,status,responded_at)
            VALUES ('learner-tri','mentor-two','accepted',now())"""
        )
        for slot, mentor, hour in (
            ("same-a", "mentor-hao", 0),
            ("same-b", "mentor-two", 0),
            ("next-b", "mentor-two", 1),
        ):
            begins = START + timedelta(hours=hour)
            conn.execute(
                "INSERT INTO slots(id,mentor_id,starts_at,ends_at) VALUES (%s,%s,%s,%s)",
                (slot, mentor, begins, begins + timedelta(hours=1)),
            )
    login(client)
    return client


def hold(client, slot):
    return client.post(f"/api/slots/{slot}/hold")


def confirm(client, slot):
    return client.post("/api/bookings", json={"slot_id": slot, "topic": "AVL trees"})


def test_a_second_session_at_the_same_time_is_refused(two_mentors):
    client = two_mentors
    assert hold(client, "same-a").status_code == 200
    first = confirm(client, "same-a")
    assert first.status_code == 201
    refused = hold(client, "same-b")
    assert refused.status_code == 409
    assert "already have a session at this time" in refused.json()["detail"]
    # Touching sessions are fine, and cancelling frees the time.
    assert hold(client, "next-b").status_code == 200
    assert client.post(f"/api/bookings/{first.json()['id']}/cancel").status_code == 200
    assert hold(client, "same-b").status_code == 200
    assert confirm(client, "same-b").status_code == 201


def test_a_session_that_was_ended_early_frees_its_time(two_mentors):
    client = two_mentors
    hold(client, "same-a")
    booking = confirm(client, "same-a").json()
    with db() as conn:
        conn.execute(
            "UPDATE workspaces SET completed_at=now() WHERE booking_id=%s",
            (booking["id"],),
        )
    assert hold(client, "same-b").status_code == 200


def test_two_confirmations_at_once_store_one_session(two_mentors):
    client = two_mentors
    assert hold(client, "same-a").status_code == hold(client, "same-b").status_code
    others = [TestClient(main.app, cookies=client.cookies) for _ in range(2)]
    with ThreadPoolExecutor(2) as pool:
        codes = list(
            pool.map(
                lambda pair: confirm(*pair).status_code,
                zip(others, ("same-a", "same-b"), strict=True),
            )
        )
    assert sorted(codes) == [201, 409]


def test_open_times_are_within_a_year(client):
    login(client, "mentor-hao")
    for starts_at in (
        "9999-12-31T23:30:00Z",
        (datetime.now(timezone.utc) + timedelta(days=366)).isoformat(),
    ):
        response = client.post(
            "/api/slots", json={"starts_at": starts_at, "duration_minutes": 120}
        )
        assert response.status_code == 422, response.text
