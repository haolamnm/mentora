"""Pydantic request/response models (contracts/auth-api.md)."""

from __future__ import annotations

import uuid
from typing import Literal

from pydantic import BaseModel, EmailStr, Field

from app.models import User

SelectableRole = Literal["mentee", "mentor"]  # admin is never self-selectable
SchoolLevel = Literal["high_school", "university"]


class UserOut(BaseModel):
    id: uuid.UUID
    email: str
    full_name: str
    role: str
    status: str
    school_level: SchoolLevel | None = None
    display_name: str | None = None
    avatar_url: str | None = None

    @classmethod
    def from_user(cls, user: User) -> "UserOut":
        profile = user.profile
        return cls(
            id=user.id,
            email=user.email,
            full_name=user.full_name,
            role=user.role_code,
            status=user.status_code,
            school_level=profile.school_level if profile else None,
            display_name=profile.display_name if profile else None,
            avatar_url=profile.avatar_url if profile else None,
        )


class LoginResult(BaseModel):
    user: UserOut
    redirect_to: str
    first_login: bool = False


class AuthConfigOut(BaseModel):
    google_enabled: bool
    dev_login_enabled: bool
    dispute_url: str


class GoogleLoginIn(BaseModel):
    credential: str = Field(min_length=10, max_length=8192)
    next: str | None = Field(default=None, max_length=512)


class DevLoginIn(BaseModel):
    email: EmailStr
    name: str = Field(min_length=1, max_length=120)
    next: str | None = Field(default=None, max_length=512)


class OnboardingIn(BaseModel):
    role: SelectableRole
    school_level: SchoolLevel
    display_name: str | None = Field(default=None, min_length=1, max_length=80)
    next: str | None = Field(default=None, max_length=512)


class ErrorOut(BaseModel):
    code: str
    message: str
    dispute_url: str | None = None
