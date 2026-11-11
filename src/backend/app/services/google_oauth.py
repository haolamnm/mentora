"""Google OAuth 2.0 Authorization Code + PKCE flow and ID-token verification (research.md R3)."""

from __future__ import annotations

import base64
import hashlib
import secrets
from urllib.parse import urlencode

import httpx
from google.auth.exceptions import GoogleAuthError as _GoogleLibError
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token as google_id_token

from app.config import Settings
from app.services.auth_service import Identity

GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_ISSUERS = {"accounts.google.com", "https://accounts.google.com"}


class GoogleAuthError(Exception):
    """Any failure verifying a Google identity -> 400 oauth_failed."""


def random_token(nbytes: int = 32) -> str:
    return secrets.token_urlsafe(nbytes)


def pkce_challenge(verifier: str) -> str:
    digest = hashlib.sha256(verifier.encode("ascii")).digest()
    return base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")


def build_auth_url(settings: Settings, *, state: str, nonce: str, code_verifier: str) -> str:
    params = {
        "response_type": "code",
        "client_id": settings.google_client_id,
        "redirect_uri": settings.effective_google_redirect_uri,
        "scope": "openid email profile",
        "state": state,
        "nonce": nonce,
        "code_challenge": pkce_challenge(code_verifier),
        "code_challenge_method": "S256",
        "prompt": "select_account",
        "access_type": "online",
    }
    return f"{GOOGLE_AUTH_URL}?{urlencode(params)}"


def exchange_code(settings: Settings, *, code: str, code_verifier: str) -> str:
    """Exchange the authorization code for tokens; return the raw ID token."""
    try:
        resp = httpx.post(
            GOOGLE_TOKEN_URL,
            data={
                "code": code,
                "client_id": settings.google_client_id,
                "client_secret": settings.google_client_secret,
                "redirect_uri": settings.effective_google_redirect_uri,
                "grant_type": "authorization_code",
                "code_verifier": code_verifier,
            },
            timeout=10.0,
        )
    except httpx.HTTPError as exc:
        raise GoogleAuthError("token endpoint unreachable") from exc
    if resp.status_code != 200:
        raise GoogleAuthError(f"token exchange failed ({resp.status_code})")
    token = resp.json().get("id_token")
    if not token:
        raise GoogleAuthError("no id_token in token response")
    return token


def verify_id_token(settings: Settings, token: str, *, nonce: str | None = None) -> Identity:
    """Verify signature (Google certs), issuer, audience, expiry, nonce and email_verified.

    No email-domain restriction is applied (UC-01).
    """
    if not settings.google_client_id:
        raise GoogleAuthError("Google sign-in is not configured")
    try:
        claims = google_id_token.verify_oauth2_token(
            token, google_requests.Request(), audience=settings.google_client_id
        )
    except (ValueError, _GoogleLibError) as exc:
        raise GoogleAuthError("invalid Google ID token") from exc

    if claims.get("iss") not in GOOGLE_ISSUERS:
        raise GoogleAuthError("unexpected issuer")
    if nonce is not None and not secrets.compare_digest(str(claims.get("nonce", "")), nonce):
        raise GoogleAuthError("nonce mismatch")
    if not claims.get("email") or not claims.get("email_verified"):
        raise GoogleAuthError("Google account email is not verified")

    return Identity(
        email=claims["email"],
        name=claims.get("name") or claims["email"].split("@", 1)[0],
        picture=claims.get("picture"),
        method="google",
    )
