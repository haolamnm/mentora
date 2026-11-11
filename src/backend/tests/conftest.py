from __future__ import annotations

import uuid
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.config import Settings
from app.factory import create_app
from app.models import AccountStatus, AuditLog, Profile, Role, User

ORIGIN = "http://localhost:3000"
CLIENT_ID = "test-client.apps.googleusercontent.com"


def make_settings(tmp_path, **overrides) -> Settings:
    base = dict(
        _env_file=None,
        environment="test",
        database_url=f"sqlite:///{tmp_path}/test.db",
        seed_demo_users=False,
        cookie_secure=False,
        auth_dev_login_enabled=True,
        google_client_id=CLIENT_ID,
        google_client_secret="test-secret",
        jwt_secret="test-jwt-secret-that-is-definitely-long-enough",
        frontend_origin=ORIGIN,
        dispute_contact_url="mailto:review@mentora.test",
    )
    base.update(overrides)
    return Settings(**base)


@pytest.fixture
def settings(tmp_path) -> Settings:
    return make_settings(tmp_path)


@pytest.fixture
def app(settings):
    return create_app(settings)


@pytest.fixture
def client(app) -> Iterator[TestClient]:
    with TestClient(app, headers={"Origin": ORIGIN}) as c:
        yield c


@pytest.fixture
def db(app):
    with app.state.session_factory() as session:
        yield session


def dev_login(client: TestClient, email: str, name: str = "Test User", next: str | None = None):
    body = {"email": email, "name": name}
    if next is not None:
        body["next"] = next
    return client.post("/api/auth/dev-login", json=body)


@pytest.fixture
def make_user(app):
    """Insert a user directly (role/status/profile) and return its id."""

    def _make(email: str, role: str = "mentee", status: str = "active", level: str = "university"):
        with app.state.session_factory() as s:
            role_id = s.scalar(select(Role.id).where(Role.code == role))
            status_id = s.scalar(select(AccountStatus.id).where(AccountStatus.code == status))
            user = User(
                id=uuid.uuid4(),
                email=email,
                full_name=email.split("@")[0].title(),
                role_id=role_id,
                account_status_id=status_id,
            )
            s.add(user)
            s.flush()
            if status != "pending":
                s.add(
                    Profile(
                        user_id=user.id,
                        display_name=user.full_name,
                        school_level=level,
                        is_mentor=role == "mentor",
                        subjects=[],
                    )
                )
            s.commit()
            return user.id

    return _make


@pytest.fixture
def set_status(app):
    def _set(email: str, status: str) -> None:
        with app.state.session_factory() as s:
            user = s.scalar(select(User).where(User.email == email))
            user.account_status_id = s.scalar(
                select(AccountStatus.id).where(AccountStatus.code == status)
            )
            s.commit()

    return _set


@pytest.fixture
def audit_actions(app):
    def _actions(user_email: str) -> list[str]:
        with app.state.session_factory() as s:
            uid = s.scalar(select(User.id).where(User.email == user_email))
            return list(
                s.scalars(
                    select(AuditLog.action).where(AuditLog.actor_id == uid).order_by(AuditLog.id)
                )
            )

    return _actions


def set_cookie_headers(resp) -> list[str]:
    return resp.headers.get_list("set-cookie")
