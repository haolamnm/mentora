"""Public authentication contracts. Identity fields are never accepted from input."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Login(Contract):
    """Legacy demo sign-in: an account id from the server's own synthetic list."""

    user_id: str = Field(min_length=1, max_length=80)


class OnboardingInput(Contract):
    """First-time Google account chooses one of the two self-service roles.

    ``admin`` is deliberately not a valid literal: administrator rights cannot be
    self-selected during onboarding (vision document, UC-10).
    """

    ticket: str = Field(min_length=20, max_length=200)
    role: Literal["learner", "mentor"]


class PublicUser(Contract):
    id: str
    name: str
    role: str
    email: str | None = None
    onboarded: bool


class Providers(Contract):
    google: bool
    demo: bool


class SignInResult(Contract):
    """Outcome of a completed provider callback."""

    kind: Literal["session", "onboarding"]
    user: PublicUser | None = None
    ticket: str | None = None
    email: str | None = None
    display_name: str | None = None
