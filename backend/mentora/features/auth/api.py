"""HTTP routes for sign-in, sign-out and the current user.

Two identity sources exist: Google OAuth (target product) and the synthetic demo
accounts kept behind ``MENTORA_DEMO_AUTH=1`` for local rehearsal only.
"""

import secrets

from fastapi import APIRouter, Cookie, Depends, HTTPException, Response
from fastapi.responses import RedirectResponse

from mentora.core.config import settings
from mentora.core.db import db
from mentora.core.security import SESSION_COOKIE, current_user, hash_token
from mentora.features.auth.demo import ACCOUNTS
from mentora.features.auth.models import Login, OnboardingInput, Providers, PublicUser
from mentora.features.auth.service import AuthService


def set_session_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        SESSION_COOKIE,
        token,
        httponly=True,
        samesite="strict",
        max_age=settings.session_hours * 3600,
        # HTTPS deployments keep the cookie off plain HTTP; local demo stays usable.
        secure=settings.allowed_origin.startswith("https://"),
        path="/",
    )


def auth_router(service: AuthService) -> APIRouter:
    router = APIRouter(prefix="/api", tags=["Authentication"])

    # -- Google OAuth (target product) -------------------------------------
    @router.get("/auth/providers", response_model=Providers)
    def providers():
        return service.providers()

    @router.get("/auth/google/start")
    def google_start():
        return RedirectResponse(service.start(), status_code=302)

    @router.get("/auth/google/callback")
    def google_callback(code: str = "", state: str = ""):
        """Browser-facing endpoint: always redirect back to the web app."""
        try:
            result = service.callback(code, state)
        except HTTPException as ex:
            code_name = (ex.detail or {}).get("code", "sign_in_failed")
            return RedirectResponse(
                f"{settings.app_url}/signin?error={code_name}", status_code=302
            )
        if result["kind"] == "onboarding":
            return RedirectResponse(
                f"{settings.app_url}/signin?ticket={result['ticket']}", status_code=302
            )
        response = RedirectResponse(f"{settings.app_url}/learn", status_code=302)
        set_session_cookie(response, result["token"])
        return response

    @router.post("/auth/onboarding", response_model=PublicUser, status_code=201)
    def onboarding(body: OnboardingInput, response: Response):
        result = service.onboard(body.ticket, body.role)
        set_session_cookie(response, result["token"])
        return result["user"]

    # -- Shared session endpoints ------------------------------------------
    @router.post("/auth/logout")
    def auth_logout(
        response: Response, mentora_session: str | None = Cookie(default=None)
    ):
        service.logout(mentora_session)
        response.delete_cookie(SESSION_COOKIE, path="/")
        return {"ok": True}

    # -- Legacy demo sign-in (local rehearsal only) ------------------------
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
                "INSERT INTO sessions VALUES (%s,%s,now()+make_interval(hours=>%s))",
                (hash_token(token), body.user_id, settings.session_hours),
            )
        set_session_cookie(response, token)
        return {"ok": True}

    @router.post("/logout")
    def logout(response: Response, mentora_session: str | None = Cookie(default=None)):
        service.logout(mentora_session)
        response.delete_cookie(SESSION_COOKIE, path="/")
        return {"ok": True}

    @router.get("/me")
    def me(user=Depends(current_user)):
        return user

    return router
