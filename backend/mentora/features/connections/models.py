"""Pydantic request and response schemas for mentor connections."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Person(BaseModel):
    id: str
    name: str
    avatar_url: str | None = None


class ConnectionRecord(BaseModel):
    id: str
    learner: Person
    mentor: Person
    status: Literal["pending", "accepted", "declined"]
    message: str
    course: str
    created_at: datetime
    responded_at: datetime | None = None


class ConnectionInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    mentor_id: str = Field(min_length=1, max_length=128)
    message: str = Field(default="", max_length=500)
    course: str = Field(default="", max_length=100)


class UnreadCount(BaseModel):
    unread: int
