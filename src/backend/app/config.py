"""Application settings loaded from environment variables / `.env` (pydantic-settings)."""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

DEV_ENVIRONMENTS = {"development", "test"}
DEV_DEFAULT_SECRET = "dev-only-insecure-secret-change-me-please-32+"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    environment: Literal["development", "test", "staging", "production"] = "development"

    # Database: Supabase Postgres in prod (postgresql+psycopg://...), SQLite locally.
    database_url: str = "sqlite:///./mentora_dev.db"
    # Create tables from ORM models + seed lookups. Only honoured for SQLite;
    # PostgreSQL schemas come from database/migrations.
    db_bootstrap: bool = True
    seed_demo_users: bool = True

    # Google OAuth 2.0 client (Web application type)
    google_client_id: str = ""
    google_client_secret: str = ""
    # Defaults to {frontend_origin}/api/auth/google/callback (same-origin via Next rewrite)
    google_redirect_uri: str = ""

    # Session JWT
    jwt_secret: str = DEV_DEFAULT_SECRET
    jwt_algorithm: Literal["HS256"] = "HS256"
    jwt_ttl_minutes: int = Field(default=60, ge=5, le=24 * 60)
    jwt_issuer: str = "mentora-api"

    # Cookies
    session_cookie_name: str = "mentora_session"
    oauth_cookie_name: str = "mentora_oauth"
    cookie_secure: bool = True
    cookie_domain: str | None = None

    # Browser-facing origin of the Next.js app (CORS + CSRF Origin check)
    frontend_origin: str = "http://localhost:3000"

    dispute_contact_url: str = (
        "mailto:support@mentora.app?subject=Account%20review%20request"
    )

    auth_dev_login_enabled: bool = False

    @model_validator(mode="after")
    def _guard_production(self) -> "Settings":
        if self.environment == "production" and self.auth_dev_login_enabled:
            raise ValueError("AUTH_DEV_LOGIN_ENABLED must never be true in production")
        if self.environment not in DEV_ENVIRONMENTS:
            if self.jwt_secret == DEV_DEFAULT_SECRET or len(self.jwt_secret) < 32:
                raise ValueError("JWT_SECRET must be set to a random value of at least 32 characters")
            if not self.cookie_secure:
                raise ValueError("COOKIE_SECURE must be true outside development")
        self.frontend_origin = self.frontend_origin.rstrip("/")
        return self

    @property
    def dev_login_enabled(self) -> bool:
        return self.auth_dev_login_enabled and self.environment != "production"

    @property
    def google_enabled(self) -> bool:
        return bool(self.google_client_id and self.google_client_secret)

    @property
    def effective_google_redirect_uri(self) -> str:
        return self.google_redirect_uri or f"{self.frontend_origin}/api/auth/google/callback"

    @property
    def is_sqlite(self) -> bool:
        return self.database_url.startswith("sqlite")


@lru_cache
def get_settings() -> Settings:
    return Settings()
