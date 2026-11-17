"""Administrator contracts: credential queue and review decisions."""

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class QueueItem(Contract):
    id: UUID
    mentor_id: str
    mentor_name: str
    mentor_email: str | None
    kind: str
    evidence: str
    status: str
    submitted_at: datetime
    credential_status: str


class Queue(Contract):
    items: list[QueueItem]
    total: int


class DecisionInput(Contract):
    """Only an administrator reaches this; the outcome is a closed set."""

    outcome: Literal["approved", "rejected"]
    reason: str = Field(min_length=3, max_length=1000)


class Decision(Contract):
    credential_id: UUID
    mentor_id: str
    outcome: str
    reason: str
    decided_by: str
    decided_at: datetime
    credential_status: str
