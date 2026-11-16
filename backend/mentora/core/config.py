"""Process configuration read once from the environment.

``settings`` is a mutable singleton so tests can toggle values (for example
``settings.demo_auth``) without re-importing modules.
"""

import os
from dataclasses import dataclass

SESSION_HOURS = 8


@dataclass
class Settings:
    database_url: str
    demo_auth: bool
    allowed_origin: str
    app_url: str
    session_hours: int
    google_client_id: str
    google_client_secret: str
    google_redirect_uri: str
    supabase_url: str
    supabase_anon_key: str


def load() -> Settings:
    database_url = os.getenv("DATABASE_URL", "").strip()
    if not database_url:
        raise RuntimeError(
            "DATABASE_URL is not set. Copy backend/.env.example to backend/.env and "
            "paste the Supabase session-pooler connection string."
        )
    return Settings(
        database_url=database_url,
        demo_auth=os.getenv("MENTORA_DEMO_AUTH", "0") == "1",
        allowed_origin=os.getenv("MENTORA_ORIGIN", "http://127.0.0.1:3039"),
        app_url=os.getenv("MENTORA_APP_URL", "http://127.0.0.1:3039"),
        session_hours=int(os.getenv("MENTORA_SESSION_HOURS", SESSION_HOURS)),
        google_client_id=os.getenv("MENTORA_GOOGLE_CLIENT_ID", ""),
        google_client_secret=os.getenv("MENTORA_GOOGLE_CLIENT_SECRET", ""),
        google_redirect_uri=os.getenv("MENTORA_GOOGLE_REDIRECT_URI", ""),
        supabase_url=os.getenv("SUPABASE_URL", ""),
        supabase_anon_key=os.getenv("SUPABASE_ANON_KEY", ""),
    )


settings = load()
