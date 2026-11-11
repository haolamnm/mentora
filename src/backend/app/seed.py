"""Local (SQLite) bootstrap: create tables, seed lookups and demo accounts.

Lookup rows match database/migrations/002_seed_data.sql. Demo users reuse the
team seed identities plus one suspended account for exercising the
suspended-account interceptor. Never runs against PostgreSQL.
"""

from __future__ import annotations

import uuid

from sqlalchemy import Engine, func, select
from sqlalchemy.orm import Session, sessionmaker

from app.config import Settings
from app.models import AccountStatus, Base, Profile, Role, User

ROLES = [
    ("mentee", "Learner seeking peer mentorship"),
    ("mentor", "Peer tutor offering mentorship"),
    ("admin", "Platform administrator"),
]
STATUSES = [
    ("active", "Account can sign in and use the platform"),
    ("pending", "Account is awaiting onboarding"),
    ("suspended", "Account access is disabled"),
]
# (id, email, full_name, role, status, school_level)
DEMO_USERS = [
    ("00000000-0000-4000-8000-000000000001", "minh.tran.demo@gmail.com", "Minh Tran", "mentee", "active", "high_school"),
    ("00000000-0000-4000-8000-000000000002", "an.pham.demo@gmail.com", "An Pham", "mentee", "active", "university"),
    ("00000000-0000-4000-8000-000000000003", "linh.nguyen.demo@gmail.com", "Linh Nguyen", "mentor", "active", "university"),
    ("00000000-0000-4000-8000-000000000004", "thao.le.admin@example.com", "Thao Le", "admin", "active", "university"),
    ("00000000-0000-4000-8000-000000000005", "suspended.demo@example.com", "Sam Suspended", "mentee", "suspended", "high_school"),
]


def seed_lookups(session: Session) -> None:
    for model, rows in ((Role, ROLES), (AccountStatus, STATUSES)):
        existing = set(session.scalars(select(model.code)))
        for code, description in rows:
            if code not in existing:
                session.add(model(code=code, description=description))
    session.commit()


def seed_demo_users(session: Session) -> None:
    roles = {r.code: r.id for r in session.scalars(select(Role))}
    statuses = {s.code: s.id for s in session.scalars(select(AccountStatus))}
    for uid, email, name, role, status, level in DEMO_USERS:
        if session.scalar(select(User.id).where(func.lower(User.email) == email)):
            continue
        user = User(
            id=uuid.UUID(uid),
            email=email,
            full_name=name,
            role_id=roles[role],
            account_status_id=statuses[status],
        )
        session.add(user)
        session.flush()
        session.add(
            Profile(
                user_id=user.id,
                display_name=name,
                school_level=level,
                is_mentor=role == "mentor",
                is_verified=role == "mentor",
                subjects=[],
            )
        )
    session.commit()


def bootstrap_sqlite(engine: Engine, factory: sessionmaker[Session], settings: Settings) -> None:
    if not (settings.is_sqlite and settings.db_bootstrap):
        return
    Base.metadata.create_all(engine)
    with factory() as session:
        seed_lookups(session)
        if settings.seed_demo_users:
            seed_demo_users(session)
