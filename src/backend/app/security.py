"""JWT session tokens, cookie helpers and redirect sanitising."""

from __future__ import annotations

import re
import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
from fastapi import Response

from app.config import Settings

ROLE_HOME = {"mentee": "/mentee", "mentor": "/mentor", "admin": "/admin"}
ROLE_AREAS = tuple(ROLE_HOME.values())
_CONTROL = re.compile(r"[\x00-\x1f\x7f\\]")


# --------------------------------------------------------------------------- JWT


def create_session_token(settings: Settings, *, user_id: uuid.UUID, role: str, status: str) -> str:
    now = datetime.now(UTC)
    claims = {
        "sub": str(user_id),
        "role": role,
        "status": status,
        "iat": now,
        "exp": now + timedelta(minutes=settings.jwt_ttl_minutes),
        "iss": settings.jwt_issuer,
    }
    return jwt.encode(claims, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def decode_session_token(settings: Settings, token: str) -> dict[str, Any] | None:
    """Return claims, or None if the token is invalid, tampered or expired."""
    try:
        return jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[settings.jwt_algorithm],
            issuer=settings.jwt_issuer,
            options={"require": ["sub", "exp", "iat", "iss"]},
        )
    except jwt.PyJWTError:
        return None


def sign_payload(settings: Settings, payload: dict[str, Any], ttl_minutes: int) -> str:
    """Short-lived signed blob (used for the OAuth state cookie)."""
    now = datetime.now(UTC)
    body = {**payload, "iat": now, "exp": now + timedelta(minutes=ttl_minutes), "aud": "oauth-state"}
    return jwt.encode(body, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def verify_payload(settings: Settings, token: str | None) -> dict[str, Any] | None:
    if not token:
        return None
    try:
        return jwt.decode(
            token, settings.jwt_secret, algorithms=[settings.jwt_algorithm], audience="oauth-state"
        )
    except jwt.PyJWTError:
        return None


# ----------------------------------------------------------------------- cookies


def set_session_cookie(response: Response, settings: Settings, token: str) -> None:
    response.set_cookie(
        key=settings.session_cookie_name,
        value=token,
        max_age=settings.jwt_ttl_minutes * 60,
        path="/",
        domain=settings.cookie_domain,
        secure=settings.cookie_secure,
        httponly=True,
        samesite="lax",
    )


def clear_session_cookie(response: Response, settings: Settings) -> None:
    response.delete_cookie(
        key=settings.session_cookie_name,
        path="/",
        domain=settings.cookie_domain,
        secure=settings.cookie_secure,
        httponly=True,
        samesite="lax",
    )


OAUTH_COOKIE_PATH = "/api/auth/google"


def set_oauth_cookie(response: Response, settings: Settings, value: str) -> None:
    response.set_cookie(
        key=settings.oauth_cookie_name,
        value=value,
        max_age=600,
        path=OAUTH_COOKIE_PATH,
        domain=settings.cookie_domain,
        secure=settings.cookie_secure,
        httponly=True,
        samesite="lax",
    )


def clear_oauth_cookie(response: Response, settings: Settings) -> None:
    response.delete_cookie(
        key=settings.oauth_cookie_name,
        path=OAUTH_COOKIE_PATH,
        domain=settings.cookie_domain,
        secure=settings.cookie_secure,
        httponly=True,
        samesite="lax",
    )


# --------------------------------------------------------------------- redirects


def safe_next(next_path: str | None, role: str | None = None) -> str | None:
    """Return ``next_path`` if it is a safe same-origin path for ``role``, else None.

    Rejects absolute / protocol-relative URLs, backslashes and control chars
    (open-redirect tricks), API paths, auth pages, and other roles' areas.
    """
    if not next_path or len(next_path) > 512:
        return None
    if not next_path.startswith("/") or next_path.startswith("//") or _CONTROL.search(next_path):
        return None
    path_only = next_path.split("?", 1)[0].split("#", 1)[0]
    if path_only == "/api" or path_only.startswith("/api/"):
        return None
    if path_only in ("/login", "/onboarding", "/suspended", "/forbidden"):
        return None
    if role is not None:
        for area in ROLE_AREAS:
            if (path_only == area or path_only.startswith(area + "/")) and area != ROLE_HOME.get(role):
                return None
    return next_path


def role_home(role: str) -> str:
    return ROLE_HOME.get(role, "/")
