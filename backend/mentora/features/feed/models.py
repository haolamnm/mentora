"""Study feed contracts: posts, replies and Helpful marks."""

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

PostKind = Literal["question", "offer", "tip"]
Role = Literal["learner", "mentor", "admin"]


class Author(BaseModel):
    id: str
    name: str
    role: Role
    headline: str = ""
    avatar_url: str | None = None


class NextOpen(BaseModel):
    slot_id: str
    starts_at: datetime
    ends_at: datetime


class PostRecord(BaseModel):
    id: UUID
    kind: PostKind
    body: str
    tags: list[str]
    created_at: datetime
    author: Author
    helpful_count: int
    helped_by_me: bool
    reply_count: int
    mine: bool
    next_open: NextOpen | None = None


class FeedPage(BaseModel):
    items: list[PostRecord]
    next_before: datetime | None = None


class ReplyRecord(BaseModel):
    id: UUID
    post_id: UUID
    body: str
    created_at: datetime
    author: Author
    mine: bool


class PostInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    kind: PostKind
    body: str = Field(min_length=1, max_length=2000)
    tags: list[str] = Field(default_factory=list)

    @field_validator("tags")
    @classmethod
    def normalize_tags(cls, tags: list[str]) -> list[str]:
        cleaned: list[str] = []
        seen: set[str] = set()
        for raw in tags:
            tag = raw.strip().lstrip("#").strip()
            if not 1 <= len(tag) <= 30:
                raise ValueError("Each tag must be 1-30 characters.")
            key = tag.casefold()
            if key not in seen:
                seen.add(key)
                cleaned.append(tag)
        if len(cleaned) > 5:
            raise ValueError("Use at most 5 tags.")
        return cleaned


class ReplyInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    body: str = Field(min_length=1, max_length=1000)


class HelpfulInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    helpful: bool


class HelpfulState(BaseModel):
    helpful_count: int
    helped_by_me: bool


class Removed(BaseModel):
    removed: bool
