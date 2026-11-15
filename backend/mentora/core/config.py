"""Process configuration read once from the environment.

``settings`` is a mutable singleton so tests can toggle values (for example
``settings.demo_auth``) without re-importing modules.
"""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

# Direct uvicorn starts (tests, scripts) get the same values as scripts/dev.py.
load_dotenv(Path(__file__).resolve().parents[2] / ".env")


def _database_url(value: str) -> str:
    """Supabase requires TLS; add it when the URL omits sslmode."""
    if ("supabase.co" in value or "supabase.com" in value) and "sslmode=" not in value:
        value += ("&" if "?" in value else "?") + "sslmode=require"
    return value


@dataclass
class Settings:
    database_url: str
    demo_auth: bool
    allowed_origin: str
    db_role: str


def load() -> Settings:
    return Settings(
        database_url=_database_url(
            os.getenv(
                "DATABASE_URL", "postgresql://postgres@127.0.0.1:55440/mentora_s4"
            )
        ),
        demo_auth=os.getenv("MENTORA_DEMO_AUTH", "0") == "1",
        allowed_origin=os.getenv("MENTORA_ORIGIN", "http://127.0.0.1:3039"),
        db_role=os.getenv("MENTORA_DB_ROLE", "mentora_app"),
    )


settings = load()
