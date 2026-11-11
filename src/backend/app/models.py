"""SQLAlchemy ORM models mirroring database/migrations/001_initial_schema.sql.

PostgreSQL/Supabase tables are created by the team migrations, not by these
models. The SQLite variants exist only so the API can run and be tested
locally without a Postgres server.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import (
    JSON,
    BigInteger,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    SmallInteger,
    Text,
    Uuid,
    func,
)
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

SmallId = SmallInteger().with_variant(Integer, "sqlite")
BigId = BigInteger().with_variant(Integer, "sqlite")
JsonB = JSON().with_variant(JSONB, "postgresql")
TextArray = JSON().with_variant(ARRAY(Text), "postgresql")

ROLE_MENTEE = "mentee"
ROLE_MENTOR = "mentor"
ROLE_ADMIN = "admin"
STATUS_ACTIVE = "active"
STATUS_PENDING = "pending"
STATUS_SUSPENDED = "suspended"


class Base(DeclarativeBase):
    pass


class Role(Base):
    __tablename__ = "roles"

    id: Mapped[int] = mapped_column(SmallId, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(Text, unique=True, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)


class AccountStatus(Base):
    __tablename__ = "account_status"

    id: Mapped[int] = mapped_column(SmallId, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(Text, unique=True, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("trim(email) <> ''", name="users_email_not_blank"),
        CheckConstraint("trim(full_name) <> ''", name="users_full_name_not_blank"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    email: Mapped[str] = mapped_column(Text, nullable=False)
    student_id: Mapped[str | None] = mapped_column(Text)
    full_name: Mapped[str] = mapped_column(Text, nullable=False)
    role_id: Mapped[int] = mapped_column(SmallId, ForeignKey("roles.id"), nullable=False)
    account_status_id: Mapped[int] = mapped_column(
        SmallId, ForeignKey("account_status.id"), nullable=False
    )
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    role: Mapped[Role] = relationship(lazy="joined")
    account_status: Mapped[AccountStatus] = relationship(lazy="joined")
    profile: Mapped["Profile | None"] = relationship(
        back_populates="user", uselist=False, lazy="joined"
    )

    @property
    def role_code(self) -> str:
        return self.role.code

    @property
    def status_code(self) -> str:
        return self.account_status.code


# Case-insensitive email uniqueness, as in the migration's users_email_lower_uidx.
Index("users_email_lower_uidx", func.lower(User.email), unique=True)


class Profile(Base):
    __tablename__ = "profiles"
    __table_args__ = (
        CheckConstraint("trim(display_name) <> ''", name="profiles_display_name_not_blank"),
        CheckConstraint(
            "school_level IN ('high_school', 'university')", name="profiles_school_level_valid"
        ),
        CheckConstraint(
            "hourly_rate IS NULL OR hourly_rate >= 0", name="profiles_hourly_rate_valid"
        ),
        CheckConstraint("is_verified = false OR is_mentor = true", name="profiles_verified_mentor"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    display_name: Mapped[str] = mapped_column(Text, nullable=False)
    school_level: Mapped[str] = mapped_column(Text, nullable=False)
    school_name: Mapped[str | None] = mapped_column(Text)
    bio: Mapped[str | None] = mapped_column(Text)
    subjects: Mapped[list[str]] = mapped_column(TextArray, nullable=False, default=list)
    is_mentor: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    is_verified: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    hourly_rate: Mapped[float | None] = mapped_column(Numeric(10, 2))
    avatar_url: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    user: Mapped[User] = relationship(back_populates="profile")


class AuditLog(Base):
    __tablename__ = "audit_logs"
    __table_args__ = (
        CheckConstraint("trim(action) <> ''", name="audit_logs_action_not_blank"),
        CheckConstraint("trim(entity_type) <> ''", name="audit_logs_entity_type_not_blank"),
    )

    id: Mapped[int] = mapped_column(BigId, primary_key=True, autoincrement=True)
    actor_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid, ForeignKey("users.id", ondelete="SET NULL")
    )
    action: Mapped[str] = mapped_column(Text, nullable=False)
    entity_type: Mapped[str] = mapped_column(Text, nullable=False)
    entity_id: Mapped[uuid.UUID | None] = mapped_column(Uuid)
    old_values: Mapped[dict[str, Any] | None] = mapped_column(JsonB)
    new_values: Mapped[dict[str, Any] | None] = mapped_column(JsonB)
    metadata_: Mapped[dict[str, Any]] = mapped_column(
        "metadata", JsonB, nullable=False, default=dict
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
