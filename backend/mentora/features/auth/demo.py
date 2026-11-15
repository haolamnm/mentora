"""Synthetic demo accounts and seed data. Only used when demo auth is enabled."""

from datetime import datetime, timedelta, timezone
from uuid import uuid4

ACCOUNTS = [
    ("learner-tri", "Anh Tri (demo)", "learner"),
    ("learner-minh", "Minh Tran (demo)", "learner"),
    ("mentor-hao", "Hao Lam (demo)", "mentor"),
]


def seed(conn) -> None:
    for account in ACCOUNTS:
        conn.execute(
            "INSERT INTO users VALUES (%s,%s,%s) ON CONFLICT DO NOTHING", account
        )
    conn.execute(
        """INSERT INTO mentor_profiles(user_id,bio,courses,subjects,school_level,published)
        VALUES ('mentor-hao','Synthetic mentor for data structures and AVL tree revision.',
        ARRAY['cs162'],ARRAY['computer science'],'university',true) ON CONFLICT DO NOTHING"""
    )
    # Synthetic, self-reported card details for the demo mentor (filled once, never overwritten).
    conn.execute(
        """UPDATE mentor_profiles SET headline=%s, experience=%s, languages=%s
        WHERE user_id='mentor-hao' AND headline=''""",
        (
            "Third-year computer science student (synthetic demo profile)",
            "Demo text: passed CS162 with an A, then helped classmates review trees and "
            "graphs for two semesters in study groups.",
            ["Vietnamese", "English"],
        ),
    )
    # Seed one stable future demo week only when the database is empty.
    if conn.execute("SELECT 1 FROM slots LIMIT 1").fetchone():
        return
    day = (datetime.now(timezone.utc) + timedelta(days=2)).replace(
        hour=7, minute=0, second=0, microsecond=0
    )
    for d in range(3):
        for hour in [0, 2, 4]:
            start = day + timedelta(days=d, hours=hour)
            conn.execute(
                "INSERT INTO slots(id,mentor_id,starts_at,ends_at) VALUES (%s,%s,%s,%s)",
                (str(uuid4()), "mentor-hao", start, start + timedelta(hours=1)),
            )
