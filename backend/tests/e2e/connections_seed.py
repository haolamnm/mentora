"""Server-side seed for accepted learner–mentor connections in browser tests.

Connections are real rows now. Set ``MENTORA_BROWSER_DATABASE_URL`` (preferred) or
``DATABASE_URL`` to the disposable browser database; the demo/development databases
are explicitly refused. The server remains the only path used by the product.
"""

import os
from urllib.parse import urlsplit

import psycopg
from playwright.sync_api import BrowserContext


def _url() -> str:
    url = (
        os.getenv("MENTORA_BROWSER_DATABASE_URL")
        or os.getenv("MENTORA_E2E_DATABASE_URL")
        or os.getenv("DATABASE_URL", "")
    )
    if not url:
        raise RuntimeError(
            "Set MENTORA_BROWSER_DATABASE_URL to the disposable browser test database."
        )
    parts = urlsplit(url)
    local = parts.hostname in {"127.0.0.1", "localhost", "::1"}
    if not local and os.getenv("MENTORA_ALLOW_REMOTE_TEST_DB") != "1":
        raise RuntimeError(
            "Remote connection seeding requires MENTORA_ALLOW_REMOTE_TEST_DB=1 "
            "and a dedicated test project."
        )
    if local and parts.path in {"/postgres", "/mentora_s4", "/mentora_pa3_test", ""}:
        raise RuntimeError("Refusing to seed connections into a non-browser database.")
    return url


def accept_connections(context: BrowserContext, pairs: list[tuple[str, str]]) -> None:
    """Create accepted connections directly in the disposable test database."""
    del context  # kept in the signature so existing browser scripts stay unchanged
    with psycopg.connect(_url()) as conn:
        for learner, mentor in pairs:
            conn.execute(
                """INSERT INTO connections(learner_id,mentor_id,status,responded_at)
                VALUES (%s,%s,'accepted',now()) ON CONFLICT DO NOTHING""",
                (learner, mentor),
            )
