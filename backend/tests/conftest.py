"""Shared pytest fixtures. Tests only ever touch a disposable ``*_test`` database.

``MENTORA_TEST_DATABASE_URL`` is required and must use a Supabase session-pooler
(or any PostgreSQL) URL whose database name ends in ``_test``. Never point it at
the app database. The environment is set *before* importing the app so
configuration picks it up.
"""

import os
from urllib.parse import urlsplit, urlunsplit

import psycopg
import pytest
from fastapi.testclient import TestClient
from psycopg import sql

TEST_URL = os.getenv("MENTORA_TEST_DATABASE_URL", "").strip()
if not TEST_URL:
    raise RuntimeError(
        "MENTORA_TEST_DATABASE_URL is not set. Point it at a disposable Supabase "
        "database whose name ends in _test; never the app database."
    )

TEST_PARTS = urlsplit(TEST_URL)
TEST_DB = TEST_PARTS.path.lstrip("/")
if not TEST_DB.endswith("_test"):
    raise RuntimeError(
        f"Refusing to reset {TEST_DB!r}: the test database name must end in _test"
    )
if TEST_DB == "postgres":
    raise RuntimeError("Refusing to reset the Supabase postgres database")

app_parts = urlsplit(os.getenv("DATABASE_URL", ""))
if app_parts.path.lstrip("/") == TEST_DB:
    raise RuntimeError("MENTORA_TEST_DATABASE_URL must not equal DATABASE_URL")

ADMIN_URL = urlunsplit(TEST_PARTS._replace(path="/postgres"))
os.environ["DATABASE_URL"] = TEST_URL
os.environ["MENTORA_DEMO_AUTH"] = "1"

from mentora import main  # noqa: E402
from mentora.core.db import db  # noqa: E402
from mentora.features.auth import demo  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def database():
    with psycopg.connect(ADMIN_URL, autocommit=True) as conn:
        if not conn.execute(
            "SELECT 1 FROM pg_database WHERE datname=%s", (TEST_DB,)
        ).fetchone():
            conn.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(TEST_DB)))
    # Idempotent migrations are expensive over a remote connection: apply them
    # once per session, then reset rows between tests.
    main.initialize()


@pytest.fixture()
def client(database):
    """A TestClient on a freshly reset and re-seeded database."""
    with db() as conn:
        conn.execute(
            "TRUNCATE users, slots, bookings, sessions, identities, oauth_states, "
            "signup_tickets CASCADE"
        )
    with db() as conn:
        demo.seed(conn)
    # No context manager: the lifespan would re-run every migration per test.
    yield TestClient(main.app)
