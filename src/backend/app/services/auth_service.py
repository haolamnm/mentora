"""Login, onboarding and audit logic shared by Google and dev sign-in."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any, Literal
from urllib.parse import quote

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.config import Settings
from app.deps import ApiError, suspended_error
from app.models import (
    ROLE_MENTEE,
    STATUS_ACTIVE,
    STATUS_PENDING,
    STATUS_SUSPENDED,
    AccountStatus,
    AuditLog,
    Profile,
    Role,
    User,
)
from app.schemas import OnboardingIn
from app.security import create_session_token, role_home, safe_next


@dataclass(frozen=True)
class Identity:
    """A verified external identity (Google ID token claims or dev sign-in)."""

    email: str
    name: str
    method: Literal["google", "dev"]
    picture: str | None = None


@dataclass
class LoginOutcome:
    user: User
    token: str
    redirect_to: str
    first_login: bool


# ------------------------------------------------------------------ helpers


def _role_id(db: Session, code: str) -> int:
    rid = db.scalar(select(Role.id).where(Role.code == code))
    if rid is None:
        raise RuntimeError(f"role '{code}' missing - run database/migrations/002_seed_data.sql")
    return rid


def _status_id(db: Session, code: str) -> int:
    sid = db.scalar(select(AccountStatus.id).where(AccountStatus.code == code))
    if sid is None:
        raise RuntimeError(f"account_status '{code}' missing - run 002_seed_data.sql")
    return sid


def record_audit(
    db: Session,
    action: str,
    user: User,
    *,
    old_values: dict[str, Any] | None = None,
    new_values: dict[str, Any] | None = None,
    metadata: dict[str, Any] | None = None,
) -> None:
    db.add(
        AuditLog(
            actor_id=user.id,
            action=action,
            entity_type="user",
            entity_id=user.id,
            old_values=old_values,
            new_values=new_values,
            metadata_=metadata or {},
        )
    )


def issue_token(settings: Settings, user: User) -> str:
    return create_session_token(
        settings, user_id=user.id, role=user.role_code, status=user.status_code
    )


def destination_for(user: User, next_path: str | None) -> str:
    """Redirect choreography (research.md R2)."""
    if user.status_code == STATUS_SUSPENDED:
        return "/suspended"
    if user.status_code == STATUS_PENDING:
        nxt = safe_next(next_path)
        return f"/onboarding?next={quote(nxt, safe='')}" if nxt else "/onboarding"
    return safe_next(next_path, user.role_code) or role_home(user.role_code)


# -------------------------------------------------------------------- login


def find_or_create_user(db: Session, identity: Identity) -> tuple[User, bool]:
    email = identity.email.strip().lower()
    user = db.scalar(select(User).where(func.lower(User.email) == email))
    if user is not None:
        return user, False

    full_name = identity.name.strip() or email.split("@", 1)[0]
    user = User(
        email=email,
        full_name=full_name,
        # users.role_id is NOT NULL: placeholder until onboarding picks the real role.
        role_id=_role_id(db, ROLE_MENTEE),
        account_status_id=_status_id(db, STATUS_PENDING),
    )
    db.add(user)
    db.flush()
    db.refresh(user)
    record_audit(
        db,
        "auth.user_created",
        user,
        new_values={"email": email, "role": user.role_code, "status": user.status_code},
        metadata={"method": identity.method},
    )
    return user, True


def complete_login(
    db: Session, settings: Settings, identity: Identity, next_path: str | None
) -> LoginOutcome:
    """Find-or-create, block suspended accounts, audit, and mint the session token."""
    user, created = find_or_create_user(db, identity)

    if user.status_code == STATUS_SUSPENDED:
        record_audit(db, "auth.login_denied_suspended", user, metadata={"method": identity.method})
        db.commit()
        raise suspended_error(settings)

    user.last_login_at = datetime.now(UTC)
    if identity.picture and user.profile and not user.profile.avatar_url:
        user.profile.avatar_url = identity.picture
    record_audit(
        db, "auth.login", user, metadata={"method": identity.method, "first_login": created}
    )
    db.commit()
    db.refresh(user)

    return LoginOutcome(
        user=user,
        token=issue_token(settings, user),
        redirect_to=destination_for(user, next_path),
        first_login=created or user.status_code == STATUS_PENDING,
    )


# --------------------------------------------------------------- onboarding


def onboard_user(
    db: Session, settings: Settings, user: User, data: OnboardingIn
) -> LoginOutcome:
    if user.status_code != STATUS_PENDING:
        raise ApiError(409, "already_onboarded", "Your account is already set up.")

    old = {"role": user.role_code, "status": user.status_code}
    user.role_id = _role_id(db, data.role)
    user.account_status_id = _status_id(db, STATUS_ACTIVE)
    display_name = (data.display_name or user.full_name).strip() or user.full_name
    db.add(
        Profile(
            user_id=user.id,
            display_name=display_name,
            school_level=data.school_level,
            is_mentor=data.role == "mentor",
            is_verified=False,
            subjects=[],
        )
    )
    record_audit(
        db,
        "auth.onboarding_completed",
        user,
        old_values=old,
        new_values={"role": data.role, "status": STATUS_ACTIVE, "school_level": data.school_level},
    )
    db.commit()
    db.expire(user)
    db.refresh(user)

    return LoginOutcome(
        user=user,
        token=issue_token(settings, user),
        redirect_to=destination_for(user, data.next),
        first_login=False,
    )
