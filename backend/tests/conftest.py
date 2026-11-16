"""Shared pytest fixtures. Tests only ever touch the disposable ``mentora_pa3_test`` DB.

The environment is set *before* importing the app so configuration picks it up.
"""

import os

import psycopg
import pytest
from fastapi.testclient import TestClient
from psycopg import sql

TEST_DB = "mentora_pa3_test"
TEST_URL = os.getenv(
    "MENTORA_TEST_DATABASE_URL", f"postgresql://postgres@127.0.0.1:55440/{TEST_DB}"
)
if not TEST_URL.endswith(f"/{TEST_DB}"):
    raise RuntimeError(f"Refusing to reset a database other than {TEST_DB}")
os.environ["DATABASE_URL"] = TEST_URL
os.environ["MENTORA_DEMO_AUTH"] = "1"

from mentora import main  # noqa: E402
from mentora.core.db import db  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def database():
    with psycopg.connect(
        TEST_URL.rsplit("/", 1)[0] + "/postgres", autocommit=True
    ) as conn:
        if not conn.execute(
            "SELECT 1 FROM pg_database WHERE datname=%s", (TEST_DB,)
        ).fetchone():
            conn.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(TEST_DB)))


@pytest.fixture()
def client(database):
    """A TestClient on a freshly migrated, re-seeded database."""
    main.initialize()
    with db() as conn:
        conn.execute("TRUNCATE bookings, slots, sessions CASCADE")
    main.initialize()
    with TestClient(main.app) as c:
        yield c


def as_app(conn, user_id: str) -> None:
    """Switch a privileged test connection to the RLS-restricted runtime role."""
    conn.execute("SET LOCAL ROLE mentora_app")
    conn.execute("SELECT set_config('mentora.user_id', %s, true)", (user_id,))
