"""Supabase Auth adapter.

The browser owns the Supabase session and sends its access token as
``Authorization: Bearer …``. The backend asks Supabase to verify that token and
returns the provider-owned identity; it never trusts an id or email from a body.
"""

import json
import time
import urllib.request

from mentora.core.config import settings
from mentora.core.errors import fail

_settings_cache = {"at": 0.0, "google": False}


def configured() -> bool:
    return bool(settings.supabase_url and settings.supabase_anon_key)


def google_enabled() -> bool:
    """Whether the Supabase project has the Google provider enabled."""
    if not configured():
        return False
    now = time.time()
    if now - _settings_cache["at"] < 60:
        return bool(_settings_cache["google"])
    request = urllib.request.Request(
        f"{settings.supabase_url.rstrip('/')}/auth/v1/settings",
        headers={"apikey": settings.supabase_anon_key},
    )
    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            data = json.load(response)
        enabled = bool((data.get("external") or {}).get("google"))
    except Exception:
        enabled = False
    _settings_cache.update({"at": now, "google": enabled})
    return enabled


def supabase_user(token: str) -> dict:
    """Return Supabase's verified user claims for an access token."""
    if not configured():
        fail(503, "supabase_not_configured", "Supabase Auth is not configured.")
    request = urllib.request.Request(
        f"{settings.supabase_url.rstrip('/')}/auth/v1/user",
        headers={
            "apikey": settings.supabase_anon_key,
            "Authorization": f"Bearer {token}",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            claims = json.load(response)
    except Exception:
        fail(401, "invalid_token", "Sign in again.")
    if not isinstance(claims, dict) or not claims.get("id"):
        fail(401, "invalid_token", "Sign in again.")
    return claims
