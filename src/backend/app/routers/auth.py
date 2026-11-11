"""/api/auth/* — Google SSO, dev sign-in, onboarding, session introspection, logout."""

from __future__ import annotations

import secrets
import uuid

from fastapi import APIRouter, Depends, Request, Response
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.config import Settings
from app.db import get_db
from app.deps import ApiError, get_current_user, get_settings_dep
from app.models import User
from app.schemas import (
    AuthConfigOut,
    DevLoginIn,
    GoogleLoginIn,
    LoginResult,
    OnboardingIn,
    UserOut,
)
from app.security import (
    clear_oauth_cookie,
    clear_session_cookie,
    decode_session_token,
    safe_next,
    set_oauth_cookie,
    set_session_cookie,
    sign_payload,
    verify_payload,
)
from app.services import google_oauth
from app.services.auth_service import (
    Identity,
    LoginOutcome,
    complete_login,
    onboard_user,
    record_audit,
)

router = APIRouter(prefix="/api/auth", tags=["auth"])


def _login_response(response: Response, settings: Settings, outcome: LoginOutcome) -> LoginResult:
    set_session_cookie(response, settings, outcome.token)
    return LoginResult(
        user=UserOut.from_user(outcome.user),
        redirect_to=outcome.redirect_to,
        first_login=outcome.first_login,
    )


@router.get("/config", response_model=AuthConfigOut)
def auth_config(settings: Settings = Depends(get_settings_dep)) -> AuthConfigOut:
    return AuthConfigOut(
        google_enabled=settings.google_enabled,
        dev_login_enabled=settings.dev_login_enabled,
        dispute_url=settings.dispute_contact_url,
    )


# ------------------------------------------------------------ Google: code flow


@router.get("/google/start")
def google_start(
    next: str | None = None, settings: Settings = Depends(get_settings_dep)
) -> RedirectResponse:
    if not settings.google_enabled:
        return RedirectResponse(f"{settings.frontend_origin}/login?error=oauth_unavailable", 302)

    state = google_oauth.random_token()
    nonce = google_oauth.random_token()
    verifier = google_oauth.random_token(48)
    blob = sign_payload(
        settings,
        {"state": state, "nonce": nonce, "cv": verifier, "next": safe_next(next)},
        ttl_minutes=10,
    )
    resp = RedirectResponse(
        google_oauth.build_auth_url(settings, state=state, nonce=nonce, code_verifier=verifier),
        status_code=302,
    )
    set_oauth_cookie(resp, settings, blob)
    return resp


@router.get("/google/callback")
def google_callback(
    request: Request,
    code: str | None = None,
    state: str | None = None,
    error: str | None = None,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings_dep),
) -> RedirectResponse:
    def redirect(path: str) -> RedirectResponse:
        resp = RedirectResponse(f"{settings.frontend_origin}{path}", status_code=303)
        clear_oauth_cookie(resp, settings)
        return resp

    stored = verify_payload(settings, request.cookies.get(settings.oauth_cookie_name))
    if (
        error
        or not code
        or not state
        or not stored
        or not secrets.compare_digest(str(stored.get("state", "")), state)
    ):
        return redirect("/login?error=oauth_failed")

    try:
        raw = google_oauth.exchange_code(settings, code=code, code_verifier=stored["cv"])
        identity = google_oauth.verify_id_token(settings, raw, nonce=stored["nonce"])
    except google_oauth.GoogleAuthError:
        return redirect("/login?error=oauth_failed")

    try:
        outcome = complete_login(db, settings, identity, stored.get("next"))
    except ApiError as exc:
        if exc.code != "account_suspended":
            raise
        resp = redirect("/suspended")
        clear_session_cookie(resp, settings)
        return resp

    resp = redirect(outcome.redirect_to)
    set_session_cookie(resp, settings, outcome.token)
    return resp


# ------------------------------------------------- Google: ID-token (SAD 4.1)


@router.post("/google-login", response_model=LoginResult)
def google_login(
    body: GoogleLoginIn,
    response: Response,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings_dep),
) -> LoginResult:
    try:
        identity = google_oauth.verify_id_token(settings, body.credential)
    except google_oauth.GoogleAuthError as exc:
        raise ApiError(400, "oauth_failed", "Sign-in failed, please try again.") from exc
    return _login_response(response, settings, complete_login(db, settings, identity, body.next))


# ------------------------------------------------------------------ dev login


@router.post("/dev-login", response_model=LoginResult)
def dev_login(
    body: DevLoginIn,
    response: Response,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings_dep),
) -> LoginResult:
    if not settings.dev_login_enabled:
        raise ApiError(404, "not_found", "Not found.")
    identity = Identity(email=str(body.email), name=body.name, method="dev")
    return _login_response(response, settings, complete_login(db, settings, identity, body.next))


# ----------------------------------------------------------------- onboarding


@router.post("/onboarding", response_model=LoginResult)
def onboarding(
    body: OnboardingIn,
    response: Response,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings_dep),
) -> LoginResult:
    return _login_response(response, settings, onboard_user(db, settings, user, body))


# --------------------------------------------------------------- session info


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)) -> UserOut:
    return UserOut.from_user(user)


@router.post("/logout", status_code=204)
def logout(
    request: Request,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings_dep),
) -> Response:
    token = request.cookies.get(settings.session_cookie_name)
    claims = decode_session_token(settings, token) if token else None
    if claims:
        try:
            user = db.get(User, uuid.UUID(claims["sub"]))
        except ValueError:
            user = None
        if user is not None:
            record_audit(db, "auth.logout", user)
            db.commit()
    resp = Response(status_code=204)
    clear_session_cookie(resp, settings)
    return resp
