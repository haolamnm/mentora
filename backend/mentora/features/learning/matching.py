"""Explainable Strategy; ranking never calls an AI provider or claims credentials."""

import re
from typing import Protocol


def tokens(text: str) -> set[str]:
    return set(re.findall(r"\w+", text.casefold(), flags=re.UNICODE))


class MatchingStrategy(Protocol):
    def rank(self, profile: dict, course: str, goal: str) -> dict: ...


class StoredProfileStrategy:
    name = "stored-profile-v1"

    def rank(self, profile: dict, course: str, goal: str) -> dict:
        requested = tokens(goal)
        offered = tokens(
            " ".join([profile["bio"], *profile["courses"], *profile["subjects"]])
        )
        course_match = bool(course and course.casefold() in profile["courses"])
        overlap = sorted(requested & offered)
        goal_points = round(30 * len(overlap) / len(requested)) if requested else 0
        available = profile["available_slots"] > 0
        score = (60 if course_match else 0) + goal_points + (10 if available else 0)
        return {
            **profile,
            "match": {
                "strategy": self.name,
                "score": score,
                "label": "Profile relevance points (not a success probability)",
                "signals": {
                    "course_points": 60 if course_match else 0,
                    "goal_points": goal_points,
                    "availability_points": 10 if available else 0,
                },
                "matched_terms": overlap,
                "credential_status": profile.get("credential_status", "unverified"),
            },
        }
