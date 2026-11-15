"""Adapter: external identity provider.

The browser is never trusted for identity. The server sends the authorization
code to Google over TLS, then reads the profile from Google's userinfo endpoint
with the resulting access token, so no identity claim comes from the client.
Called "Adapter" in the architecture document: one interface, a real provider and
a deterministic fake for tests.
"""

import json
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass

from mentora.core.config import settings

AUTHORIZE_URL = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN_URL = "https://oauth2.googleapis.com/token"
USERINFO_URL = "https://openidconnect.googleapis.com/v1/userinfo"
SCOPE = "openid email profile"
TIMEOUT_SECONDS = 10


class ProviderError(Exception):
    """A provider failure translated to an HTTP status and stable error code."""

    def __init__(self, code: str, status: int):
        super().__init__(code)
        self.code = code
        self.status = status


@dataclass(frozen=True)
class GoogleIdentity:
    subject: str
    email: str
    email_verified: bool
    name: str


class GoogleProvider:
    """Google OAuth 2.0 authorization-code flow with server-side token exchange."""

    name = "google"

    def __init__(
        self,
        client_id: str = "",
        client_secret: str = "",
        redirect_uri: str = "",
        opener=None,
    ):
        self.client_id = client_id
        self.client_secret = client_secret
        self.redirect_uri = redirect_uri
        self._open = opener or urllib.request.urlopen

    @property
    def configured(self) -> bool:
        return bool(self.client_id and self.client_secret and self.redirect_uri)

    def authorize_url(self, state: str) -> str:
        query = urllib.parse.urlencode(
            {
                "client_id": self.client_id,
                "redirect_uri": self.redirect_uri,
                "response_type": "code",
                "scope": SCOPE,
                "state": state,
                "prompt": "select_account",
            }
        )
        return f"{AUTHORIZE_URL}?{query}"

    def exchange(self, code: str) -> GoogleIdentity:
        """Trade the code for a token, then read the Google-owned profile."""
        if not self.configured:
            raise ProviderError("provider_not_configured", 503)
        body = urllib.parse.urlencode(
            {
                "code": code,
                "client_id": self.client_id,
                "client_secret": self.client_secret,
                "redirect_uri": self.redirect_uri,
                "grant_type": "authorization_code",
            }
        ).encode()
        token = self._request(TOKEN_URL, body)
        access_token = token.get("access_token")
        if not access_token:
            raise ProviderError("sign_in_failed", 401)
        info = self._request(USERINFO_URL, None, access_token)
        subject = str(info.get("sub") or "")
        email = str(info.get("email") or "")
        if not subject or not email:
            raise ProviderError("invalid_provider_response", 502)
        if info.get("email_verified") is False:
            raise ProviderError("email_not_verified", 403)
        name = str(info.get("name") or info.get("given_name") or email.split("@")[0])
        return GoogleIdentity(
            subject=subject,
            email=email,
            email_verified=bool(info.get("email_verified")),
            name=name.strip()[:120] or email.split("@")[0],
        )

    def _request(self, url: str, body: bytes | None, access_token: str = ""):
        headers = {"Accept": "application/json"}
        if body is not None:
            headers["Content-Type"] = "application/x-www-form-urlencoded"
        if access_token:
            headers["Authorization"] = f"Bearer {access_token}"
        request = urllib.request.Request(url, data=body, headers=headers)
        try:
            with self._open(request, timeout=TIMEOUT_SECONDS) as response:
                return json.loads(response.read().decode() or "{}")
        except urllib.error.HTTPError as ex:
            if ex.code in (400, 401, 403):
                raise ProviderError("sign_in_failed", 401) from ex
            raise ProviderError("provider_unavailable", 503) from ex
        except (urllib.error.URLError, TimeoutError, OSError, ValueError) as ex:
            raise ProviderError("provider_unavailable", 503) from ex


def configured_provider() -> GoogleProvider:
    """Build the provider from current settings so tests and env changes apply."""
    return GoogleProvider(
        client_id=settings.google_client_id,
        client_secret=settings.google_client_secret,
        redirect_uri=settings.google_redirect_uri,
    )
