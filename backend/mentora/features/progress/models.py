"""Progress aggregation contracts (local-only S4-28 unblock for S4-39)."""

from pydantic import BaseModel, ConfigDict


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class ProgressSummary(Contract):
    role: str
    completed_sessions: int
    study_hours: float
    topics: list[str]
    revision_assets: int
    scope: str
