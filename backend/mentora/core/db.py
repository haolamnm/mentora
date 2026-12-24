"""PostgreSQL connections, row-level-security identity and migrations.

Each ``with db()`` block is one transaction: leaving it commits (or rolls back on
error). Repositories receive this connection and never commit themselves.

A long-running server sets ``MENTORA_DB_POOL`` to reuse that many connections. The
serverless deployment leaves it at 0 and opens a connection per block, because idle
pools in many function instances would use up the hosted session pooler.
"""

import hashlib
import time
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path

import psycopg
from psycopg.errors import DeadlockDetected, LockNotAvailable
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from mentora.core.config import settings

MIGRATIONS_DIR = Path(__file__).resolve().parents[2] / "migrations"
MIGRATION_LOCK = 7_203_901  # arbitrary app-wide advisory-lock key
LOCK_TIMEOUT_MS = 5_000  # max wait for any one lock while migrating
MIGRATION_ATTEMPTS = 4  # tries per file before the boot fails loudly


@lru_cache
def _pool(url: str, size: int) -> ConnectionPool:
    return ConnectionPool(
        url,
        kwargs={"row_factory": dict_row, "connect_timeout": 5},
        min_size=1,
        max_size=size,
        timeout=30,
        check=ConnectionPool.check_connection,  # survives a database restart
        open=True,
    )


@contextmanager
def db():
    """Privileged connection (table owner). Use for system work and locked checks."""
    if settings.db_pool:
        with _pool(settings.database_url, settings.db_pool).connection() as conn:
            yield conn
        return
    with psycopg.connect(
        settings.database_url, row_factory=dict_row, connect_timeout=5
    ) as conn:
        yield conn


def act_as(conn, user_id: str) -> None:
    """Switch the current transaction to the RLS-restricted role for ``user_id``."""
    conn.execute("SET LOCAL ROLE mentora_app")
    conn.execute("SELECT set_config('mentora.user_id', %s, true)", (user_id,))


@contextmanager
def participant_db(user):
    """Connection whose queries only see rows the user participates in (RLS)."""
    with db() as conn:
        act_as(conn, user["id"])
        yield conn


def _ensure_migration_table() -> None:
    """Create the ledger once. Skips all locking when it already exists."""
    with db() as conn:
        if conn.execute(
            "SELECT to_regclass('public.schema_migrations') AS t"
        ).fetchone()["t"]:
            return
    with db() as conn:
        conn.execute(f"SET LOCAL lock_timeout = {int(LOCK_TIMEOUT_MS)}")
        conn.execute("SELECT pg_advisory_xact_lock(%s)", (MIGRATION_LOCK,))
        conn.execute(
            """
            DO $$ BEGIN
             IF to_regclass('public.schema_migrations') IS NULL THEN
              CREATE TABLE schema_migrations (
               name text PRIMARY KEY,
               checksum text NOT NULL,
               applied_at timestamptz NOT NULL DEFAULT now());
              ALTER TABLE schema_migrations ENABLE ROW LEVEL SECURITY;
              IF EXISTS (SELECT FROM pg_roles WHERE rolname = 'anon') THEN
               REVOKE ALL ON schema_migrations FROM anon;
              END IF;
              IF EXISTS (SELECT FROM pg_roles WHERE rolname = 'authenticated') THEN
               REVOKE ALL ON schema_migrations FROM authenticated;
              END IF;
             END IF;
            END $$
            """
        )


def _pending(conn) -> list[tuple[Path, str]]:
    applied = {
        row["name"]: row["checksum"]
        for row in conn.execute("SELECT name, checksum FROM schema_migrations")
    }
    pending = []
    for path in sorted(MIGRATIONS_DIR.glob("[0-9][0-9][0-9]_*.sql")):
        checksum = hashlib.sha256(path.read_bytes()).hexdigest()
        if applied.get(path.name) != checksum:
            pending.append((path, checksum))
    return pending


def _apply(path: Path, checksum: str) -> bool:
    """Apply one migration in its own short transaction. False if already applied."""
    with db() as conn:
        # Bound every lock wait (including the advisory lock) so a boot can never
        # sit in a lock queue and turn into a deadlock with ordinary requests.
        conn.execute(f"SET LOCAL lock_timeout = {int(LOCK_TIMEOUT_MS)}")
        conn.execute("SELECT pg_advisory_xact_lock(%s)", (MIGRATION_LOCK,))
        done = conn.execute(
            "SELECT checksum FROM schema_migrations WHERE name = %s", (path.name,)
        ).fetchone()
        if done and done["checksum"] == checksum:
            return False  # another instance applied it while we waited
        conn.execute(path.read_text())
        conn.execute(
            "INSERT INTO schema_migrations (name, checksum) VALUES (%s, %s) "
            "ON CONFLICT (name) DO UPDATE SET checksum = EXCLUDED.checksum, "
            "applied_at = now()",
            (path.name, checksum),
        )
        return True


def migrate() -> None:
    """Apply pending ``migrations/NNN_*.sql`` in order. Each file must be idempotent.

    Applied files are recorded in ``schema_migrations`` by name and checksum, so a
    boot of an up-to-date database runs no DDL and takes no table locks. Replaying
    DDL (``ALTER TABLE ... IF NOT EXISTS`` takes ACCESS EXCLUSIVE) in one long
    transaction deadlocked with in-flight requests on serverless cold starts
    (SCRUM-103). Pending files now run one transaction each, with bounded lock
    waits and a few retries; the advisory lock makes simultaneous boots take turns.
    """
    _ensure_migration_table()
    with db() as conn:
        pending = _pending(conn)
    for path, checksum in pending:
        for attempt in range(1, MIGRATION_ATTEMPTS + 1):
            try:
                _apply(path, checksum)
                break
            except (LockNotAvailable, DeadlockDetected):
                if attempt == MIGRATION_ATTEMPTS:
                    raise
                time.sleep(0.2 * attempt)
