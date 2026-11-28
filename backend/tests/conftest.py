"""Shared pytest fixtures. Tests only ever touch the disposable ``mentora_pa3_test`` DB.

The environment is set *before* importing the app so configuration picks it up.
"""

import os
from urllib.parse import urlsplit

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
# These tests TRUNCATE every application table. A remote URL is only accepted when
# the operator has explicitly confirmed it is a dedicated test project; the shared
# demo database must never be a test target.
if urlsplit(TEST_URL).hostname not in {"127.0.0.1", "localhost", "::1"}:
    if os.getenv("MENTORA_ALLOW_REMOTE_TEST_DB") != "1":
        raise RuntimeError(
            "Refusing a remote test database without MENTORA_ALLOW_REMOTE_TEST_DB=1. "
            "Set it only for a dedicated test project, never the demo database."
        )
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
        conn.execute(
            "TRUNCATE users, slots, bookings, connections, sessions, identities, "
            "oauth_states, signup_tickets CASCADE"
        )
    main.initialize()
    # Pre-connect the seeded demo learners to mentor-hao so existing booking/learning
    # suites keep testing their own domains; test_connections.py clears connections.
    with db() as conn:
        for learner_id in ("learner-tri", "learner-minh"):
            conn.execute(
                """INSERT INTO connections (learner_id, mentor_id, status, responded_at)
                VALUES (%s, 'mentor-hao', 'accepted', now())
                ON CONFLICT DO NOTHING""",
                (learner_id,),
            )
    with TestClient(main.app) as c:
        yield c
