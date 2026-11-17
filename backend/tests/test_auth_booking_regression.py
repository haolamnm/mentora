"""S4-10: authentication and PA3 booking regressions.

These tests run through the real FastAPI app and PostgreSQL test database. They
assert stored state as well as status codes, including two independent database
connections racing for the same slot.
"""

from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from helpers import book, first_slot, login

from mentora import main
from mentora.core.db import db
from mentora.core.security import SESSION_COOKIE, hash_token


def future_start(days=30):
    return (
        (datetime.now(timezone.utc) + timedelta(days=days))
        .replace(microsecond=0)
        .isoformat()
    )


def expire_session(client):
    token = client.cookies.get(SESSION_COOKIE)
    assert token
    with db() as conn:
        updated = conn.execute(
            "UPDATE sessions SET expires_at=now()-interval '1 second' WHERE token_hash=%s",
            (hash_token(token),),
        ).rowcount
    assert updated == 1


def persistent_state():
    """Stable stored state used to prove denied requests changed nothing."""
    with db() as conn:
        bookings = conn.execute(
            "SELECT id,status,learner_id,mentor_id,topic FROM bookings ORDER BY id"
        ).fetchall()
        slots = conn.execute(
            "SELECT id,mentor_id,held_by,(held_until IS NOT NULL) AS held "
            "FROM slots ORDER BY id"
        ).fetchall()
    return bookings, slots


@contextmanager
def tracked_service_db(real_db, pids):
    with real_db() as conn:
        pids.add(conn.info.backend_pid)
        yield conn


def test_expired_session_rejected_on_every_protected_route(client):
    login(client)
    slot = first_slot(client)
    expire_session(client)

    for method, path, body in [
        ("get", "/api/me", None),
        ("get", "/api/slots", None),
        ("get", "/api/bookings", None),
        ("post", f"/api/slots/{slot}/hold", None),
        ("post", "/api/bookings", {"slot_id": slot, "topic": "Expired session"}),
    ]:
        kwargs = {} if body is None else {"json": body}
        response = getattr(client, method)(path, **kwargs)
        assert response.status_code == 401, (method, path, response.text)

    assert persistent_state()[0] == []


def test_session_cookie_is_hashed_not_stored_raw(client):
    login(client)
    token = client.cookies.get(SESSION_COOKIE)
    assert token
    with db() as conn:
        assert conn.execute(
            "SELECT 1 FROM sessions WHERE token_hash=%s", (hash_token(token),)
        ).fetchone()
        assert not conn.execute(
            "SELECT 1 FROM sessions WHERE token_hash=%s", (token,)
        ).fetchone()


@pytest.mark.parametrize(
    "user,method,path,body",
    [
        (
            "learner-tri",
            "post",
            "/api/slots",
            {"starts_at": future_start(40), "duration_minutes": 60},
        ),
        ("mentor-hao", "post", "/api/slots/{slot}/hold", None),
        (
            "mentor-hao",
            "post",
            "/api/bookings",
            {"slot_id": "{slot}", "topic": "Mentor cannot book"},
        ),
    ],
)
def test_role_denials_do_not_mutate_state(client, user, method, path, body):
    before = persistent_state()
    login(client, user)
    slot = first_slot(client)
    path = path.format(slot=slot)
    if body is not None and "{slot}" in body:
        body = {**body, "slot_id": slot}
    kwargs = {} if body is None else {"json": body}
    assert getattr(client, method)(path, **kwargs).status_code == 403
    assert persistent_state() == before


def test_owner_denials_leave_booking_and_slot_unchanged(client):
    login(client)
    slot, booking_id = book(client)
    before = persistent_state()

    login(client, "learner-minh")
    assert client.get(f"/api/bookings/{booking_id}/calendar").status_code == 404
    assert client.post(f"/api/bookings/{booking_id}/cancel").status_code == 404

    login(client, "mentor-hao")
    assert client.post(f"/api/bookings/{booking_id}/cancel").status_code == 403

    assert persistent_state() == before
    with db() as conn:
        assert (
            conn.execute(
                "SELECT status FROM bookings WHERE id=%s", (booking_id,)
            ).fetchone()["status"]
            == "confirmed"
        )
        assert (
            conn.execute(
                "SELECT held_by,held_until FROM slots WHERE id=%s", (slot,)
            ).fetchone()["held_by"]
            is None
        )


def test_expired_hold_cannot_confirm_and_is_reclaimable(client):
    login(client)
    slot = first_slot(client)
    assert client.post(f"/api/slots/{slot}/hold").status_code == 200
    with db() as conn:
        conn.execute(
            "UPDATE slots SET held_until=now()-interval '1 second' WHERE id=%s",
            (slot,),
        )

    assert (
        client.post(
            "/api/bookings", json={"slot_id": slot, "topic": "Expired hold"}
        ).status_code
        == 409
    )
    login(client, "learner-minh")
    assert client.post(f"/api/slots/{slot}/hold").status_code == 200


def test_confirmed_and_cancelled_booking_persist_with_slot_release(client):
    login(client)
    slot, booking_id = book(client)
    with db() as conn:
        assert (
            conn.execute(
                "SELECT status FROM bookings WHERE id=%s", (booking_id,)
            ).fetchone()["status"]
            == "confirmed"
        )

    assert client.post(f"/api/bookings/{booking_id}/cancel").status_code == 200
    with db() as conn:
        assert (
            conn.execute(
                "SELECT status FROM bookings WHERE id=%s", (booking_id,)
            ).fetchone()["status"]
            == "cancelled"
        )
        released = conn.execute(
            "SELECT held_by,held_until FROM slots WHERE id=%s", (slot,)
        ).fetchone()
        assert released["held_by"] is None and released["held_until"] is None

    assert any(
        row["id"] == booking_id and row["status"] == "cancelled"
        for row in client.get("/api/bookings").json()
    )
    assert (
        next(s for s in client.get("/api/slots").json() if s["id"] == slot)["state"]
        == "available"
    )


def test_overlapping_slot_rejected_and_adjacent_slot_allowed(client):
    login(client, "mentor-hao")
    start = datetime.fromisoformat(future_start(41))
    first = {"starts_at": start.isoformat(), "duration_minutes": 60}
    assert client.post("/api/slots", json=first).status_code == 201

    overlap = {
        "starts_at": (start + timedelta(minutes=30)).isoformat(),
        "duration_minutes": 60,
    }
    assert client.post("/api/slots", json=overlap).status_code == 409

    adjacent = {
        "starts_at": (start + timedelta(minutes=60)).isoformat(),
        "duration_minutes": 60,
    }
    assert client.post("/api/slots", json=adjacent).status_code == 201


def test_slot_timezone_offset_is_preserved_as_the_same_instant(client):
    login(client, "mentor-hao")
    requested = (
        (datetime.now(timezone.utc) + timedelta(days=55))
        .replace(microsecond=0)
        .astimezone(timezone(timedelta(hours=7)))
    )
    response = client.post(
        "/api/slots",
        json={"starts_at": requested.isoformat(), "duration_minutes": 90},
    )
    assert response.status_code == 201, response.text
    slot = next(
        row
        for row in client.get("/api/slots").json()
        if row["id"] == response.json()["id"]
    )
    returned = datetime.fromisoformat(slot["starts_at"])
    assert returned.tzinfo is not None
    assert returned.astimezone(timezone.utc) == requested.astimezone(timezone.utc)
    ended = datetime.fromisoformat(slot["ends_at"])
    assert ended - returned == timedelta(minutes=90)


def test_two_independent_connections_race_hold_one_winner(client, monkeypatch):
    login(client)
    slot = first_slot(client)
    with TestClient(main.app) as other:
        login(other, "learner-minh")
        pids = set()
        monkeypatch.setattr(main.booking, "db", lambda: tracked_service_db(db, pids))
        with ThreadPoolExecutor(2) as pool:
            statuses = list(
                pool.map(
                    lambda c: c.post(f"/api/slots/{slot}/hold").status_code,
                    [client, other],
                )
            )
    assert sorted(statuses) == [200, 409]
    assert len(pids) == 2, pids
    with db() as conn:
        held = conn.execute("SELECT held_by FROM slots WHERE id=%s", (slot,)).fetchone()
    assert held["held_by"] in {"learner-tri", "learner-minh"}


def test_two_independent_connections_race_confirm_one_booking(client, monkeypatch):
    login(client)
    slot = first_slot(client)
    assert client.post(f"/api/slots/{slot}/hold").status_code == 200

    with TestClient(main.app) as other:
        other.cookies.update(client.cookies)
        pids = set()
        monkeypatch.setattr(main.booking, "db", lambda: tracked_service_db(db, pids))
        with ThreadPoolExecutor(2) as pool:
            statuses = list(
                pool.map(
                    lambda c: (
                        c.post(
                            "/api/bookings",
                            json={"slot_id": slot, "topic": "Independent connections"},
                        ).status_code
                    ),
                    [client, other],
                )
            )
    assert sorted(statuses) == [201, 409]
    assert len(pids) == 2, pids
    with db() as conn:
        assert (
            conn.execute(
                "SELECT count(*) AS n FROM bookings WHERE slot_id=%s AND status='confirmed'",
                (slot,),
            ).fetchone()["n"]
            == 1
        )


def test_denied_actions_leave_all_rows_unchanged(client):
    login(client)
    slot, booking_id = book(client)
    before = persistent_state()

    login(client, "learner-minh")
    assert client.get("/api/workspaces/not-a-workspace").status_code == 404
    assert client.post(f"/api/bookings/{booking_id}/cancel").status_code == 404
    assert (
        client.post(
            "/api/slots",
            json={"starts_at": future_start(42), "duration_minutes": 60},
        ).status_code
        == 403
    )

    login(client, "mentor-hao")
    assert client.post(f"/api/bookings/{booking_id}/cancel").status_code == 403

    login(client)
    assert client.post(f"/api/bookings/{booking_id}/cancel").status_code == 200
    after = persistent_state()
    assert after[0][0]["status"] == "cancelled"
    assert after[1] == before[1]
