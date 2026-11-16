"""PostgreSQL connections, row-level-security identity and migrations.

A small per-process pool reuses connections: the Supabase session pooler charges
a TLS/auth handshake for every new connection, which made a request-per-connection
test suite both slow and timeout-prone. Leaving the ``with`` block commits (or
rolls back on error) and returns the connection to the pool. Repositories receive
this connection and never commit themselves.
"""

from contextlib import contextmanager
from pathlib import Path

from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from mentora.core.config import settings

MIGRATIONS_DIR = Path(__file__).resolve().parents[2] / "migrations"
MIGRATION_LOCK = 7_203_901  # arbitrary app-wide advisory-lock key

# min_size=0 means importing the app opens no sockets; max_size keeps one process
# inside the Supabase session-pooler budget. prepare_threshold=None avoids cached
# plans surviving a schema rebuild (the migration test drops public).
pool = ConnectionPool(
    settings.database_url,
    min_size=0,
    max_size=4,
    timeout=30,
    open=True,
    kwargs={
        "row_factory": dict_row,
        "connect_timeout": 5,
        "prepare_threshold": None,
    },
)


@contextmanager
def db():
    """Privileged connection (table owner). Use for system work and locked checks."""
    with pool.connection() as conn:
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


def migrate() -> None:
    """Apply every ``migrations/NNN_*.sql`` in order. Each file must be idempotent.

    The advisory lock makes instances that start at the same moment (serverless
    cold starts) take turns instead of racing on CREATE EXTENSION / CREATE POLICY.
    """
    with db() as conn:
        conn.execute("SELECT pg_advisory_xact_lock(%s)", (MIGRATION_LOCK,))
        for path in sorted(MIGRATIONS_DIR.glob("[0-9][0-9][0-9]_*.sql")):
            conn.execute(path.read_text())
