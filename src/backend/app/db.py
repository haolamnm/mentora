"""Database engine/session wiring.

* PostgreSQL / Supabase: schema comes from database/migrations. Every
  transaction marks itself as ``service_role`` (same mechanism as
  002_seed_data.sql) so the RLS policies and the protect_privileged_fields()
  trigger allow the API's privileged writes (role/status change at onboarding).
* SQLite: local development and tests only; tables are created from the ORM.
"""

from __future__ import annotations

from collections.abc import Iterator

from fastapi import Request
from sqlalchemy import Engine, create_engine, event, text
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.config import Settings


def make_engine(settings: Settings) -> Engine:
    url = settings.database_url
    if settings.is_sqlite:
        kwargs: dict = {"connect_args": {"check_same_thread": False}}
        if url in ("sqlite://", "sqlite:///:memory:"):
            kwargs["poolclass"] = StaticPool
        engine = create_engine(url, **kwargs)

        @event.listens_for(engine, "connect")
        def _sqlite_fk(dbapi_conn, _record):  # pragma: no cover - trivial
            cur = dbapi_conn.cursor()
            cur.execute("PRAGMA foreign_keys=ON")
            cur.close()

        return engine
    return create_engine(url, pool_pre_ping=True)


def make_session_factory(engine: Engine) -> sessionmaker[Session]:
    factory = sessionmaker(bind=engine, expire_on_commit=False, autoflush=False)
    if engine.dialect.name == "postgresql":

        @event.listens_for(factory, "after_begin")
        def _as_service_role(_session, _txn, connection):
            connection.execute(
                text("select set_config('request.jwt.claim.role', 'service_role', true)")
            )

    return factory


def get_db(request: Request) -> Iterator[Session]:
    session: Session = request.app.state.session_factory()
    try:
        yield session
    finally:
        session.close()
