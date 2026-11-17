"""Course-resource request and response contracts."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class ResourceMetadata(Contract):
    course_code: str = Field(min_length=2, max_length=20)
    title: str = Field(min_length=1, max_length=200)
    topic: str = Field(default="", max_length=200)
    week: int | None = Field(default=None, ge=1, le=52)

    @field_validator("course_code")
    @classmethod
    def normalise_course(cls, value: str) -> str:
        return value.casefold()


class ResourceRecord(Contract):
    id: UUID
    mentor_id: str
    course_code: str
    title: str
    topic: str
    week: int | None
    filename: str
    content_type: str
    size_bytes: int
    status: str
    created_at: datetime


class ResourceList(Contract):
    items: list[ResourceRecord]
    total: int


class ReportInput(Contract):
    reason: str = Field(min_length=3, max_length=1000)


class ReportRecord(Contract):
    id: UUID
    resource_id: UUID
    reporter_id: str
    reason: str
    status: str
    created_at: datetime
    resolved_at: datetime | None


class ReportQueue(Contract):
    items: list[ReportRecord]
    total: int


class ModerationInput(Contract):
    action: str = Field(pattern="^(dismiss|hide|restore|remove)$")
    reason: str = Field(min_length=3, max_length=1000)


class ModerationResult(Contract):
    resource_id: UUID
    action: str
    status: str
    reason: str
    decided_by: str
    decided_at: datetime


class CourseInput(Contract):
    code: str = Field(min_length=2, max_length=20)
    name: str = Field(min_length=2, max_length=160)
    level: str = Field(default="", max_length=80)

    @field_validator("code")
    @classmethod
    def normalise_code(cls, value: str) -> str:
        return value.casefold()


class CourseRecord(Contract):
    code: str
    name: str
    level: str
    created_at: datetime


class CourseList(Contract):
    items: list[CourseRecord]
    total: int
