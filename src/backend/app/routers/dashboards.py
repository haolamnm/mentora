"""Example role-protected endpoints demonstrating ``require_role``."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import require_role
from app.models import ROLE_ADMIN, ROLE_MENTEE, ROLE_MENTOR, AccountStatus, Role, User

router = APIRouter(prefix="/api", tags=["dashboards"])


def _name(user: User) -> str:
    return user.profile.display_name if user.profile else user.full_name


@router.get("/mentee/dashboard")
def mentee_dashboard(user: User = Depends(require_role(ROLE_MENTEE))) -> dict:
    return {
        "role": ROLE_MENTEE,
        "greeting": f"Welcome back, {_name(user)}!",
        "school_level": user.profile.school_level if user.profile else None,
        "widgets": [
            {"title": "Find a mentor", "body": "Browse verified peer mentors for your courses."},
            {"title": "Upcoming sessions", "body": "No sessions booked yet."},
            {"title": "Study streak", "body": "Start your first session to begin a streak."},
        ],
    }


@router.get("/mentor/dashboard")
def mentor_dashboard(user: User = Depends(require_role(ROLE_MENTOR))) -> dict:
    verified = bool(user.profile and user.profile.is_verified)
    return {
        "role": ROLE_MENTOR,
        "greeting": f"Welcome back, {_name(user)}!",
        "verified": verified,
        "widgets": [
            {
                "title": "Verification",
                "body": "Verified mentor" if verified else "Awaiting admin credential review.",
            },
            {"title": "Session requests", "body": "No pending requests."},
            {"title": "Resources", "body": "Upload past exams and cheat sheets for your mentees."},
        ],
    }


@router.get("/admin/overview")
def admin_overview(
    user: User = Depends(require_role(ROLE_ADMIN)), db: Session = Depends(get_db)
) -> dict:
    by_status = dict(
        db.execute(
            select(AccountStatus.code, func.count(User.id))
            .join(User, User.account_status_id == AccountStatus.id, isouter=True)
            .group_by(AccountStatus.code)
        ).all()
    )
    by_role = dict(
        db.execute(
            select(Role.code, func.count(User.id))
            .join(User, User.role_id == Role.id, isouter=True)
            .group_by(Role.code)
        ).all()
    )
    return {
        "role": ROLE_ADMIN,
        "greeting": f"Hello, {_name(user)}",
        "users_by_status": by_status,
        "users_by_role": by_role,
    }
