"""Small admin CLI for local development.

    uv run python -m app.cli set-status <email> <active|pending|suspended>
    uv run python -m app.cli list-users

Stands in for the admin moderation UI (UC-11) so the suspended-account
interceptor can be demonstrated locally. Uses DATABASE_URL from .env.
"""

from __future__ import annotations

import argparse
import sys

from sqlalchemy import func, select

from app.config import get_settings
from app.db import make_engine, make_session_factory
from app.models import AccountStatus, User
from app.seed import bootstrap_sqlite
from app.services.auth_service import record_audit


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m app.cli")
    sub = parser.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("set-status", help="change a user's account status")
    s.add_argument("email")
    s.add_argument("status", choices=["active", "pending", "suspended"])
    sub.add_parser("list-users", help="list users with role and status")
    args = parser.parse_args(argv)

    settings = get_settings()
    engine = make_engine(settings)
    factory = make_session_factory(engine)
    bootstrap_sqlite(engine, factory, settings)

    with factory() as db:
        if args.cmd == "list-users":
            for u in db.scalars(select(User).order_by(User.created_at)):
                print(f"{u.email:40} {u.role_code:8} {u.status_code}")
            return 0

        user = db.scalar(select(User).where(func.lower(User.email) == args.email.lower()))
        if user is None:
            print(f"no user with email {args.email}", file=sys.stderr)
            return 1
        old = user.status_code
        user.account_status_id = db.scalar(
            select(AccountStatus.id).where(AccountStatus.code == args.status)
        )
        record_audit(
            db,
            "admin.account_status_changed",
            user,
            old_values={"status": old},
            new_values={"status": args.status},
            metadata={"via": "cli"},
        )
        db.commit()
        print(f"{user.email}: {old} -> {args.status}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
