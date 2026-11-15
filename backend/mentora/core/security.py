"""Server-owned identity. The client never chooses who it is or what it owns."""

import hashlib

from fastapi import Cookie, HTTPException

from mentora.core.db import db

SESSION_COOKIE = "mentora_session"


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def current_user(mentora_session: str | None = Cookie(default=None)):
    """FastAPI dependency: resolve the session cookie to a user row or 401."""
    if not mentora_session:
        raise HTTPException(401, "Select a demo account to continue.")
    with db() as conn:
        user = conn.execute(
            """SELECT u.* FROM sessions s JOIN users u ON u.id=s.user_id
            WHERE s.token_hash=%s AND s.expires_at>now()""",
            (hash_token(mentora_session),),
        ).fetchone()
    if not user:
        raise HTTPException(401, "Your session expired. Select your account again.")
    return user


def require_role(user, role: str) -> None:
    if user["role"] != role:
        raise HTTPException(403, f"Only {role}s can perform this action.")
