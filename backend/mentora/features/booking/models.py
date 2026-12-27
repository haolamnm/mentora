"""Request schemas (Pydantic) for the booking HTTP boundary."""

from datetime import datetime, timedelta, timezone

from pydantic import BaseModel, Field, field_validator


class BookingInput(BaseModel):
    slot_id: str
    topic: str = Field(min_length=3, max_length=160)
    notes: str = Field(default="", max_length=2000)

    @field_validator("topic")
    @classmethod
    def valid_topic(cls, value):
        value = value.strip()
        if len(value) < 3:
            raise ValueError("Enter a topic of at least 3 characters.")
        return value


class SlotInput(BaseModel):
    starts_at: datetime
    duration_minutes: int = Field(default=60, ge=30, le=120)

    @field_validator("starts_at")
    @classmethod
    def future_date(cls, value):
        if value.tzinfo is None or value <= datetime.now(timezone.utc):
            raise ValueError("Choose a future time including a timezone.")
        if value > datetime.now(timezone.utc) + timedelta(days=365):
            raise ValueError("Choose a time within the next 12 months.")
        return value
