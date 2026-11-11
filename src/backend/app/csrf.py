"""Origin-check CSRF defence for state-changing requests (research.md R1).

Complements the SameSite=Lax session cookie: any POST/PUT/PATCH/DELETE must
come from the configured frontend origin, judged by the ``Origin`` header or,
if a browser omitted it, the ``Referer`` header. Requests with neither are
rejected, so a cross-site form or fetch can never mutate state.
"""

from __future__ import annotations

import json
from urllib.parse import urlsplit

from starlette.types import ASGIApp, Receive, Scope, Send

UNSAFE_METHODS = {"POST", "PUT", "PATCH", "DELETE"}


def _origin_of(url: str) -> str | None:
    parts = urlsplit(url)
    if not parts.scheme or not parts.netloc:
        return None
    return f"{parts.scheme}://{parts.netloc}".lower()


class OriginCheckMiddleware:
    def __init__(self, app: ASGIApp, allowed_origin: str) -> None:
        self.app = app
        self.allowed = allowed_origin.rstrip("/").lower()

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or scope["method"] not in UNSAFE_METHODS:
            await self.app(scope, receive, send)
            return

        headers = {k.decode("latin-1").lower(): v.decode("latin-1") for k, v in scope["headers"]}
        origin = headers.get("origin")
        if origin and origin != "null":
            ok = origin.rstrip("/").lower() == self.allowed
        else:
            referer = headers.get("referer")
            ok = bool(referer) and _origin_of(referer) == self.allowed

        if ok:
            await self.app(scope, receive, send)
            return

        body = json.dumps(
            {"code": "csrf_failed", "message": "Cross-site request blocked."}
        ).encode()
        await send(
            {
                "type": "http.response.start",
                "status": 403,
                "headers": [
                    (b"content-type", b"application/json"),
                    (b"content-length", str(len(body)).encode()),
                ],
            }
        )
        await send({"type": "http.response.body", "body": body})
