"""Prepare a fresh database for the final demo, then start the product on it.

    uv run --project backend python scripts/demo_day.py            # prepare and start
    uv run --project backend python scripts/demo_day.py --prepare  # prepare only

Only the database ``mentora_demo_day`` is deleted and created again; the normal local
database is not touched. All people are invented. Everything except the profiles goes
through the same services as in the product, so its rules apply to the demo data too.
"""

import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone

from _common import DB_URL, ROOT, start_database

NAME = "mentora_demo_day"
URL = DB_URL.rsplit("/", 1)[0] + "/" + NAME

MENTORS = [
    # id, name, headline, courses, subjects, biography, experience
    ("mentor-hao", "Hao Lam (demo)", "Final-year student, data structures", ["cs162"], ["avl trees", "computer science"],
     "I explain AVL trees and heaps with drawings, then you try one yourself.", "Two years of helping first-year students."),
    ("demo-linh", "Linh Nguyen (demo)", "Third-year student, algorithms", ["cs162", "cs163"], ["graphs", "recursion"],
     "Recursion and graph algorithms, step by step, from the notes of your course.", "Lab assistant for one semester."),
    ("demo-quan", "Quan Pham (demo)", "Mathematics student", ["mth251"], ["calculus", "integrals"],
     "Limits, derivatives and integrals for the midterm, with past exercises.", ""),
    ("demo-vy", "Vy Tran (demo)", "English major", [], ["ielts speaking", "academic writing"],
     "IELTS speaking practice with short feedback after every answer.", "Speaking club organiser."),
]  # fmt: skip
POSTS = [
    ("learner-minh", "question", "When do I need a double rotation in an AVL tree, and when is a single one enough?", ["cs162", "avl"]),
    ("demo-linh", "tip", "Draw the tree after every insertion. Most mistakes come from skipping one step.", ["cs162"]),
    ("demo-vy", "offer", "I have open times for IELTS speaking this weekend.", ["ielts"]),
]  # fmt: skip


def recreate() -> None:
    import psycopg

    with psycopg.connect(DB_URL.rsplit("/", 1)[0] + "/postgres", autocommit=True) as conn:
        conn.execute(f"DROP DATABASE IF EXISTS {NAME} WITH (FORCE)")
        conn.execute(f"CREATE DATABASE {NAME}")


def prepare() -> None:
    os.environ |= {"DATABASE_URL": URL, "MENTORA_DEMO_AUTH": "1"}
    sys.path.insert(0, str(ROOT / "backend"))
    from mentora import main as app
    from mentora.core.db import db
    from mentora.features.booking.models import BookingInput, SlotInput
    from mentora.features.connections.models import ConnectionInput
    from mentora.features.feed.models import PostInput
    from mentora.features.learning.models import CredentialInput, NotesInput
    from mentora.features.reviews.models import ReviewInput

    app.initialize()
    with db() as conn:
        for id, name, headline, courses, subjects, bio, experience in MENTORS:
            conn.execute(
                "INSERT INTO users(id,name,role,onboarded_at) VALUES (%s,%s,'mentor',now()) ON CONFLICT DO NOTHING", (id, name)
            )
            conn.execute(
                """INSERT INTO mentor_profiles(user_id,headline,bio,experience,courses,subjects,languages,school_level,published)
                VALUES (%s,%s,%s,%s,%s,%s,%s,'university',true)
                ON CONFLICT (user_id) DO UPDATE SET headline=excluded.headline, bio=excluded.bio, experience=excluded.experience,
                 subjects=excluded.subjects, languages=excluded.languages""",
                (id, headline, bio, experience, courses, subjects, ["Vietnamese", "English"]),
            )
        people = {row["id"]: row for row in conn.execute("SELECT * FROM users")}
    admin, learner, mentor = people["admin-demo"], people["learner-minh"], people["mentor-hao"]

    # Grades: one mentor is checked, one still waits, so the administrator has work to show.
    for id, evidence in (("mentor-hao", "Transcript: CS162, grade 9.5"), ("demo-linh", "Transcript: CS163, grade 9.0")):
        app.learning.submit_credential(people[id], CredentialInput(kind="degree", evidence=evidence))
    waiting = next(c for c in app.admin.queue(admin)["items"] if c["mentor_id"] == "mentor-hao")
    app.admin.decide(admin, waiting["id"], "approved", "The transcript matches the claim.")

    # Open times next week for the other mentors (mentor-hao has nine from the normal seed).
    monday = datetime.now(timezone.utc).replace(hour=12, minute=0, second=0, microsecond=0) + timedelta(days=2)
    for id in ("demo-linh", "demo-quan", "demo-vy"):
        for day in range(3):
            app.booking.publish_slot(people[id], SlotInput(starts_at=monday + timedelta(days=day), duration_minutes=60))

    # learner-minh knows mentor-hao: one finished, reviewed session, and one room for the refused AI request.
    # learner-tri starts without connections, because the demo shows the first request.
    asked, _ = app.connections.request_connection(learner, ConnectionInput(mentor_id="mentor-hao"))
    app.connections.respond_connection(mentor, asked["id"], True)
    for topic, notes in (
        ("AVL rotations", "AVL trees keep the balance factor between -1 and 1. A left-right case needs two rotations."),
        ("Homework question (AI refuses)", "Giải giúp em bài tập về nhà số 3"),
    ):
        slot = next(s for s in app.booking.list_slots(learner) if s["state"] == "available" and s["mentor_id"] == "mentor-hao")
        app.booking.hold_slot(learner, slot["id"])
        booking = app.booking.confirm_booking(learner, BookingInput(slot_id=slot["id"], topic=topic))
        room = app.learning.open_booking(booking["id"], learner)["id"]
        app.learning.save(room, mentor, NotesInput(expected_version=0, notes=notes))
        app.learning.complete(room, learner)
        for person in (learner, mentor):
            app.learning.consent(room, person, True)
        if topic == "AVL rotations":
            rating = ReviewInput(
                clarity_rating=5, patience_rating=5, punctuality_rating=4, comment="The drawings helped me a lot."
            )
            app.reviews.create(learner, booking["id"], rating)

    for author, kind, body, tags in POSTS:
        app.feed.create_post(people[author], PostInput(kind=kind, body=body, tags=tags))


def main() -> int:
    start_database()
    recreate()
    prepare()
    print(f"{NAME} is ready: 4 mentors, 2 finished sessions, 1 waiting credential, 3 posts.")
    if "--prepare" in sys.argv:
        return 0
    return subprocess.call([sys.executable, str(ROOT / "scripts/dev.py")], env={**os.environ, "DATABASE_URL": URL})


if __name__ == "__main__":
    raise SystemExit(main())
