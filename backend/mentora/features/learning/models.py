"""Public learning contracts; bounds apply before persistence or provider calls."""

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class MentorProfile(Contract):
    bio: str = Field(default="", max_length=2000)
    courses: list[str] = Field(default_factory=list, max_length=20)
    subjects: list[str] = Field(default_factory=list, max_length=20)
    school_level: str = Field(default="", max_length=80)
    published: bool = False
    teaching_scope: list[str] = Field(default_factory=list, max_length=20)
    out_of_scope: list[str] = Field(default_factory=list, max_length=20)

    @field_validator("courses", "subjects")
    @classmethod
    def valid_tags(cls, values):
        if any(not value.strip() or len(value) > 100 for value in values):
            raise ValueError("Tags must contain 1–100 characters.")
        return sorted({value.strip().casefold() for value in values})

    @field_validator("teaching_scope", "out_of_scope")
    @classmethod
    def valid_scope(cls, values):
        """Free-text scope statements keep their case; duplicates are dropped."""
        cleaned = []
        for value in values:
            text = value.strip()
            if not text or len(text) > 200:
                raise ValueError("Scope items must contain 1–200 characters.")
            if text not in cleaned:
                cleaned.append(text)
        return cleaned


class Point(Contract):
    x: float = Field(ge=0, le=1, allow_inf_nan=False)
    y: float = Field(ge=0, le=1, allow_inf_nan=False)


class Stroke(Contract):
    points: list[Point] = Field(min_length=1, max_length=500)


class Whiteboard(Contract):
    strokes: list[Stroke] = Field(default_factory=list, max_length=100)


class NotesInput(Contract):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=False)

    expected_version: int = Field(ge=0)
    notes: str = Field(max_length=12000)
    whiteboard: Whiteboard = Field(default_factory=Whiteboard)


class ConsentInput(Contract):
    allowed: bool


class RevisionInput(Contract):
    request_id: UUID
    source_version: int = Field(gt=0)


class BriefInput(Contract):
    goal: str = Field(min_length=1, max_length=500)
    background: str = Field(default="", max_length=1000)
    stuck_points: str = Field(default="", max_length=1000)


class BriefRecord(BriefInput):
    booking_id: str
    updated_by: str
    updated_at: datetime


class PlanDay(Contract):
    day: int = Field(ge=1, le=3)
    task: str = Field(min_length=1, max_length=1000)


class QuizItem(Contract):
    question: str = Field(min_length=1, max_length=1000)
    answer: str = Field(min_length=1, max_length=1500)
    choices: list[str] = Field(min_length=4, max_length=4)
    correct_index: int = Field(ge=0, le=3)

    @model_validator(mode="after")
    def valid_choices(self):
        if (
            len(set(self.choices)) != 4
            or any(not s.strip() or len(s) > 1500 for s in self.choices)
            or self.answer != self.choices[self.correct_index]
        ):
            raise ValueError(
                "Use four distinct bounded choices, with answer matching the correct index."
            )
        return self


class Flashcard(Contract):
    question: str = Field(min_length=1, max_length=1000)
    answer: str = Field(min_length=1, max_length=1500)
    difficulty: Literal["easy", "medium", "hard"]


class RevisionContent(Contract):
    summary: list[str] = Field(min_length=1, max_length=8)
    plan: list[PlanDay] = Field(min_length=3, max_length=3)
    quiz: list[QuizItem] = Field(min_length=3, max_length=5)
    flashcards: list[Flashcard] = Field(min_length=3, max_length=10)

    @field_validator("summary")
    @classmethod
    def valid_summary(cls, values):
        if any(not s.strip() or len(s) > 1500 for s in values):
            raise ValueError("Summary entries must contain 1–1500 characters.")
        return [s.strip() for s in values]

    @model_validator(mode="after")
    def unique_days(self):
        if sorted(day.day for day in self.plan) != [1, 2, 3]:
            raise ValueError("Revision plan must contain days 1, 2 and 3 exactly once.")
        return self


class RelevanceSignals(Contract):
    course_points: int
    goal_points: int
    availability_points: int


class Relevance(Contract):
    strategy: str
    score: int
    label: str
    signals: RelevanceSignals
    matched_terms: list[str]
    credential_status: str


class MentorResult(Contract):
    user_id: str
    name: str
    bio: str
    courses: list[str]
    subjects: list[str]
    school_level: str
    teaching_scope: list[str]
    out_of_scope: list[str]
    available_slots: int
    credential_status: str
    rating: float | None
    review_count: int
    match: Relevance


class MentorResults(Contract):
    items: list[MentorResult]
    total: int
    limit: int
    offset: int
    strategy: str


class SavedProfile(MentorProfile):
    user_id: str
    credential_status: str


class PublicMentorProfile(Contract):
    """What any signed-in user may see. Private fields are not declared here."""

    user_id: str
    name: str
    bio: str
    courses: list[str]
    subjects: list[str]
    school_level: str
    teaching_scope: list[str]
    out_of_scope: list[str]
    available_slots: int
    credential_status: str


class CredentialInput(Contract):
    """A mentor's claim. Submitting never sets the review outcome."""

    kind: Literal["degree", "certificate", "license", "experience"]
    evidence: str = Field(min_length=3, max_length=2000)


class CredentialRecord(Contract):
    id: UUID
    mentor_id: str
    kind: str
    evidence: str
    status: str
    submitted_at: datetime
    decision_reason: str | None


class CredentialList(Contract):
    items: list[CredentialRecord]
    credential_status: str


class WorkspaceRecord(Contract):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=False)

    id: str
    booking_id: str
    current_version: int
    completed_at: datetime | None
    created_at: datetime


class SavedRevision(Contract):
    request_id: UUID
    source_version: int
    source_sha256: str
    provider: str
    model: str
    prompt_version: str
    content: RevisionContent
    created_at: datetime


class WorkspaceSnapshot(WorkspaceRecord):
    learner_id: str
    mentor_id: str
    booking_status: str
    topic: str
    study_brief: str
    notes: str
    whiteboard: Whiteboard
    consents: dict[str, bool]
    revisions: list[SavedRevision]
    synchronization: str


class WorkspaceVersion(Contract):
    """One saved snapshot in the history. Note text stays out of the list."""

    version: int
    author_id: str
    created_at: datetime
    notes_length: int
    whiteboard_strokes: int
    is_current: bool


class WorkspaceHistory(Contract):
    items: list[WorkspaceVersion]
    current_version: int
    total: int


class WorkspaceSync(Contract):
    """Cheap polling reply. Fetch the snapshot only when ``changed`` is true."""

    since_version: int
    current_version: int
    changed: bool
    completed_at: datetime | None


class ConsentResult(Contract):
    consents: dict[str, bool]
    all_consented: bool
