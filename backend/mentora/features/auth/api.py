"""HTTP routes for demo sign-in, sign-out and the current user."""

import secrets

from fastapi import APIRouter, Cookie, Depends, HTTPException, Response
from pydantic import BaseModel

from mentora.core.config import settings
from mentora.core.db import db
from mentora.core.security import SESSION_COOKIE, current_user, hash_token
from mentora.features.auth.demo import ACCOUNTS

router = APIRouter(prefix="/api", tags=["Authentication"])


class Login(BaseModel):
    user_id: str


@router.get("/demo/accounts")
def accounts():
    if not settings.demo_auth:
        raise HTTPException(404)
    return [{"id": a[0], "name": a[1], "role": a[2]} for a in ACCOUNTS]


@router.post("/demo/login")
def login(body: Login, response: Response):
    if not settings.demo_auth or body.user_id not in [a[0] for a in ACCOUNTS]:
        raise HTTPException(
            403, "Demo authentication is disabled or account is invalid."
        )
    token = secrets.token_urlsafe(32)
    with db() as conn:
        conn.execute("DELETE FROM sessions WHERE expires_at <= now()")
        conn.execute(
            "INSERT INTO sessions VALUES (%s,%s,now()+interval '8 hours')",
            (hash_token(token), body.user_id),
        )
    response.set_cookie(
        SESSION_COOKIE,
        token,
        httponly=True,
        samesite="strict",
        max_age=28800,
        secure=settings.allowed_origin.startswith("https://"),
        path="/",
    )
    return {"ok": True}


@router.post("/logout")
def logout(response: Response, mentora_session: str | None = Cookie(default=None)):
    if mentora_session:
        with db() as conn:
            conn.execute(
                "DELETE FROM sessions WHERE token_hash=%s",
                (hash_token(mentora_session),),
            )
    response.delete_cookie(SESSION_COOKIE, path="/")
    return {"ok": True}


@router.get("/me")
def me(user=Depends(current_user)):
    with db() as conn:
        roles = [
            row["role"]
            for row in conn.execute(
                "SELECT role FROM user_roles WHERE user_id=%s ORDER BY role",
                (user["id"],),
            ).fetchall()
        ]
    return {**user, "roles": roles}
