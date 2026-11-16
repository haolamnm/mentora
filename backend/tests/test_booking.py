"""Integration tests use a separate PostgreSQL database, never the demo data."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import psycopg
import pytest
from fastapi.testclient import TestClient
from helpers import book, first_slot, login

from mentora import main
from mentora.core.config import settings
from mentora.core.db import db, participant_db


def test_authentication_required(client):
    for path in ["/api/me", "/api/slots", "/api/bookings"]:
        assert client.get(path).status_code == 401


def test_real_persistence_and_calendar(client):
    login(client)
    slot, booking_id = book(client)
    rows = client.get("/api/bookings").json()
    assert rows[0]["id"] == booking_id
    with db() as conn:
        assert (
            conn.execute(
                "SELECT status FROM bookings WHERE id=%s", (booking_id,)
            ).fetchone()["status"]
            == "confirmed"
        )
    # New app/client, same saved HTTP-only cookie; no process-local booking state.
    with TestClient(main.app) as restarted:
        restarted.cookies.update(client.cookies)
        assert restarted.get("/api/bookings").json()[0]["id"] == booking_id
    calendar = client.get(f"/api/bookings/{booking_id}/calendar")
    assert calendar.status_code == 200 and "BEGIN:VEVENT" in calendar.text
    assert "DTSTART:" in calendar.text and "Content-Disposition" in calendar.headers
    assert (
        next(s for s in client.get("/api/slots").json() if s["id"] == slot)["state"]
        == "booked"
    )


def test_ownership_and_cancellation(client):
    login(client)
    slot, booking_id = book(client)
    login(client, "learner-minh")
    assert client.get("/api/bookings").json() == []
    assert client.post(f"/api/bookings/{booking_id}/cancel").status_code == 404
    assert client.get(f"/api/bookings/{booking_id}/calendar").status_code == 404
    login(client, "mentor-hao")
    assert len(client.get("/api/bookings").json()) == 1
    assert client.post(f"/api/bookings/{booking_id}/cancel").status_code == 403
    login(client)
    assert client.post(f"/api/bookings/{booking_id}/cancel").status_code == 200
    assert client.post(f"/api/bookings/{booking_id}/cancel").status_code == 200
    assert client.get(f"/api/bookings/{booking_id}/calendar").status_code == 404
    assert (
        next(s for s in client.get("/api/slots").json() if s["id"] == slot)["state"]
        == "available"
    )
    login(client, "learner-minh")
    assert client.post(f"/api/slots/{slot}/hold").status_code == 200
    assert (
        client.post(
            "/api/bookings",
            json={"slot_id": slot, "topic": "Rebook after cancellation"},
        ).status_code
        == 201
    )


def test_foreign_hold_is_private_and_protected(client):
    login(client)
    slot = first_slot(client)
    assert client.post(f"/api/slots/{slot}/hold").status_code == 200
    login(client, "learner-minh")
    row = next(s for s in client.get("/api/slots").json() if s["id"] == slot)
    assert row["state"] == "held" and row["held_until"] is None and "held_by" not in row
    assert client.post(f"/api/slots/{slot}/hold").status_code == 409
    assert (
        client.post(
            "/api/bookings", json={"slot_id": slot, "topic": "Steal slot"}
        ).status_code
        == 409
    )


def test_expired_hold_cannot_confirm_and_can_be_reclaimed(client):
    login(client)
    slot = first_slot(client)
    client.post(f"/api/slots/{slot}/hold")
    with db() as conn:
        conn.execute(
            "UPDATE slots SET held_until=now()-interval '1 second' WHERE id=%s", (slot,)
        )
    assert (
        client.post(
            "/api/bookings", json={"slot_id": slot, "topic": "Too late"}
        ).status_code
        == 409
    )
    login(client, "learner-minh")
    assert client.post(f"/api/slots/{slot}/hold").status_code == 200


@pytest.mark.parametrize("topic", ["", "  ", "ab", "x" * 161])
def test_invalid_topic_rejected(client, topic):
    login(client)
    slot = first_slot(client)
    client.post(f"/api/slots/{slot}/hold")
    assert (
        client.post("/api/bookings", json={"slot_id": slot, "topic": topic}).status_code
        == 422
    )
    assert client.get("/api/bookings").json() == []


def test_cannot_book_without_hold_or_nonexistent_slot(client):
    login(client)
    slot = first_slot(client)
    assert (
        client.post(
            "/api/bookings", json={"slot_id": slot, "topic": "No hold"}
        ).status_code
        == 409
    )
    assert (
        client.post(
            "/api/bookings", json={"slot_id": "missing", "topic": "Missing slot"}
        ).status_code
        == 404
    )


def test_mentor_publishes_and_overlap_rejected(client):
    login(client)
    start = (
        (datetime.now(timezone.utc) + timedelta(days=20))
        .replace(microsecond=0)
        .isoformat()
    )
    payload = {"starts_at": start, "duration_minutes": 60}
    assert client.post("/api/slots", json=payload).status_code == 403
    login(client, "mentor-hao")
    assert client.post("/api/slots", json=payload).status_code == 201
    assert client.post("/api/slots", json=payload).status_code == 409
    assert (
        client.post(
            "/api/slots", json={"starts_at": "2020-01-01T00:00:00Z"}
        ).status_code
        == 422
    )
    assert (
        client.post(
            "/api/slots", json={"starts_at": start, "duration_minutes": 10}
        ).status_code
        == 422
    )
    slot = first_slot(client)
    assert client.post(f"/api/slots/{slot}/hold").status_code == 403
    assert (
        client.post(
            "/api/bookings", json={"slot_id": slot, "topic": "Mentor cannot book"}
        ).status_code
        == 403
    )


def test_concurrent_holds_have_one_winner(client):
    login(client)
    slot = first_slot(client)
    with TestClient(main.app) as other:
        login(other, "learner-minh")
        with ThreadPoolExecutor(2) as pool:
            results = list(
                pool.map(
                    lambda c: c.post(f"/api/slots/{slot}/hold").status_code,
                    [client, other],
                )
            )
        assert sorted(results) == [200, 409]


def test_concurrent_confirmation_saves_one_booking(client):
    login(client)
    slot = first_slot(client)
    client.post(f"/api/slots/{slot}/hold")
    with TestClient(main.app) as other:
        other.cookies.update(client.cookies)
        with ThreadPoolExecutor(2) as pool:
            results = list(
                pool.map(
                    lambda c: (
                        c.post(
                            "/api/bookings",
                            json={"slot_id": slot, "topic": "Race condition"},
                        ).status_code
                    ),
                    [client, other],
                )
            )
    assert sorted(results) == [201, 409]
    assert len(client.get("/api/bookings").json()) == 1


def test_rls_denies_cross_user_rows_directly(client):
    login(client)
    book(client)
    with participant_db({"id": "learner-minh"}) as conn:
        assert conn.execute("SELECT * FROM bookings").fetchall() == []
    with participant_db({"id": "learner-tri"}) as conn:
        assert len(conn.execute("SELECT * FROM bookings").fetchall()) == 1


def test_logout_and_invalid_identity(client):
    assert client.post("/api/demo/login", json={"user_id": "anyone"}).status_code == 403
    login(client)
    cookie = client.cookies.get("mentora_session")
    assert (
        "httponly"
        in client.post("/api/demo/login", json={"user_id": "learner-tri"})
        .headers["set-cookie"]
        .lower()
    )
    current = client.cookies.get("mentora_session")
    assert client.post("/api/logout").status_code == 200
    assert client.get("/api/me").status_code == 401
    client.cookies.set("mentora_session", current)
    assert client.get("/api/me").status_code == 401
    client.cookies.set("mentora_session", cookie)
    # Earlier session remains valid; the logged-out current session is revoked.
    assert client.get("/api/me").status_code == 200


def test_foreign_origin_rejected(client):
    assert (
        client.post(
            "/api/demo/login",
            json={"user_id": "learner-tri"},
            headers={"Origin": "https://example.org"},
        ).status_code
        == 403
    )


def test_demo_login_disabled(client):
    settings.demo_auth = False
    try:
        assert client.get("/api/demo/accounts").status_code == 404
        assert (
            client.post("/api/demo/login", json={"user_id": "learner-tri"}).status_code
            == 403
        )
    finally:
        settings.demo_auth = True


# --- S4 / UC-03 Booking Database Invariants & Edge Cases ---


def test_timezone_normalization_and_calendar(client):
    """Slots published with non-UTC offsets (+07:00) normalize cleanly to UTC."""
    login(client, "mentor-hao")
    tz_hcm = timezone(timedelta(hours=7))
    local_start = (datetime.now(tz_hcm) + timedelta(days=25)).replace(
        hour=14, minute=0, second=0, microsecond=0
    )
    expected_utc = local_start.astimezone(timezone.utc)

    created = client.post(
        "/api/slots",
        json={"starts_at": local_start.isoformat(), "duration_minutes": 60},
    )
    assert created.status_code == 201, created.text
    slot_id = created.json()["id"]

    # Attempting to publish the exact same instant in UTC must conflict (409).
    dup_utc = client.post(
        "/api/slots",
        json={"starts_at": expected_utc.isoformat(), "duration_minutes": 60},
    )
    assert dup_utc.status_code == 409

    # Stored timestamptz in DB equals the exact UTC instant.
    with db() as conn:
        row = conn.execute(
            "SELECT starts_at, ends_at FROM slots WHERE id=%s", (slot_id,)
        ).fetchone()
        assert row["starts_at"] == expected_utc
        assert row["ends_at"] == expected_utc + timedelta(minutes=60)

    # Learner books the slot and verifies UTC DTSTART in iCalendar output.
    login(client, "learner-tri")
    assert client.post(f"/api/slots/{slot_id}/hold").status_code == 200
    booking = client.post(
        "/api/bookings", json={"slot_id": slot_id, "topic": "Timezone check"}
    )
    assert booking.status_code == 201
    cal = client.get(f"/api/bookings/{booking.json()['id']}/calendar")
    assert cal.status_code == 200
    assert f"DTSTART:{expected_utc.strftime('%Y%m%dT%H%M%SZ')}" in cal.text


def test_concurrent_db_connections_enforce_slot_and_booking_invariants(client):
    """Direct concurrent PostgreSQL connections verify GIST overlap & partial unique index."""
    base_start = (datetime.now(timezone.utc) + timedelta(days=30)).replace(
        minute=0, second=0, microsecond=0
    )

    def insert_overlapping_slot(offset_minutes: int):
        s = base_start + timedelta(minutes=offset_minutes)
        e = s + timedelta(minutes=60)
        try:
            with db() as conn:
                conn.execute(
                    "INSERT INTO slots(id, mentor_id, starts_at, ends_at) VALUES (%s, 'mentor-hao', %s, %s)",
                    (str(uuid4()), s, e),
                )
            return "ok"
        except (psycopg.errors.ExclusionViolation, psycopg.errors.DeadlockDetected):
            return "rejected"

    # Two overlapping intervals (0..60m and 30..90m) on separate DB connections: one wins.
    with ThreadPoolExecutor(2) as pool:
        slot_results = list(pool.map(insert_overlapping_slot, [0, 30]))
    assert sorted(slot_results) == ["ok", "rejected"]

    # Retrieve the winning slot and race two direct booking inserts for different learners.
    with db() as conn:
        slot_id = conn.execute(
            "SELECT id FROM slots WHERE mentor_id='mentor-hao' AND starts_at >= %s",
            (base_start,),
        ).fetchone()["id"]

    def insert_confirmed_booking(learner_id: str):
        try:
            with db() as conn:
                conn.execute(
                    """INSERT INTO bookings(id, slot_id, learner_id, mentor_id, topic, status)
                    VALUES (%s, %s, %s, 'mentor-hao', 'Direct DB race', 'confirmed')""",
                    (str(uuid4()), slot_id, learner_id),
                )
            return "ok"
        except psycopg.errors.UniqueViolation:
            return "unique_violation"

    with ThreadPoolExecutor(2) as pool:
        booking_results = list(
            pool.map(insert_confirmed_booking, ["learner-tri", "learner-minh"])
        )
    assert sorted(booking_results) == ["ok", "unique_violation"]


def test_reschedule_is_explicitly_unsupported(client):
    """Direct booking reschedule is not supported in UC-03 scope (use cancel + rebook)."""
    login(client)
    _, booking_id = book(client)
    future = (datetime.now(timezone.utc) + timedelta(days=10)).isoformat()

    for method in ("put", "patch", "post"):
        res = getattr(client, method)(
            f"/api/bookings/{booking_id}/reschedule", json={"starts_at": future}
        )
        assert res.status_code in (404, 405)

    for method in ("put", "patch"):
        res = getattr(client, method)(
            f"/api/bookings/{booking_id}", json={"starts_at": future}
        )
        assert res.status_code in (404, 405)
