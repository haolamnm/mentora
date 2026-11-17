"""Review and reputation contracts (local-only S4-35 unblock for S4-39)."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class ReviewInput(Contract):
    clarity_rating: int = Field(ge=1, le=5)
    patience_rating: int = Field(ge=1, le=5)
    punctuality_rating: int = Field(ge=1, le=5)
    comment: str = Field(default="", max_length=2000)


class ReviewRecord(ReviewInput):
    id: UUID
    booking_id: str
    learner_id: str
    mentor_id: str
    created_at: datetime


class EligibleReview(Contract):
    booking_id: str
    mentor_id: str
    topic: str
    mentor_name: str
    starts_at: datetime
    ends_at: datetime


class Reputation(Contract):
    mentor_id: str
    review_count: int
    clarity: float
    patience: float
    punctuality: float
    overall: float
