"""The optional connection pool keeps the rules of one-connection-per-block."""

from concurrent.futures import ThreadPoolExecutor

import pytest
from helpers import login

from mentora.core import db as database
from mentora.core.config import settings
from mentora.core.db import act_as, db


@pytest.fixture()
def pooled(client, monkeypatch):
    monkeypatch.setattr(settings, "db_pool", 2)
    yield client
    database._pool(settings.database_url, 2).close()
    database._pool.cache_clear()


def test_identity_of_one_request_never_reaches_the_next(pooled):
    for _ in range(4):
        with db() as conn:
            before = conn.execute(
                "SELECT current_user AS who, current_setting('mentora.user_id', true) AS id"
            ).fetchone()
            assert before["who"] != "mentora_app" and not before["id"]
            act_as(conn, "learner-tri")


def test_a_failed_block_is_rolled_back(pooled):
    with pytest.raises(RuntimeError), db() as conn:
        conn.execute("UPDATE users SET name='changed' WHERE id='learner-tri'")
        raise RuntimeError
    with db() as conn:
        row = conn.execute("SELECT name FROM users WHERE id='learner-tri'").fetchone()
    assert row["name"] != "changed"


def test_more_requests_than_connections_wait_their_turn(pooled):
    login(pooled)
    with ThreadPoolExecutor(16) as people:
        codes = list(
            people.map(lambda _: pooled.get("/api/bookings").status_code, range(80))
        )
    assert set(codes) == {200}
    with db() as conn:
        backends = conn.execute(
            """SELECT count(*) AS n FROM pg_stat_activity
            WHERE datname=current_database() AND state IS NOT NULL"""
        ).fetchone()["n"]
    assert backends <= 4
