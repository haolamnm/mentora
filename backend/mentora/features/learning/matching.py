"""Explainable Strategy; ranking never calls an AI provider or claims credentials."""

import re
from typing import Protocol


def tokens(text: str) -> set[str]:
    return set(re.findall(r"\w+", text.casefold(), flags=re.UNICODE))


class MatchingStrategy(Protocol):
    def rank(self, profile: dict, course: str, goal: str) -> dict: ...


class StoredProfileStrategy:
    name = "stored-profile-v1"
    course_max = 60
    goal_max = 30
    availability_max = 10

    def rank(self, profile: dict, course: str, goal: str) -> dict:
        requested = tokens(goal)
        offered = tokens(
            " ".join([profile["bio"], *profile["courses"], *profile["subjects"]])
        )
        course_match = bool(course and course.casefold() in profile["courses"])
        overlap = sorted(requested & offered)
        goal_points = (
            round(self.goal_max * len(overlap) / len(requested)) if requested else 0
        )
        available = profile["available_slots"] > 0
        course_points = self.course_max if course_match else 0
        availability_points = self.availability_max if available else 0
        return {
            **profile,
            "match": {
                "strategy": self.name,
                "score": course_points + goal_points + availability_points,
                "label": "Profile relevance points (not a success probability)",
                "signals": {
                    "course_points": course_points,
                    "goal_points": goal_points,
                    "availability_points": availability_points,
                },
                "max_points": {
                    "course": self.course_max,
                    "goal": self.goal_max,
                    "availability": self.availability_max,
                },
                "matched_terms": overlap,
                "credential_status": profile.get("credential_status", "unverified"),
            },
        }
