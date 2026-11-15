"""Explainable Strategy; ranking never calls an AI provider or claims credentials.

Need-first ranking (Tri, 2026-11-15): anyone can describe what they need in their own
words, so the learner's description carries most of the score. A course code is an
optional refinement and only adds points when the learner gave one.
"""

import re
import unicodedata
from typing import Protocol

# Filler words that say nothing about the topic (English + Vietnamese, compared without accents).
STOPWORDS = {
    *"a about after always an and are at be before but by can do for from get help how i im "
    "in is it just keep learn me my need next of on or please really so still stuck that the "
    "this to tomorrow understand up want week what with".split(),
    *"ban bi can cach cho co cua duoc em giup hieu hoc khong la lam minh mot muon nao "
    "nhung o phan sao the toi va ve voi".split(),
}
NEED_POINTS = 70  # plus COURSE_POINTS when a course was requested
COURSE_POINTS = 20
AVAILABILITY_POINTS = 10
STRONG_MATCH_TERMS = (
    3  # this many shared topic words already count as a full need match
)


def fold(text: str) -> str:
    """Case- and accent-insensitive form, so "cây AVL" matches "cay avl"."""
    decomposed = unicodedata.normalize("NFD", text.casefold().replace("đ", "d"))
    return "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")


def stem(word: str) -> str:
    """Light plural folding so "rotations" matches "rotation" (no language model)."""
    return (
        word[:-1]
        if len(word) > 3 and word.endswith("s") and not word.endswith("ss")
        else word
    )


def tokens(text: str) -> set[str]:
    return {stem(word) for word in re.findall(r"\w+", fold(text), flags=re.UNICODE)}


def topic_words(text: str) -> set[str]:
    return {word for word in tokens(text) if word not in STOPWORDS and len(word) > 1}


class MatchingStrategy(Protocol):
    def rank(self, profile: dict, course: str, goal: str) -> dict: ...


class StoredProfileStrategy:
    name = "need-first-v2"

    def rank(self, profile: dict, course: str, goal: str) -> dict:
        requested = topic_words(goal)
        offered = tokens(
            " ".join(
                [
                    profile["bio"],
                    profile.get("headline", ""),
                    profile.get("experience", ""),
                    *profile["courses"],
                    *profile["subjects"],
                ]
            )
        )
        overlap = sorted(requested & offered)
        # Without a course, the need can earn the course share too, so a plain
        # description still reaches 100.
        need_max = NEED_POINTS + (0 if course else COURSE_POINTS)
        needed = min(len(requested), STRONG_MATCH_TERMS)
        need_points = round(need_max * min(1, len(overlap) / needed)) if needed else 0
        course_match = bool(course and course.casefold() in profile["courses"])
        course_points = COURSE_POINTS if course_match else 0
        available = profile["available_slots"] > 0
        availability_points = AVAILABILITY_POINTS if available else 0
        return {
            **profile,
            "match": {
                "strategy": self.name,
                "score": need_points + course_points + availability_points,
                "label": "Profile relevance points (not a success probability)",
                "signals": {
                    "goal_points": need_points,
                    "course_points": course_points,
                    "availability_points": availability_points,
                },
                "max_points": {
                    "goal": need_max,
                    "course": COURSE_POINTS if course else 0,
                    "availability": AVAILABILITY_POINTS,
                },
                "matched_terms": overlap,
                "credential_status": "not_verified_by_this_service",
            },
        }
