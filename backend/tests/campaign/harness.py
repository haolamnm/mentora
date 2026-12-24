"""World, users and recording for the PA5 system-test campaign (see run.py)."""

import re
import secrets
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import uuid4

import httpx
from fakes import TestProvider

from mentora import main
from mentora.ai.adapter import ProviderError
from mentora.core.db import db
from mentora.core.security import SESSION_COOKIE, hash_token
from mentora.features.auth.provider import GoogleIdentity
from mentora.features.auth.provider import ProviderError as GoogleError

WEB = "http://127.0.0.1:3039"
HERE_ENV = Path(__file__).resolve().parents[2] / ".env"
PDF = b"%PDF-1.7\n1 0 obj\n<< /Type /Catalog >>\nendobj\n%%EOF\n"


class Mismatch(AssertionError):
    """The observed behaviour differs from the expected result."""


@dataclass(frozen=True)
class Case:
    id: str
    uc: str
    title: str
    priority: str
    source: str
    given: str
    steps: str
    expected: str
    run: Callable
    needs: str = ""


CASES: list[Case] = []


def case(id, title, priority, source, given, steps, expected, needs=""):
    """Register one test case; the decorated function returns the actual result."""

    def register(fn):
        uc = "UC-" + id.split("-")[1]
        CASES.append(
            Case(id, uc, title, priority, source, given, steps, expected, fn, needs)
        )
        return fn

    return register


def said(response) -> str:
    """The status and the message a person would read, as recorded in the report."""
    try:
        detail = response.json().get("detail", "")
    except (ValueError, AttributeError):
        detail = "" if response.is_success else response.text[:80]
    if isinstance(detail, dict):
        detail = detail.get("message", "")
    if isinstance(detail, list):
        detail = " ".join(item["msg"] for item in detail)
    return f"HTTP {response.status_code}" + (f' "{detail}"' if detail else "")


def expect(response, status: int, text: str = "") -> str:
    actual = said(response)
    if response.status_code != status or text.casefold() not in actual.casefold():
        raise Mismatch(actual)
    return actual


def check(condition, actual: str) -> str:
    if not condition:
        raise Mismatch(actual)
    return actual


class User:
    def __init__(self, id: str, name: str, role: str, token: str):
        self.id, self.name, self.role, self.token = id, name, role, token
        self.http = httpx.Client(
            base_url=WEB + "/api", cookies={SESSION_COOKIE: token}, timeout=60
        )

    def get(self, path, **kw):
        return self.http.get(path, **kw)

    def post(self, path, json=None, **kw):
        return self.http.post(path, json=json, **kw)

    def put(self, path, json=None):
        return self.http.put(path, json=json)

    def delete(self, path):
        return self.http.delete(path)


class ScriptedProvider(TestProvider):
    """Deterministic stand-in for Gemini whose failures a case can choose."""

    def __init__(self):
        super().__init__()
        self.failure: Exception | None = None
        self.output = None
        self.seconds = 0

    def generate(self, notes):
        time.sleep(self.seconds)
        content = super().generate(notes)
        if self.failure:
            raise self.failure
        return self.output if self.output is not None else content


class FakeGoogle:
    """Google's consent screen, answered at once with ``identity`` or a refusal."""

    name = "google"
    configured = True

    def __init__(self):
        self.identity: GoogleIdentity | None = None

    def authorize_url(self, state):
        answer = "code=test-code" if self.identity else "error=access_denied"
        return f"{WEB}/api/auth/google/callback?{answer}&state={state}"

    def exchange(self, code):
        if not self.identity:  # Google answers a refused or empty code with an error
            raise GoogleError("sign_in_failed", 401)
        return self.identity


@dataclass
class World:
    browser: object = None
    shots: Path | None = None
    ai: ScriptedProvider = field(default_factory=ScriptedProvider)
    google: FakeGoogle = field(default_factory=FakeGoogle)

    def sql(self, query, params=()):
        with db() as conn:
            cursor = conn.execute(query, params)
            return cursor.fetchall() if cursor.description else []

    def token(self, user_id: str, hours: int = 1) -> str:
        token = secrets.token_urlsafe(32)
        self.sql(
            "INSERT INTO sessions(token_hash,user_id,expires_at) VALUES (%s,%s,now()+make_interval(hours=>%s))",
            (hash_token(token), user_id, hours),
        )
        return token

    def user(self, role: str = "learner", name: str = "") -> User:
        id = f"{role}-{uuid4().hex[:8]}"
        name = name or f"{role.title()} {id[-4:]}"
        self.sql(
            "INSERT INTO users(id,name,role,email,onboarded_at) VALUES (%s,%s,%s,%s,now())",
            (id, name, role, f"{id}@example.test"),
        )
        return User(id, name, role, self.token(id))

    def mentor(self, name: str = "", **profile) -> User:
        mentor = self.user("mentor", name)
        body = {
            "bio": "Helps with AVL trees.",
            "courses": ["cs162"],
            "subjects": ["computer science"],
            "school_level": "university",
            "published": True,
        } | profile
        assert mentor.put("/mentors/me/profile", body).status_code == 200
        return mentor

    def connect(self, learner: User, mentor: User) -> str:
        made = learner.post("/connections", {"mentor_id": mentor.id}).json()
        assert mentor.post(f"/connections/{made['id']}/accept").status_code == 200
        return made["id"]

    def pair(self) -> tuple[User, User]:
        learner, mentor = self.user(), self.mentor()
        self.connect(learner, mentor)
        return learner, mentor

    def slot(self, mentor: User, hours: float = 48, minutes: int = 60) -> str:
        starts = datetime.now(timezone.utc) + timedelta(hours=hours)
        made = mentor.post(
            "/slots", {"starts_at": starts.isoformat(), "duration_minutes": minutes}
        )
        assert made.status_code == 201, made.text
        return made.json()["id"]

    def booked(self, topic: str = "AVL rotations"):
        """A connected pair with one confirmed booking and its study room."""
        learner, mentor = self.pair()
        slot = self.slot(mentor)
        assert learner.post(f"/slots/{slot}/hold").status_code == 200
        made = learner.post("/bookings", {"slot_id": slot, "topic": topic}).json()
        return learner, mentor, made["id"], made["workspace_id"]

    def completed(self, notes: str = "AVL rotations keep balance factors in -1..1."):
        learner, mentor, booking, room = self.booked()
        assert self.save(learner, room, 0, notes).status_code == 200
        assert mentor.post(f"/workspaces/{room}/complete").status_code == 200
        return learner, mentor, booking, room

    def save(self, user, room, version, notes, elements=()):
        board = {"version": 2, "background": "dots", "elements": list(elements)}
        return user.put(
            f"/workspaces/{room}/notes",
            {"expected_version": version, "notes": notes, "whiteboard": board},
        )

    def agreed(self, notes: str = "AVL rotations keep balance factors in -1..1."):
        learner, mentor, booking, room = self.completed(notes)
        for person in (learner, mentor):
            person.put(f"/workspaces/{room}/ai-consent", {"allowed": True})
        return learner, mentor, booking, room

    def revise(self, user, room, version=1, request_id=None):
        return user.post(
            f"/workspaces/{room}/revisions",
            {"request_id": request_id or str(uuid4()), "source_version": version},
        )

    def upload(self, mentor, name="Week 3 notes.pdf", content=PDF, **fields):
        data = {"course_code": "cs162", "title": "AVL cheat sheet", "week": "3"}
        return mentor.http.post(
            "/resources",
            data=data | fields,
            files={"file": (name, content, "application/pdf")},
        )

    def page(self, user: User | None = None, width: int = 1280):
        """A separate browser, signed in as ``user`` when one is given."""
        context = self.browser.new_context(viewport={"width": width, "height": 900})
        context.set_default_timeout(8000)
        if user:
            context.add_cookies(
                [{"name": SESSION_COOKIE, "value": user.token, "url": WEB}]
            )
        return context.new_page()

    def shot(self, page, name: str) -> None:
        if self.shots:
            page.screenshot(path=self.shots / f"{name}.png")


def outage() -> ProviderError:
    return ProviderError("provider_unavailable")


def execute(world: World, item: Case) -> dict:
    """Run one case. An unexpected exception is a failure, never a skip."""
    world.ai = ScriptedProvider()
    main.learning.provider_factory = lambda: world.ai
    started = time.monotonic()
    try:
        status, actual = "Pass", item.run(world)
    except Mismatch as ex:
        status, actual = "Fail", str(ex)
    except Exception as ex:  # noqa: BLE001 - recorded as the actual result
        status, actual = "Fail", f"{type(ex).__name__}: {ex}"
    for context in list(world.browser.contexts):
        context.close()
    actual = re.sub(r"\s+", " ", actual)[:300]
    return {
        "id": item.id,
        "status": status,
        "actual": actual,
        "at": datetime.now(timezone(timedelta(hours=7))).strftime("%Y-%m-%d %H:%M:%S"),
        "seconds": round(time.monotonic() - started, 2),
    }
