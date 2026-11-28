"""Workspace version history and the cheap polling contract (S4-15 / SCRUM-67).

Two participants edit the same workspace; the loser of a race must reconcile
rather than overwrite, and a waiting client must be able to ask "did anything
change?" without re-reading notes and whiteboard.
"""

from helpers import book, login

LEARNER_NOTES = "Learner notes: AVL double rotation left-right."
MENTOR_NOTES = "Mentor notes: rotate left then right; recompute heights."


def open_workspace(client):
    login(client)
    _, booking_id = book(client)
    response = client.post(f"/api/bookings/{booking_id}/workspace")
    assert response.status_code == 200, response.text
    return booking_id, response.json()["id"]


def save(client, workspace_id, expected, notes):
    response = client.put(
        f"/api/workspaces/{workspace_id}/notes",
        json={
            "expected_version": expected,
            "notes": notes,
            "whiteboard": {
                "strokes": [
                    {"points": [{"x": 0.1, "y": 0.1}, {"x": 0.4, "y": 0.4}]},
                    {"points": [{"x": 0.6, "y": 0.2}, {"x": 0.9, "y": 0.8}]},
                ]
            },
        },
    )
    assert response.status_code == 200, response.text
    return response.json()


def test_history_lists_saved_versions_newest_first(client):
    _, wid = open_workspace(client)
    assert client.get(f"/api/workspaces/{wid}/versions").json() == {
        "items": [],
        "current_version": 0,
        "total": 0,
    }

    save(client, wid, 0, LEARNER_NOTES)
    login(client, "mentor-hao")
    save(client, wid, 1, MENTOR_NOTES)

    body = client.get(f"/api/workspaces/{wid}/versions").json()
    assert body["current_version"] == 2
    assert body["total"] == 2
    assert [item["version"] for item in body["items"]] == [2, 1]
    assert [item["is_current"] for item in body["items"]] == [True, False]
    assert [item["author_id"] for item in body["items"]] == [
        "mentor-hao",
        "learner-tri",
    ]
    assert body["items"][1]["notes_length"] == len(LEARNER_NOTES)
    assert body["items"][0]["whiteboard_strokes"] == 0
    assert body["items"][0]["whiteboard_elements"] == 2
    # History stays cheap and does not duplicate note bodies.
    assert "notes" not in body["items"][0]
    assert "whiteboard" not in body["items"][0]


def test_polling_reports_another_participant_save(client):
    _, wid = open_workspace(client)
    save(client, wid, 0, LEARNER_NOTES)

    unchanged = client.get(f"/api/workspaces/{wid}/sync", params={"since_version": 1})
    assert unchanged.status_code == 200
    assert unchanged.json()["changed"] is False
    assert unchanged.json()["current_version"] == 1

    login(client, "mentor-hao")
    save(client, wid, 1, MENTOR_NOTES)

    login(client)  # the learner polls again
    changed = client.get(f"/api/workspaces/{wid}/sync", params={"since_version": 1})
    assert changed.json()["changed"] is True
    assert changed.json()["current_version"] == 2
    # The reply stays small: no notes, no whiteboard, no consents.
    assert set(changed.json()) == {
        "since_version",
        "current_version",
        "changed",
        "completed_at",
    }

    settled = client.get(f"/api/workspaces/{wid}/sync", params={"since_version": 2})
    assert settled.json()["changed"] is False


def test_sync_reports_completion_without_a_new_version(client):
    _, wid = open_workspace(client)
    save(client, wid, 0, LEARNER_NOTES)
    assert client.post(f"/api/workspaces/{wid}/complete").json()["completed_at"]

    body = client.get(f"/api/workspaces/{wid}/sync", params={"since_version": 1}).json()
    # Completion is not a version, so it is reported separately instead of lying
    # about `changed` (which would force an endless snapshot refetch).
    assert body["changed"] is False
    assert body["completed_at"] is not None


def test_history_and_sync_are_participants_only(client):
    _, wid = open_workspace(client)
    save(client, wid, 0, LEARNER_NOTES)

    login(client, "learner-minh")  # signed in, but not on this booking
    assert client.get(f"/api/workspaces/{wid}/versions").status_code == 404
    assert client.get(f"/api/workspaces/{wid}/sync").status_code == 404
    assert client.get("/api/workspaces/does-not-exist/versions").status_code == 404


def test_cancelled_booking_closes_history_and_polling(client):
    booking_id, wid = open_workspace(client)
    save(client, wid, 0, LEARNER_NOTES)
    assert client.post(f"/api/bookings/{booking_id}/cancel").status_code == 200
    assert client.get(f"/api/workspaces/{wid}/versions").status_code == 409
    assert client.get(f"/api/workspaces/{wid}/sync").status_code == 409


def test_polling_requires_a_version_cursor(client):
    _, wid = open_workspace(client)
    assert client.get(f"/api/workspaces/{wid}/sync?since_version=-1").status_code == 422
    assert (
        client.get(f"/api/workspaces/{wid}/sync?since_version=abc").status_code == 422
    )
