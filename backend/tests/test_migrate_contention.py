"""Cold-start migrations must not deadlock with, or stall, ordinary requests (SCRUM-103)."""

import threading
import time

import psycopg
import pytest

from mentora.core import db as dbmod
from mentora.core.db import db, migrate


@pytest.fixture()
def migrated(client):
    """Fully migrated schema (the ``client`` fixture applies every migration)."""
    migrate()


def _request_that_reads_users_then_bookings(started, release, outcome):
    """A request-shaped transaction: reads ``users``, pauses, then reads ``bookings``."""
    try:
        with db() as conn:
            conn.execute("SELECT count(*) FROM users")
            started.set()
            release.wait(10)
            conn.execute("SELECT count(*) FROM bookings")
        outcome.append("ok")
    except Exception as exc:  # noqa: BLE001 - the outcome is what we assert on
        outcome.append(type(exc).__name__)


def test_startup_migration_does_not_deadlock_with_an_in_flight_request(migrated):
    """Replaying DDL used to hold ACCESS EXCLUSIVE locks across files and deadlock."""
    started, release, outcome = threading.Event(), threading.Event(), []
    request = threading.Thread(
        target=_request_that_reads_users_then_bookings, args=(started, release, outcome)
    )
    request.start()
    assert started.wait(10)

    errors: list[str] = []

    def boot():
        try:
            migrate()
        except Exception as exc:  # noqa: BLE001
            errors.append(type(exc).__name__)

    booting = threading.Thread(target=boot)
    booting.start()
    time.sleep(1.5)  # let the migration reach its DDL while the request is open
    release.set()
    request.join(15)
    booting.join(30)

    assert outcome == ["ok"], f"request failed: {outcome}"
    assert errors == [], f"migration failed: {errors}"


def test_up_to_date_schema_runs_no_ddl_and_takes_no_table_locks(migrated):
    """With nothing pending, a boot must not queue behind a request holding table locks."""
    with db() as holder:
        holder.execute("LOCK TABLE users IN ROW EXCLUSIVE MODE")
        started = time.monotonic()
        migrate()  # would block on ALTER TABLE users if it replayed DDL
        assert time.monotonic() - started < 2


def test_blocked_migration_gives_up_within_a_bound(migrated, monkeypatch):
    """A pending migration behind a long lock raises quickly instead of hanging."""
    monkeypatch.setattr(dbmod, "LOCK_TIMEOUT_MS", 300)
    monkeypatch.setattr(dbmod, "MIGRATION_ATTEMPTS", 2)
    with db() as conn:
        conn.execute(
            "DELETE FROM schema_migrations WHERE name = '003_auth_identity.sql'"
        )
    with db() as holder:
        holder.execute("LOCK TABLE users IN ACCESS SHARE MODE")
        started = time.monotonic()
        with pytest.raises(psycopg.errors.LockNotAvailable):
            migrate()
        assert time.monotonic() - started < 10
    migrate()  # once the blocker is gone the pending file is applied
    with db() as conn:
        assert conn.execute(
            "SELECT 1 FROM schema_migrations WHERE name = '003_auth_identity.sql'"
        ).fetchone()


def test_first_boot_on_a_populated_database_without_a_ledger_keeps_data(client):
    """Production predates ``schema_migrations``: the first boot replays once, losing nothing."""
    with db() as conn:
        users_before = conn.execute("SELECT count(*) AS n FROM users").fetchone()["n"]
        assert users_before > 0
        conn.execute("DROP TABLE schema_migrations")

    migrate()
    migrate()  # second boot is a no-op

    with db() as conn:
        assert (
            conn.execute("SELECT count(*) AS n FROM users").fetchone()["n"]
            == users_before
        )
        recorded = conn.execute(
            "SELECT count(*) AS n FROM schema_migrations"
        ).fetchone()["n"]
    assert recorded == len(list(dbmod.MIGRATIONS_DIR.glob("[0-9][0-9][0-9]_*.sql")))


def test_login_stays_healthy_while_instances_boot(client):
    """Ordinary /api requests keep succeeding while several boots run concurrently."""
    from concurrent.futures import ThreadPoolExecutor

    with ThreadPoolExecutor(max_workers=8) as pool:
        boots = [pool.submit(migrate) for _ in range(4)]
        calls = [pool.submit(client.get, "/api/health") for _ in range(40)]
        for boot in boots:
            boot.result()
        statuses = {call.result().status_code for call in calls}
    assert statuses == {200}
