"""PostgreSQL connections, row-level-security identity and migrations.

Every request opens one connection; leaving the ``with`` block commits (or rolls
back on error). Repositories receive this connection and never commit themselves.
"""

from contextlib import contextmanager
from pathlib import Path

import psycopg
from psycopg.rows import dict_row

from mentora.core.config import settings

MIGRATIONS_DIR = Path(__file__).resolve().parents[2] / "migrations"
MIGRATION_LOCK = 7_203_901  # arbitrary app-wide advisory-lock key


@contextmanager
def db():
    """Privileged connection (table owner). Use for system work and locked checks."""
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


def migrate() -> None:
    """Apply every ``migrations/NNN_*.sql`` in order. Each file must be idempotent.

    The advisory lock makes instances that start at the same moment (serverless
    cold starts) take turns instead of racing on CREATE EXTENSION / CREATE POLICY.
    """
    with db() as conn:
        conn.execute("SELECT pg_advisory_xact_lock(%s)", (MIGRATION_LOCK,))
        for path in sorted(MIGRATIONS_DIR.glob("[0-9][0-9][0-9]_*.sql")):
            conn.execute(path.read_text())
