"""Local-only S4-35/S4-28 tests used by the S4-39 acceptance journey."""

from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient
from helpers import book, login

from mentora import main
from mentora.core.db import db

NOTES = (
    "An AVL tree maintains heights. A balance factor is left height minus right "
    "height. Rotations rewire pointers in constant time."
)


def book_available(client):
    slots = client.get("/api/slots").json()
    slot = next(row["id"] for row in slots if row["state"] == "available")
    assert client.post(f"/api/slots/{slot}/hold").status_code == 200
    response = client.post(
        "/api/bookings",
        json={"slot_id": slot, "topic": "AVL tree rotations"},
    )
    assert response.status_code == 201, response.text
    return slot, response.json()["id"]


def completed_workspace(client):
    login(client)
    _, booking_id = book_available(client)
    opened = client.post(f"/api/bookings/{booking_id}/workspace")
    assert opened.status_code == 200, opened.text
    workspace_id = opened.json()["id"]
    saved = client.put(
        f"/api/workspaces/{workspace_id}/notes",
        json={"expected_version": 0, "notes": NOTES},
    )
    assert saved.status_code == 200, saved.text
    completed = client.post(f"/api/workspaces/{workspace_id}/complete")
    assert completed.status_code == 200, completed.text
    return booking_id, workspace_id


def review(client, booking_id, clarity=5, patience=4, punctuality=3):
    return client.post(
        f"/api/bookings/{booking_id}/reviews",
        json={
            "clarity_rating": clarity,
            "patience_rating": patience,
            "punctuality_rating": punctuality,
            "comment": "Clear, patient and on time.",
        },
    )


def test_learner_reviews_completed_session_and_reputation_updates(client):
    booking_id, _ = completed_workspace(client)
    created = review(client, booking_id)
    assert created.status_code == 201, created.text
    body = created.json()
    assert body["booking_id"] == booking_id
    assert body["clarity_rating"] == 5
    assert "id" in body

    assert review(client, booking_id).status_code == 409
    with db() as conn:
        assert (
            conn.execute(
                "SELECT count(*) AS n FROM reviews WHERE booking_id=%s", (booking_id,)
            ).fetchone()["n"]
            == 1
        )

    reputation = client.get("/api/mentors/mentor-hao/reputation")
    assert reputation.status_code == 200
    assert reputation.json() == {
        "mentor_id": "mentor-hao",
        "review_count": 1,
        "clarity": 5.0,
        "patience": 4.0,
        "punctuality": 3.0,
        "overall": 4.0,
    }

    with TestClient(main.app) as restarted:
        restarted.cookies.update(client.cookies)
        assert (
            restarted.get("/api/mentors/mentor-hao/reputation").json()["review_count"]
            == 1
        )


def test_multiple_reviews_rating_filters_and_timezone_hours(client):
    login(client)
    first_booking, _ = completed_workspace(client)
    first_review = review(client, first_booking, clarity=5, patience=4, punctuality=3)
    assert first_review.status_code == 201
    with db() as conn:
        slot_id = conn.execute(
            "SELECT slot_id FROM bookings WHERE id=%s", (first_booking,)
        ).fetchone()["slot_id"]
        start = (datetime.now(timezone.utc) + timedelta(days=30)).astimezone(
            timezone(timedelta(hours=7))
        )
        conn.execute(
            "UPDATE slots SET starts_at=%s, ends_at=%s WHERE id=%s",
            (start, start + timedelta(minutes=90), slot_id),
        )

    second_booking, _ = completed_workspace(client)
    second_review = review(client, second_booking, clarity=1, patience=2, punctuality=3)
    assert second_review.status_code == 201

    reputation = client.get("/api/mentors/mentor-hao/reputation").json()
    assert reputation == {
        "mentor_id": "mentor-hao",
        "review_count": 2,
        "clarity": 3.0,
        "patience": 3.0,
        "punctuality": 3.0,
        "overall": 3.0,
    }
    search = client.get("/api/mentors", params={"sort_by": "rating"}).json()
    hao = next(row for row in search["items"] if row["user_id"] == "mentor-hao")
    assert hao["rating"] == 3.0 and hao["review_count"] == 2
    assert client.get("/api/mentors?min_rating=3.1").json()["items"] == []
    assert "mentor-hao" in {
        row["user_id"]
        for row in client.get("/api/mentors?min_rating=3").json()["items"]
    }

    progress = client.get("/api/progress").json()
    assert progress["completed_sessions"] == 2
    assert progress["study_hours"] == 2.5
    assert progress["topics"] == ["AVL tree rotations"]

    # Reviews are immutable in this API; a retry cannot change the aggregate.
    assert (
        client.put(
            f"/api/reviews/{first_review.json()['id']}",
            json={"clarity_rating": 1, "patience_rating": 1, "punctuality_rating": 1},
        ).status_code
        == 404
    )
    assert client.get("/api/mentors/mentor-hao/reputation").json() == reputation


def test_review_requires_completed_session_and_learner_role(client):
    login(client)
    _, booking_id = book(client)
    assert review(client, booking_id).status_code == 409

    completed_id, _ = completed_workspace(client)
    login(client, "mentor-hao")
    assert review(client, completed_id).status_code == 403

    login(client, "learner-minh")
    assert review(client, completed_id).status_code == 404


def test_review_ratings_and_comment_are_bounded(client):
    booking_id, _ = completed_workspace(client)
    assert review(client, booking_id, clarity=0).status_code == 422
    assert review(client, booking_id, patience=6).status_code == 422
    login(client)
    too_long = client.post(
        f"/api/bookings/{booking_id}/reviews",
        json={
            "clarity_rating": 5,
            "patience_rating": 5,
            "punctuality_rating": 5,
            "comment": "x" * 2001,
        },
    )
    assert too_long.status_code == 422


def test_eligible_list_is_private_and_clears_after_review(client):
    booking_id, _ = completed_workspace(client)
    eligible = client.get("/api/reviews/eligible").json()
    assert [row["booking_id"] for row in eligible] == [booking_id]

    login(client, "learner-minh")
    assert client.get("/api/reviews/eligible").json() == []

    login(client)
    assert review(client, booking_id).status_code == 201
    assert client.get("/api/reviews/eligible").json() == []


def test_progress_counts_completed_sessions_and_excludes_cancelled(client):
    login(client)
    assert client.get("/api/progress").json()["completed_sessions"] == 0

    booking_id, _ = completed_workspace(client)
    summary = client.get("/api/progress").json()
    assert summary["role"] == "learner"
    assert summary["completed_sessions"] == 1
    assert summary["study_hours"] == 1.0
    assert summary["topics"] == ["AVL tree rotations"]
    assert summary["revision_assets"] == 0
    assert "not a mastery proof" in summary["scope"]

    login(client)
    _, cancelled_id = book_available(client)
    assert client.post(f"/api/bookings/{cancelled_id}/cancel").status_code == 200
    assert client.get("/api/progress").json()["completed_sessions"] == 1

    login(client, "learner-minh")
    assert client.get("/api/progress").json()["completed_sessions"] == 0

    login(client, "mentor-hao")
    mentor_summary = client.get("/api/progress").json()
    assert mentor_summary["role"] == "mentor"
    assert mentor_summary["completed_sessions"] == 1


def test_progress_requires_authentication(client):
    assert client.get("/api/progress").status_code == 401
    assert client.get("/api/reviews/eligible").status_code == 401
    assert client.get("/api/mentors/mentor-hao/reputation").status_code == 401
