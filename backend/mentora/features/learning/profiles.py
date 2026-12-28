"""FG1 and FG2: mentor search, teaching profiles and credential claims."""

import os
import re
import secrets
import time
import unicodedata
from collections import defaultdict, deque

from mentora.ai import adapter as ai_adapter
from mentora.core.errors import fail
from mentora.features.learning.base import LearningBase
from mentora.features.learning.repository import LearningRepository

# In memory, so it is per server process: enough to stop a stuck button or a script.
INTAKE_PER_MINUTE = 10
_intake_calls: dict[str, deque[float]] = defaultdict(deque)


def _throttle(user_id: str) -> None:
    calls, now = _intake_calls[user_id], time.monotonic()
    while calls and now - calls[0] > 60:
        calls.popleft()
    if len(calls) >= INTAKE_PER_MINUTE:
        fail(429, "intake_rate_limit", "Too many messages. Wait a minute, then retry.")
    calls.append(now)


def _gibberish(text: str) -> bool:
    """Obvious noise only; the model handles the rest. "ok" and "yes" must pass."""
    plain = unicodedata.normalize("NFD", text.lower())
    words = re.findall(
        r"[^\W\d_]+", "".join(c for c in plain if not unicodedata.combining(c))
    )
    return (
        not words
        or bool(re.search(r"(\w)\1{5}", plain))
        or any(len(w) > 25 for w in words)
        or all(len(w) > 4 and not set(w) & set("aeiouy") for w in words)
    )


_YES = re.compile(
    r"^\W*(yes|yep|yeah|yup|ok|okay|oke|sure|correct|right|exactly|confirm|approved?|"
    r"đúng|dung roi|phải|chuẩn|vâng|dạ|ừ|uh)\b"
)
_BUT = re.compile(r"\b(but|not|no|nhưng|không phải|chưa|sai)\b")


def _approves(text: str) -> bool:
    """A yes, even with extra words, unless it also corrects something."""
    plain = unicodedata.normalize("NFC", text.lower())
    return bool(_YES.search(plain)) and not _BUT.search(plain)


class ProfileService(LearningBase):
    def discover(self, user, course, subject, level, goal, limit, offset):
        with self.transaction(user) as conn:
            repo = LearningRepository(conn)
            rows = repo.mentors(course.casefold(), subject.casefold(), level)
            ranked = [self.strategy.rank(row, course, goal) for row in rows]
            ranked.sort(key=lambda row: (-row["match"]["score"], row["user_id"]))
            page = [row["user_id"] for row in ranked[offset : offset + limit]]
            cards = repo.mentor_cards(page)
        return {
            "items": [
                self.strategy.rank(cards[mentor_id], course, goal)
                for mentor_id in page
                if mentor_id in cards
            ],
            "total": len(ranked),
            "limit": limit,
            "offset": offset,
            "strategy": self.strategy.name,
        }

    def intake(self, user, body, passcode=""):
        """One chat turn that drafts a search need. Stores nothing."""
        if user["role"] != "learner":
            fail(403, "learner_required", "Only learners can use the intake chat.")
        expected = os.getenv("MENTORA_AI_DEMO_PASSCODE", "")
        if expected and not secrets.compare_digest(
            passcode.encode(), expected.encode()
        ):
            fail(403, "demo_passcode_required", "Enter the team passcode to chat.")
        _throttle(user["id"])
        if _gibberish(body.messages[-1].text):
            return {
                "reply": "I could not read that. Which subject and topic are you stuck on?",
                "ready": False,
                "goal": "",
            }
        try:
            for turn in body.messages:
                if turn.role == "learner":
                    ai_adapter.check_source(turn.text)
            turns = [turn.model_dump() for turn in body.messages]
            answer = self.provider_factory().intake(turns)
            # Nothing is approved before the learner has seen a restatement.
            asked = sum(t["role"] == "meowtor" for t in turns)
            said = turns[-1]["text"]
            # Do not ask twice: a yes settles it, and so does a third round.
            settled = answer.ready or _approves(said) or asked >= 3
            answer.ready = bool(asked and settled and answer.goal)
            return answer
        except ai_adapter.ProviderError as ex:
            if ex.code == "unsafe_source":  # e.g. "solve my homework"
                return {
                    "reply": "I can't solve it for you, but a mentor can go through it with you. Which topic is it?",
                    "ready": False,
                    "goal": "",
                }
            fail(
                ex.status,
                ex.code,
                "Meowtor cannot reply right now. Type your need in the box above.",
            )

    def profile(self, user, body):
        if user["role"] != "mentor":
            fail(403, "mentor_required", "Only mentors can publish a teaching profile.")
        with self.transaction(user) as conn:
            repo = LearningRepository(conn)
            saved = repo.save_profile(user["id"], body)
            return {**saved, "credential_status": repo.credential_status(user["id"])}

    def my_profile(self, user):
        """Owner read: unpublished fields included, because this is the editor."""
        if user["role"] != "mentor":
            fail(403, "mentor_required", "Only mentors have a teaching profile.")
        with self.transaction(user) as conn:
            repo = LearningRepository(conn)
            saved = repo.owner_profile(user["id"]) or {
                "user_id": user["id"],
                "bio": "",
                "courses": [],
                "subjects": [],
                "school_level": "",
                "published": False,
                "teaching_scope": [],
                "out_of_scope": [],
                "headline": "",
                "experience": "",
                "languages": [],
            }
            return {**saved, "credential_status": repo.credential_status(user["id"])}

    def submit_credential(self, user, body):
        """A mentor submits evidence; the decision stays with an administrator."""
        if user["role"] != "mentor":
            fail(403, "mentor_required", "Only mentors can submit credentials.")
        with self.transaction(user) as conn:
            saved = LearningRepository(conn).submit_credential(user["id"], body)
        if not saved:
            fail(
                409,
                "credential_pending",
                "That credential type is already awaiting review.",
            )
        return saved

    def my_credentials(self, user):
        if user["role"] != "mentor":
            fail(403, "mentor_required", "Only mentors have submitted credentials.")
        with self.transaction(user) as conn:
            repo = LearningRepository(conn)
            items = repo.credentials(user["id"])
            status = repo.credential_status(user["id"])
        return {"items": items, "credential_status": status}

    def public_profile(self, mentor_id, user):
        """Public-safe read: published only, and only the declared public fields."""
        with self.transaction(user) as conn:
            profile = LearningRepository(conn).public_profile(mentor_id)
        if not profile:
            fail(404, "mentor_not_found", "Mentor profile not found.")
        # A profile read has no search query; ranking still supplies the neutral
        # match envelope and the strategy's real maximum points.
        return self.strategy.rank(profile, "", "")
