"""S4-17 integration tests. Needs a real Postgres superuser DSN:
  MENTORA_TEST_DSN=postgresql://postgres:pw@localhost/postgres \
  MIGRATIONS_DIR=backend/migrations pytest tests/test_workspace_integrity.py
"""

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
    "004_workspace_integrity.sql",
]
SHA = "a" * 64

pytestmark = pytest.mark.skipif(not DSN, reason="MENTORA_TEST_DSN not set")


def _apply(conn, names):
    for n in names:
        conn.execute((MIG / n).read_text())


def _seed(conn):
    for u in [
        ("l1", "L1", "learner"),
        ("l2", "L2", "learner"),
        ("m1", "M1", "mentor"),
        ("o1", "Outsider", "learner"),
    ]:
        conn.execute("INSERT INTO users VALUES (%s,%s,%s)", u)
    conn.execute(
        "INSERT INTO slots(id,mentor_id,starts_at,ends_at) VALUES ('s1','m1',now()+interval '1 day',now()+interval '1 day 1 hour')"
    )
    conn.execute(
        "INSERT INTO slots(id,mentor_id,starts_at,ends_at) VALUES ('s2','m1',now()+interval '2 day',now()+interval '2 day 1 hour')"
    )
    conn.execute(
        "INSERT INTO bookings(id,slot_id,learner_id,mentor_id,topic) VALUES ('b1','s1','l1','m1','AVL trees')"
    )
    conn.execute(
        "INSERT INTO bookings(id,slot_id,learner_id,mentor_id,topic) VALUES ('b2','s2','l2','m1','Calculus')"
    )


@pytest.fixture()
def db():
    admin = psycopg.connect(DSN, autocommit=True)
    name = "t_" + uuid.uuid4().hex[:10]
    admin.execute(f'CREATE DATABASE "{name}"')
    conn = psycopg.connect(DSN.rsplit("/", 1)[0] + "/" + name, autocommit=True)
    yield conn
    conn.close()
    admin.execute(f'DROP DATABASE "{name}" WITH (FORCE)')
    admin.close()


@pytest.fixture()
def seeded(db):
    _apply(db, FILES)
    _seed(db)
    db.execute("INSERT INTO workspaces(id,booking_id) VALUES ('w1','b1'),('w2','b2')")
    db.execute(
        "INSERT INTO workspace_versions(workspace_id,version,notes,author_id) VALUES ('w1',1,'n','l1')"
    )
    db.execute("UPDATE workspaces SET current_version=1 WHERE id='w1'")
    db.execute(
        "INSERT INTO workspace_versions(workspace_id,version,notes,author_id) VALUES ('w2',1,'n','l2')"
    )
    db.execute("UPDATE workspaces SET current_version=1 WHERE id='w2'")
    return db


def as_user(conn, uid):
    conn.execute("RESET ROLE")
    conn.execute("SET ROLE mentora_app")
    conn.execute("SELECT set_config('mentora.user_id', %s, false)", (uid,))


def test_empty_db_applies_and_is_idempotent(db):
    _apply(db, FILES)
    _apply(db, FILES[3:])  # re-run 004
    _apply(db, FILES)  # full re-run


def test_migration_preserves_pa3_and_002_data(db):
    _apply(db, FILES[:3])
    _seed(db)
    db.execute("INSERT INTO workspaces(id,booking_id) VALUES ('w1','b1')")
    db.execute(
        "INSERT INTO workspace_versions(workspace_id,version,notes,author_id) VALUES ('w1',1,'keep','l1')"
    )
    before = {
        t: db.execute(f"SELECT count(*) FROM {t}").fetchone()[0]
        for t in ["users", "slots", "bookings", "workspaces", "workspace_versions"]
    }
    _apply(db, FILES[3:])
    after = {t: db.execute(f"SELECT count(*) FROM {t}").fetchone()[0] for t in before}
    assert before == after
    assert db.execute("SELECT notes FROM workspace_versions").fetchone()[0] == "keep"


def test_one_workspace_per_booking(seeded):
    with pytest.raises(errors.UniqueViolation):
        seeded.execute("INSERT INTO workspaces(id,booking_id) VALUES ('w9','b1')")


def test_version_must_be_next(seeded):
    with pytest.raises(errors.CheckViolation):
        seeded.execute(
            "INSERT INTO workspace_versions(workspace_id,version,notes,author_id) VALUES ('w1',3,'skip','l1')"
        )


def test_current_version_must_match_stored_version(seeded):
    with pytest.raises(errors.CheckViolation):
        seeded.execute("UPDATE workspaces SET current_version=5 WHERE id='w1'")


def test_workspace_cannot_move_booking(seeded):
    seeded.execute("DELETE FROM workspaces WHERE id='w2'")
    with pytest.raises(errors.CheckViolation):
        seeded.execute("UPDATE workspaces SET booking_id='b2' WHERE id='w1'")


def _request(conn, rid, ws="w1", ver=1, by="l1"):
    conn.execute(
        "INSERT INTO revision_requests(id,workspace_id,requested_by,source_version,status) VALUES (%s,%s,%s,%s,'pending')",
        (rid, ws, by, ver),
    )


def _asset(conn, rid, ws="w1", ver=1, sha=SHA, content="{}"):
    conn.execute(
        """INSERT INTO revision_assets(request_id,workspace_id,source_version,source_sha256,provider,model,prompt_version,content)
        VALUES (%s,%s,%s,%s,'p','m','v1',%s::jsonb)""",
        (rid, ws, ver, sha, content),
    )


def test_asset_valid_note_version_accepted(seeded):
    rid = uuid.uuid4()
    _request(seeded, rid)
    _asset(seeded, rid)


def test_asset_unknown_note_version_rejected(seeded):
    rid = uuid.uuid4()
    _request(seeded, rid)
    with pytest.raises(errors.ForeignKeyViolation):
        _asset(seeded, rid, ver=2)


def test_asset_cannot_cite_other_workspace_version(seeded):
    rid = uuid.uuid4()
    _request(seeded, rid, ws="w1")
    # w2 v1 exists, but the request belongs to w1
    with pytest.raises(errors.ForeignKeyViolation):
        _asset(seeded, rid, ws="w2", ver=1)


def test_asset_sha_and_content_constrained(seeded):
    rid = uuid.uuid4()
    _request(seeded, rid)
    with pytest.raises(errors.CheckViolation):
        _asset(seeded, rid, sha="xyz")
    with pytest.raises(errors.CheckViolation):
        _asset(seeded, rid, content="[]")


def test_outsider_reads_denied(seeded):
    as_user(seeded, "o1")
    assert seeded.execute("SELECT count(*) FROM workspaces").fetchone()[0] == 0
    assert seeded.execute("SELECT count(*) FROM workspace_versions").fetchone()[0] == 0
    assert seeded.execute("SELECT count(*) FROM revision_assets").fetchone()[0] == 0


def test_participant_sees_only_own_workspace(seeded):
    as_user(seeded, "l1")
    assert [r[0] for r in seeded.execute("SELECT id FROM workspaces").fetchall()] == [
        "w1"
    ]
    as_user(seeded, "m1")
    assert sorted(
        r[0] for r in seeded.execute("SELECT id FROM workspaces").fetchall()
    ) == ["w1", "w2"]


def test_outsider_writes_denied_by_rls(seeded):
    # Trigger disabled so the RLS WITH CHECK policy is what rejects the write.
    seeded.execute(
        "ALTER TABLE workspace_versions DISABLE TRIGGER workspace_versions_next"
    )
    as_user(seeded, "o1")
    with pytest.raises(errors.InsufficientPrivilege):
        seeded.execute(
            "INSERT INTO workspace_versions(workspace_id,version,notes,author_id) VALUES ('w1',2,'x','o1')"
        )
    with pytest.raises(errors.InsufficientPrivilege):
        seeded.execute(
            "INSERT INTO workspace_consents(workspace_id,user_id,allowed) VALUES ('w1','o1',true)"
        )


def test_outsider_writes_denied_with_trigger_enabled(seeded):
    as_user(seeded, "o1")
    with pytest.raises((errors.InsufficientPrivilege, errors.CheckViolation)):
        seeded.execute(
            "INSERT INTO workspace_versions(workspace_id,version,notes,author_id) VALUES ('w1',2,'x','o1')"
        )
