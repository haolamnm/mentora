"""S4-07 integration tests for profiles, courses, scope and credentials."""

import os
import uuid
from pathlib import Path

import psycopg
import pytest
from psycopg import errors

DSN = os.environ.get("MENTORA_TEST_DSN")
MIG = Path(os.environ.get("MIGRATIONS_DIR", "backend/migrations"))
FILES = [
    "001_baseline.sql",
    "002_learning.sql",
    "003_profiles_catalogue.sql",
    "005_mentor_search.sql",
]

pytestmark = pytest.mark.skipif(not DSN, reason="MENTORA_TEST_DSN not set")


@pytest.fixture()
def db():
    admin = psycopg.connect(DSN, autocommit=True)
    name = "t_" + uuid.uuid4().hex[:10]
    admin.execute(f'CREATE DATABASE "{name}"')
    conn = psycopg.connect(DSN.rsplit("/", 1)[0] + "/" + name, autocommit=True)
    for f in FILES:
        conn.execute((MIG / f).read_text())
    yield conn
    conn.close()
    admin.execute(f'DROP DATABASE "{name}" WITH (FORCE)')
    admin.close()


def as_user(conn, uid):
    conn.execute("RESET ROLE")
    conn.execute("SET ROLE mentora_app")
    conn.execute("SELECT set_config('mentora.user_id', %s, false)", (uid,))


def test_scope_bounds_and_catalogue_seed(db):
    count = db.execute("SELECT count(*) FROM courses").fetchone()[0]
    assert count >= 5

    db.execute("INSERT INTO users VALUES ('m1', 'Mentor 1', 'mentor')")
    too_many = [f"topic-{i}" for i in range(21)]
    with pytest.raises(errors.CheckViolation):
        db.execute(
            "INSERT INTO mentor_profiles(user_id, teaching_scope) VALUES ('m1', %s)",
            (too_many,),
        )


def test_credential_workflow_and_rls(db):
    db.execute(
        "INSERT INTO users VALUES ('m1', 'Mentor 1', 'mentor'), ('adm1', 'Admin 1', 'admin'), ('l1', 'Learner 1', 'learner')"
    )

    # Mentor submits pending credential
    as_user(db, "m1")
    db.execute(
        "INSERT INTO credentials(mentor_id, kind, evidence) VALUES ('m1', 'BSc Computer Science', 'https://example.org/cert')"
    )

    # Learner cannot see pending credentials
    as_user(db, "l1")
    assert db.execute("SELECT count(*) FROM credentials").fetchone()[0] == 0

    # Mentor cannot self-approve
    as_user(db, "m1")
    cur = db.execute(
        "UPDATE credentials SET status='approved', reviewed_by='m1', reviewed_at=now() WHERE mentor_id='m1'"
    )
    assert cur.rowcount == 0
    assert (
        db.execute("SELECT status FROM credentials WHERE mentor_id='m1'").fetchone()[0]
        == "pending"
    )

    # Admin approves credential
    as_user(db, "adm1")
    db.execute(
        "UPDATE credentials SET status='approved', reviewed_by='adm1', reviewed_at=now() WHERE mentor_id='m1'"
    )

    # Learner can now see approved credential
    as_user(db, "l1")
    row = db.execute("SELECT mentor_id, kind, status FROM credentials").fetchone()
    assert row == ("m1", "BSc Computer Science", "approved")
