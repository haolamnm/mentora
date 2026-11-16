"""S4-07/S4-08 integration tests (real Postgres). See test_workspace_integrity.py for env vars."""

import importlib.util
import os
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

import psycopg
import pytest
from psycopg import errors
from psycopg.rows import dict_row

ROOT = Path(__file__).resolve().parents[1]
DSN = os.environ.get("MENTORA_TEST_DSN")
MIG = Path(os.environ.get("MIGRATIONS_DIR", ROOT / "migrations"))
REPO = Path(
    os.environ.get("REPOSITORY_PY", ROOT / "mentora/features/learning/repository.py")
)
FILES = [
    "001_baseline.sql",
    "002_learning.sql",
    "003_profiles_catalogue.sql",
    "005_mentor_search.sql",
]
pytestmark = pytest.mark.skipif(not DSN, reason="MENTORA_TEST_DSN not set")
spec = importlib.util.spec_from_file_location("repository", REPO)
repository = importlib.util.module_from_spec(spec)
spec.loader.exec_module(repository)
NOW = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)


@pytest.fixture()
def db():
    admin = psycopg.connect(DSN, autocommit=True)
    name = "t_" + uuid.uuid4().hex[:10]
    admin.execute(f'CREATE DATABASE "{name}"')
    conn = psycopg.connect(
        DSN.rsplit("/", 1)[0] + "/" + name, autocommit=True, row_factory=dict_row
    )
    for f in FILES:
        conn.execute((MIG / f).read_text())
    yield conn
    conn.close()
    admin.execute(f'DROP DATABASE "{name}" WITH (FORCE)')
    admin.close()


def mentor(
    c,
    uid,
    courses=("cs101",),
    subjects=("programming",),
    level="university",
    published=True,
    role="mentor",
    slots=(),
    booked=(),
):
    c.execute("INSERT INTO users VALUES (%s,%s,%s)", (uid, uid, role))
    c.execute(
        "INSERT INTO mentor_profiles(user_id,courses,subjects,school_level,published) VALUES (%s,%s,%s,%s,%s)",
        (uid, list(courses), list(subjects), level, published),
    )
    for i, hours in enumerate(slots):
        s = NOW + timedelta(hours=hours)
        c.execute(
            "INSERT INTO slots(id,mentor_id,starts_at,ends_at) VALUES (%s,%s,%s,%s)",
            (f"{uid}-{i}", uid, s, s + timedelta(minutes=50)),
        )
        if hours in booked:
            c.execute(
                "INSERT INTO bookings(id,slot_id,learner_id,mentor_id,topic) VALUES (%s,%s,'l1',%s,'topic x')",
                (f"b-{uid}-{i}", f"{uid}-{i}", uid),
            )


@pytest.fixture()
def seeded(db):
    db.execute("INSERT INTO users VALUES ('l1','L1','learner'),('l2','L2','learner')")
    mentor(db, "m-a", ("cs101", "cs162"), ("programming",), slots=(24, 26))
    mentor(db, "m-b", ("cs162",), ("algorithms",), "University", slots=(48,))
    mentor(db, "m-c", ("math101",), ("calculus",), slots=(30,))
    mentor(db, "m-hidden", published=False, slots=(24,))
    mentor(db, "m-full", slots=(24,), booked=(24,))
    mentor(db, "m-noslots")
    db.execute("INSERT INTO users VALUES ('admin','A','admin')")
    db.execute("INSERT INTO mentor_profiles(user_id,published) VALUES ('admin',true)")
    db.execute(
        "INSERT INTO slots(id,mentor_id,starts_at,ends_at) VALUES ('adm-0','admin',%s,%s)",
        (NOW + timedelta(hours=24), NOW + timedelta(hours=25)),
    )
    db.execute("RESET ROLE")
    db.execute("SET ROLE mentora_app")
    db.execute(
        "SELECT set_config('mentora.user_id','l2',false)"
    )  # l2 cannot see l1's bookings via RLS
    return repository.LearningRepository(db)


def ids(r):
    return [x["user_id"] for x in r[0]]


def test_only_visible_matching_profiles(seeded):
    assert ids(seeded.mentors()) == [
        "m-a",
        "m-b",
        "m-c",
    ]  # hidden, fully-booked, no-slot and non-mentor excluded


def test_booked_slot_excluded_despite_rls(seeded):
    assert "m-full" not in ids(seeded.mentors())


def test_filters(seeded):
    assert ids(seeded.mentors(course="cs162")) == ["m-a", "m-b"]
    assert ids(seeded.mentors(subject="Calculus")) == ["m-c"]
    assert ids(
        seeded.mentors(level="UNIVERSITY", course="cs162", subject="algorithms")
    ) == ["m-b"]


def test_availability_window(seeded):
    r = seeded.mentors(
        available_after=NOW + timedelta(hours=40),
        available_before=NOW + timedelta(hours=60),
    )
    assert ids(r) == ["m-b"]
    assert seeded.mentors(available_after=NOW + timedelta(hours=100))[1] == 0


def test_order_most_slots_then_id(seeded):
    rows, _ = seeded.mentors()
    assert [x["available_slots"] for x in rows] == [2, 1, 1]


def test_empty_result(seeded):
    assert seeded.mentors(course="phys101") == ([], 0)


def test_pagination(seeded):
    p1, total = seeded.mentors(limit=2, offset=0)
    p2, _ = seeded.mentors(limit=2, offset=2)
    assert total == 3 and [x["user_id"] for x in p1 + p2] == ["m-a", "m-b", "m-c"]
    assert seeded.mentors(limit=2, offset=10)[0] == []
    assert len(seeded.mentors(limit=0)[0]) == 1  # clamped to >= 1


def test_injection_is_literal(seeded):
    assert seeded.mentors(course="'; DROP TABLE users;--") == ([], 0)
    assert seeded.conn.execute("SELECT count(*) AS n FROM users").fetchone()["n"] > 0


def test_rating_filter_is_explicitly_unsupported(seeded):
    with pytest.raises(NotImplementedError):
        seeded.mentors(min_rating=4)


def test_unknown_and_duplicate_course_rejected(db):
    db.execute("INSERT INTO users VALUES ('m','M','mentor')")
    with pytest.raises(errors.ForeignKeyViolation):
        db.execute("INSERT INTO mentor_profiles(user_id,courses) VALUES ('m','{nope}')")
    with pytest.raises(errors.UniqueViolation):
        db.execute(
            "INSERT INTO mentor_profiles(user_id,courses) VALUES ('m','{cs101,cs101}')"
        )


def test_duplicate_profile_and_course_code_rejected(db):
    db.execute("INSERT INTO users VALUES ('m','M','mentor')")
    db.execute("INSERT INTO mentor_profiles(user_id) VALUES ('m')")
    with pytest.raises(errors.UniqueViolation):
        db.execute("INSERT INTO mentor_profiles(user_id) VALUES ('m')")
    with pytest.raises(errors.UniqueViolation):
        db.execute(
            "INSERT INTO courses(code,name,level) VALUES ('cs101','dup','university')"
        )


def test_apply_on_existing_pa3_data_and_rerun(db):
    db.execute("INSERT INTO users VALUES ('l1','L','learner'),('m1','M','mentor')")
    for f in FILES:
        db.execute((MIG / f).read_text())
    assert db.execute("SELECT count(*) AS n FROM users").fetchone()["n"] == 2
