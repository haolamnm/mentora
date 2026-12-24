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
    db_pool: int
    demo_auth: bool
    allowed_origin: str
    app_url: str
    session_hours: int
    google_client_id: str
    google_client_secret: str
    google_redirect_uri: str
    supabase_url: str
    supabase_anon_key: str
    supabase_service_role_key: str
    supabase_storage_bucket: str
    use_supabase_storage: bool
    resource_dir: str


def load() -> Settings:
    return Settings(
        database_url=os.getenv(
            "DATABASE_URL", "postgresql://postgres@127.0.0.1:55440/mentora_s4"
        ),
        db_pool=int(os.getenv("MENTORA_DB_POOL", "0")),
        demo_auth=os.getenv("MENTORA_DEMO_AUTH", "0") == "1",
        allowed_origin=os.getenv("MENTORA_ORIGIN", "http://127.0.0.1:3039"),
        app_url=os.getenv("MENTORA_APP_URL", "http://127.0.0.1:3039"),
        session_hours=int(os.getenv("MENTORA_SESSION_HOURS", SESSION_HOURS)),
        google_client_id=os.getenv("MENTORA_GOOGLE_CLIENT_ID", ""),
        google_client_secret=os.getenv("MENTORA_GOOGLE_CLIENT_SECRET", ""),
        google_redirect_uri=os.getenv("MENTORA_GOOGLE_REDIRECT_URI", ""),
        supabase_url=os.getenv("SUPABASE_URL", ""),
        supabase_anon_key=os.getenv("SUPABASE_ANON_KEY", ""),
        supabase_service_role_key=os.getenv("SUPABASE_SERVICE_ROLE_KEY", ""),
        supabase_storage_bucket=os.getenv(
            "SUPABASE_STORAGE_BUCKET", "course-resources"
        ),
        use_supabase_storage=os.getenv("MENTORA_USE_SUPABASE_STORAGE", "0") == "1",
        resource_dir=os.getenv("MENTORA_RESOURCE_DIR", "backend/var/resources"),
    )


settings = load()
