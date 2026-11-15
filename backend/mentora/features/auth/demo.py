"""Synthetic demo accounts and seed data. Only used when demo auth is enabled."""

from datetime import datetime, timedelta, timezone
from uuid import uuid4

ACCOUNTS = [
    ("learner-tri", "Anh Tri (demo)", "learner", "Anh Tri"),
    ("learner-minh", "Minh Tran (demo)", "learner", "Minh Tran"),
    ("mentor-hao", "Hao Lam (demo)", "mentor", "Hao Lam"),
]


def seed(conn) -> None:
    for account in ACCOUNTS:
        conn.execute(
            """INSERT INTO users(id,name,role,email,full_name) VALUES (%s,%s,%s,%s,%s)
            ON CONFLICT (id) DO UPDATE SET email=excluded.email,full_name=excluded.full_name""",
            (*account, f"{account[0]}@mentora.local"),
        )
    conn.execute(
        """INSERT INTO mentor_profiles(user_id,bio,courses,subjects,school_level,published,
        course_code,hourly_rate,rating_avg,is_verified)
        VALUES ('mentor-hao','Synthetic mentor for data structures and AVL tree revision.',
        ARRAY['cs162'],ARRAY['computer science'],'university',true,'cs162',12.00,4.50,true)
        ON CONFLICT (user_id) DO NOTHING"""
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
