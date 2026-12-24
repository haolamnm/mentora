"""Server-owned identity. The client never chooses who it is or what it owns."""

import hashlib

from fastapi import Cookie, Header, HTTPException, Request

from mentora.core.db import db
from mentora.core.errors import fail
from mentora.core.supabase_auth import supabase_user

SESSION_COOKIE = "mentora_session"
SUSPENDED = "This account is suspended. Contact the Mentora team if you think this is a mistake."
# A Supabase user without an app row may only see onboarding endpoints.
ONBOARDING_PATHS = {
    "/api/me",
    "/api/auth/onboarding",
    "/api/auth/config",
    "/api/auth/logout",
}


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def _bearer(authorization: str | None) -> str:
    if not authorization or not authorization.lower().startswith("bearer "):
        return ""
    return authorization.split(" ", 1)[1].strip()


def _verified_email(claims: dict) -> str:
    """The provider email only when Supabase confirms it.

    Matching an app account by email is an authorization decision, so an
    unconfirmed address is dropped instead of trusted: otherwise anyone who can
    create a Supabase user with a provisioned administrator's address would be
    linked to that account and inherit its role.
    """
    if claims.get("email_confirmed_at") or claims.get("confirmed_at"):
        return claims.get("email") or ""
    return ""


def _active(user) -> dict:
    """Every signed-in request passes here, so a suspension applies at once."""
    if user["suspended_at"]:
        fail(403, "suspended", SUSPENDED)
    return user


def _pending_user(claims: dict) -> dict:
    metadata = claims.get("user_metadata") or {}
    name = (
        metadata.get("full_name")
        or metadata.get("name")
        or claims.get("email")
        or "New user"
    )
    return {
        "id": claims["id"],
        "name": str(name)[:80],
        "role": "learner",
        "email": _verified_email(claims),
        "onboarded_at": None,
        "status": "pending",
    }


def current_user(
    request: Request,
    mentora_session: str | None = Cookie(default=None),
    authorization: str | None = Header(default=None),
):
    """Resolve a Supabase access token, or the legacy demo session cookie, to a user."""
    token = _bearer(authorization)
    if token:
        claims = supabase_user(token)
        verified_email = _verified_email(claims)
        with db() as conn:
            user = conn.execute(
                "SELECT u.* FROM users u WHERE u.auth_user_id=%s OR u.id=%s",
                (claims["id"], claims["id"]),
            ).fetchone()
            if not user and verified_email:
                # One-time migration link: a Supabase-verified Google email may
                # already own a PA3/S4 app row created before Supabase Auth.
                user = conn.execute(
                    """SELECT * FROM users
                    WHERE email IS NOT NULL AND lower(email)=lower(%s)""",
                    (verified_email,),
                ).fetchone()
                if user:
                    if user["auth_user_id"] and user["auth_user_id"] != claims["id"]:
                        raise HTTPException(
                            409,
                            "This email is already linked to another sign-in.",
                        )
                    conn.execute(
                        "UPDATE users SET auth_user_id=%s WHERE id=%s",
                        (claims["id"], user["id"]),
                    )
                    user = conn.execute(
                        "SELECT * FROM users WHERE id=%s", (user["id"],)
                    ).fetchone()
        if user:
            return _active(user)
        if request.url.path in ONBOARDING_PATHS:
            return _pending_user(claims)
        raise HTTPException(
            403,
            "Finish onboarding before using Mentora.",
        )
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
    return _active(user)


def supabase_identity(
    authorization: str | None = Header(default=None),
) -> dict | None:
    """Optional Supabase identity for the onboarding endpoint."""
    token = _bearer(authorization)
    if not token:
        return None
    claims = supabase_user(token)
    metadata = claims.get("user_metadata") or {}
    name = (
        metadata.get("full_name")
        or metadata.get("name")
        or claims.get("email")
        or "New user"
    )
    return {
        "id": claims["id"],
        "email": _verified_email(claims),
        "name": str(name)[:80],
    }


def require_role(user, role: str) -> None:
    if user["role"] != role:
        raise HTTPException(403, f"Only {role}s can perform this action.")
