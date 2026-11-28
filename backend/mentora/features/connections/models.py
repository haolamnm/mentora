"""Real mentor connections contracts (FG2/FG3, specs/008-mentor-connections)."""

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class ConnectionInput(Contract):
    mentor_id: str = Field(min_length=1, max_length=80)
    message: str = Field(default="", max_length=500)
    course: str = Field(default="", max_length=100)


class Person(Contract):
    id: str
    name: str
    avatar_url: str | None = None


class ConnectionRecord(Contract):
    id: UUID
    learner: Person
    mentor: Person
    status: Literal["pending", "accepted", "declined"]
    message: str
    course: str
    created_at: datetime
    responded_at: datetime | None
