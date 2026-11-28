"""Mentor track record is a stored aggregate, never generated sample data."""

from helpers import book, login


def complete(client, booking_id):
    opened = client.post(f"/api/bookings/{booking_id}/workspace")
    assert opened.status_code == 200, opened.text
    workspace_id = opened.json()["id"]
    saved = client.put(
        f"/api/workspaces/{workspace_id}/notes",
        json={"expected_version": 0, "notes": "Stored session notes."},
    )
    assert saved.status_code == 200, saved.text
    assert client.post(f"/api/workspaces/{workspace_id}/complete").status_code == 200


def track_record(client):
    response = client.get("/api/mentors/mentor-hao")
    assert response.status_code == 200, response.text
    return response.json()["track_record"]


def test_empty_track_record_is_zero_not_fabricated(client):
    login(client)
    assert track_record(client) == {
        "sessions_completed": 0,
        "learners_helped": 0,
        "returning_learners": 0,
        "hours_taught": 0,
        "bookings_last_30_days": 0,
    }


def test_track_record_counts_only_completed_stored_sessions(client):
    login(client)
    _, first = book(client)
    complete(client, first)
    assert track_record(client) == {
        "sessions_completed": 1,
        "learners_helped": 1,
        "returning_learners": 0,
        "hours_taught": 1.0,
        "bookings_last_30_days": 1,
    }

    # A second session with the same learner counts as a returning learner.
    _, second = book(client)
    complete(client, second)
    record = track_record(client)
    assert record["sessions_completed"] == 2
    assert record["learners_helped"] == 1
    assert record["returning_learners"] == 1
    assert record["hours_taught"] == 2.0

    # A second learner raises the distinct learner count.
    login(client, "learner-minh")
    _, third = book(client)
    complete(client, third)
    record = track_record(client)
    assert record["sessions_completed"] == 3
    assert record["learners_helped"] == 2
    assert record["returning_learners"] == 1
    assert record["hours_taught"] == 3.0
    assert record["bookings_last_30_days"] == 3


def test_cancelled_and_incomplete_bookings_are_not_completed_sessions(client):
    login(client)
    _, completed = book(client)
    complete(client, completed)

    _, cancelled = book(client)
    assert client.post(f"/api/bookings/{cancelled}/cancel").status_code == 200
    _, incomplete = book(client)

    record = track_record(client)
    assert record["sessions_completed"] == 1
    assert record["learners_helped"] == 1
    assert record["hours_taught"] == 1.0
    # The cancelled row is no longer confirmed; the incomplete one still is.
    assert record["bookings_last_30_days"] == 2
    assert incomplete
