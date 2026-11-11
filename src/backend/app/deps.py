"""Auth dependencies: current user resolution and role guards."""

from __future__ import annotations

import uuid
from collections.abc import Callable

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from app.config import Settings
from app.db import get_db
from app.models import STATUS_ACTIVE, STATUS_PENDING, STATUS_SUSPENDED, User
from app.security import decode_session_token


class ApiError(Exception):
    """Error rendered as ``{code, message[, dispute_url]}``; optionally clears the session cookie."""

    def __init__(
        self,
        status_code: int,
        code: str,
        message: str,
        *,
        dispute_url: str | None = None,
        clear_session: bool = False,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.code = code
        self.message = message
        self.dispute_url = dispute_url
        self.clear_session = clear_session


def get_settings_dep(request: Request) -> Settings:
    return request.app.state.settings


def suspended_error(settings: Settings) -> ApiError:
    return ApiError(
        403,
        "account_suspended",
        "Your account is under review.",
        dispute_url=settings.dispute_contact_url,
        clear_session=True,
    )


def get_current_user(
    request: Request,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings_dep),
) -> User:
    """Resolve the session cookie to a fresh DB user (pending users allowed).

    Role and status are always re-read from the database so admin actions
    (suspension, role change) take effect on the very next request.
    """
    token = request.cookies.get(settings.session_cookie_name)
    if not token:
        raise ApiError(401, "not_authenticated", "Please sign in.")
    claims = decode_session_token(settings, token)
    user = None
    if claims:
        try:
            user = db.get(User, uuid.UUID(claims["sub"]))
        except ValueError:
            user = None
    if user is None:
        raise ApiError(401, "not_authenticated", "Your session has expired.", clear_session=True)
    if user.status_code == STATUS_SUSPENDED:
        raise suspended_error(settings)
    return user


def require_role(*roles: str) -> Callable[..., User]:
    """Dependency factory: active user whose role is one of ``roles``."""

    allowed = set(roles)

    def _guard(user: User = Depends(get_current_user)) -> User:
        if user.status_code == STATUS_PENDING:
            raise ApiError(403, "onboarding_required", "Finish onboarding first.")
        if user.status_code != STATUS_ACTIVE or user.role_code not in allowed:
            raise ApiError(403, "forbidden_role", "You don't have access to this area.")
        return user

    return _guard
