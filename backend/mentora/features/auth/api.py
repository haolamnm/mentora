"""HTTP routes for sign-in, sign-out and the current user.

Two identity sources exist: Google OAuth (target product) and the synthetic demo
accounts kept behind ``MENTORA_DEMO_AUTH=1`` for local rehearsal only.
"""

from urllib.parse import urlencode

from fastapi import APIRouter, Cookie, Depends, HTTPException, Response
from fastapi.responses import RedirectResponse

from mentora.core import supabase_auth
from mentora.core.config import settings
from mentora.core.security import SESSION_COOKIE, current_user, supabase_identity
from mentora.features.auth.demo import ACCOUNTS
from mentora.features.auth.models import (
    AuthConfig,
    Login,
    OnboardingInput,
    Providers,
)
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

    @router.get("/auth/providers", response_model=Providers)
    def providers():
        return service.providers()

    @router.get("/auth/config", response_model=AuthConfig)
    def auth_config():
        """UI contract: which sign-in methods exist, with no provider secrets."""
        return {
            "google_enabled": supabase_auth.google_enabled()
            or bool(settings.google_client_id and settings.google_client_secret),
            "demo_enabled": settings.demo_auth,
            "dispute_url": None,
            "supabase_google_enabled": supabase_auth.google_enabled(),
        }

    @router.get("/auth/google/start")
    def google_start(next: str = ""):
        query = (
            next.removeprefix("/discover?") if next.startswith("/discover?") else None
        )
        return RedirectResponse(service.start(query), status_code=302)

    @router.get("/auth/google/callback")
    def google_callback(code: str = "", state: str = "", error: str = ""):
        """Browser-facing endpoint: always redirect back to the web app."""
        if error == "access_denied":
            return RedirectResponse(
                f"{settings.app_url}/login?error=access_denied", status_code=302
            )
        try:
            result = service.callback(code, state)
        except HTTPException as ex:
            code_name = (ex.detail or {}).get("code", "sign_in_failed")
            return RedirectResponse(
                f"{settings.app_url}/login?error={code_name}", status_code=302
            )
        query = result["discovery_query"]
        target = f"/discover?{query}" if query else "/learn"
        if result["kind"] == "onboarding":
            params = {"ticket": result["ticket"]}
            if query:
                params["next"] = target
            return RedirectResponse(
                f"{settings.app_url}/onboarding?{urlencode(params)}",
                status_code=302,
            )
        response = RedirectResponse(f"{settings.app_url}{target}", status_code=302)
        set_session_cookie(response, result["token"])
        return response

    @router.post("/auth/onboarding", status_code=201)
    def onboarding(
        body: OnboardingInput,
        response: Response,
        identity=Depends(supabase_identity),
    ):
        if identity:
            result = service.onboard_supabase(identity, body.role, body.display_name)
            return {
                "user": result["user"],
                "redirect_to": body.next or "/discover",
            }
        if not body.ticket:
            raise HTTPException(422, "Missing onboarding ticket or Supabase session.")
        result = service.onboard(body.ticket, body.role, body.display_name)
        set_session_cookie(response, result["token"])
        return result["user"]

    @router.post("/auth/logout")
    def auth_logout(
        response: Response, mentora_session: str | None = Cookie(default=None)
    ):
        service.logout(mentora_session)
        response.delete_cookie(SESSION_COOKIE, path="/")
        return {"ok": True}

    @router.get("/demo/accounts")
    def accounts():
        if not settings.demo_auth:
            raise HTTPException(404)
        return [{"id": a[0], "name": a[1], "role": a[2]} for a in ACCOUNTS]

    @router.post("/demo/login")
    def login(body: Login, response: Response):
        token = service.demo_login(body.user_id)
        set_session_cookie(response, token)
        return {"ok": True}

    @router.post("/logout")
    def logout(response: Response, mentora_session: str | None = Cookie(default=None)):
        service.logout(mentora_session)
        response.delete_cookie(SESSION_COOKIE, path="/")
        return {"ok": True}

    @router.get("/me")
    def me(user=Depends(current_user)):
        return service.public_user(user)

    return router
