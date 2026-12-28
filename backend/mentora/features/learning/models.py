"""Public learning contracts; bounds apply before persistence or provider calls."""

from datetime import datetime
from typing import Annotated, Literal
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
    # Optional on the wire: an older client that omits them preserves stored values.
    headline: str | None = Field(default=None, max_length=120)
    experience: str | None = Field(default=None, max_length=1000)
    languages: list[str] | None = Field(default=None, max_length=10)

    @field_validator("languages")
    @classmethod
    def valid_languages(cls, values):
        if values is None:
            return None
        cleaned = []
        for value in values:
            text = value.strip()
            if not text or len(text) > 60:
                raise ValueError("Languages must contain 1–60 characters.")
            if text not in cleaned:
                cleaned.append(text)
        return cleaned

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


HEX_COLOR = r"^#[0-9a-fA-F]{6}$"
ELEMENT_ID = r"^[A-Za-z0-9_-]{1,64}$"


class StrokeElement(Contract):
    id: str = Field(pattern=ELEMENT_ID)
    kind: Literal["stroke"] = "stroke"
    tool: Literal["pen", "highlighter"] = "pen"
    color: str = Field(default="#18223B", pattern=HEX_COLOR)
    width: float = Field(default=2.6, ge=1, le=24)
    points: list[Point] = Field(min_length=1, max_length=2000)


class ShapeElement(Contract):
    id: str = Field(pattern=ELEMENT_ID)
    kind: Literal["shape"] = "shape"
    shape: Literal["line", "arrow", "rect", "ellipse"]
    x1: float = Field(ge=0, le=1, allow_inf_nan=False)
    y1: float = Field(ge=0, le=1, allow_inf_nan=False)
    x2: float = Field(ge=0, le=1, allow_inf_nan=False)
    y2: float = Field(ge=0, le=1, allow_inf_nan=False)
    color: str = Field(default="#18223B", pattern=HEX_COLOR)
    width: float = Field(default=2.6, ge=1, le=24)
    fill: str | None = Field(default=None, pattern=HEX_COLOR)


class TextElement(Contract):
    id: str = Field(pattern=ELEMENT_ID)
    kind: Literal["text"] = "text"
    x: float = Field(ge=0, le=1, allow_inf_nan=False)
    y: float = Field(ge=0, le=1, allow_inf_nan=False)
    text: str = Field(max_length=2000)
    color: str = Field(default="#18223B", pattern=HEX_COLOR)
    font_size: float = Field(default=18, ge=8, le=96)


class StickyElement(Contract):
    id: str = Field(pattern=ELEMENT_ID)
    kind: Literal["sticky"] = "sticky"
    x: float = Field(ge=0, le=1, allow_inf_nan=False)
    y: float = Field(ge=0, le=1, allow_inf_nan=False)
    width: float = Field(default=0.2, ge=0.05, le=1)
    height: float = Field(default=0.14, ge=0.05, le=1)
    text: str = Field(default="", max_length=2000)
    color: str = Field(default="#FFE45C", pattern=HEX_COLOR)


Element = Annotated[
    StrokeElement | ShapeElement | TextElement | StickyElement,
    Field(discriminator="kind"),
]


class Whiteboard(Contract):
    version: Literal[2] = 2
    background: Literal["dots", "grid", "lines", "blank"] = "dots"
    elements: list[Element] = Field(default_factory=list, max_length=200)

    @model_validator(mode="before")
    @classmethod
    def legacy_strokes(cls, value):
        """Read boards saved before the v2 element model without losing ink."""
        if not isinstance(value, dict) or "elements" in value:
            return value
        strokes = value.get("strokes")
        if strokes is None:
            return value
        if not isinstance(strokes, list):
            raise ValueError("Whiteboard strokes must be a list.")
        elements = []
        for index, stroke in enumerate(strokes):
            points = stroke.get("points") if isinstance(stroke, dict) else None
            if not isinstance(points, list) or not points:
                raise ValueError("Each legacy stroke needs points.")
            elements.append(
                {
                    "id": f"legacy-{index}",
                    "kind": "stroke",
                    "tool": "pen",
                    "color": "#18223B",
                    "width": 2.6,
                    "points": points,
                }
            )
        return {
            "version": 2,
            "background": "dots",
            "elements": elements,
        }

    @model_validator(mode="after")
    def bounded_board(self):
        ids = [element.id for element in self.elements]
        if len(ids) != len(set(ids)):
            raise ValueError("Element ids must be unique.")
        points = sum(
            len(element.points)
            for element in self.elements
            if isinstance(element, StrokeElement)
        )
        if points > 20000:
            raise ValueError("The whiteboard contains too many points.")
        return self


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


class ChatTurn(Contract):
    role: Literal["learner", "meowtor"]
    text: str = Field(min_length=1, max_length=1000)


class IntakeInput(Contract):
    messages: list[ChatTurn] = Field(min_length=1, max_length=8)


class IntakeReply(Contract):
    reply: str = Field(min_length=1, max_length=1000)
    ready: bool
    goal: str = Field(default="", max_length=300)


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


class MaxPoints(Contract):
    course: int
    goal: int
    availability: int


class Relevance(Contract):
    strategy: str
    score: int
    label: str
    signals: RelevanceSignals
    max_points: MaxPoints
    matched_terms: list[str]
    credential_status: str


class TrackRecord(Contract):
    sessions_completed: int
    learners_helped: int
    returning_learners: int
    hours_taught: float
    bookings_last_30_days: int


class MentorCardDetails(Contract):
    headline: str
    experience: str
    languages: list[str]
    avatar_url: str | None = None
    member_since: datetime | None = None
    track_record: TrackRecord


class MentorResult(MentorCardDetails):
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


class PublicMentorProfile(MentorResult):
    """What any signed-in user may see. Private fields are not declared here."""


class CredentialInput(Contract):
    """A mentor's claim. Submitting never sets the review outcome."""

    kind: Literal["degree", "certificate", "license", "experience"]
    evidence: str = Field(min_length=3, max_length=1000)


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
    whiteboard_elements: int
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
