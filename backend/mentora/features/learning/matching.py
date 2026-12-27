"""Explainable Strategy; ranking never calls an AI provider or claims credentials."""

import re
import unicodedata
from functools import lru_cache
from typing import NamedTuple, Protocol

# Words that say nothing about a subject. Without this list "for" or "my" in a need
# would count as something the mentor covers. Written without accents.
STOPWORDS = frozenset(
    """a an and are at be before after about but by can did do does for from get getting
    help how i im in is it me my need not of on or our please so that the these this those
    to want we what when which who why with without you your
    bai biet cach can cho co cua duoc em gi giup hoc khong la lam lop minh mot muon nao
    nhung o on ra sao thi toi trong truoc va ve voi""".split()
)

# Vietnamese study terms and the English words a profile may use for them.
VIETNAMESE = {
    "cấu trúc dữ liệu": ("data structures",),
    "cơ sở dữ liệu": ("databases", "sql"),
    "mạng máy tính": ("networks", "networking"),
    "khoa học máy tính": ("computer science",),
    "thuật toán": ("algorithms",),
    "giải thuật": ("algorithms",),
    "lập trình": ("programming", "coding", "computer science"),
    "đệ quy": ("recursion", "recursive"),
    "đồ thị": ("graphs",),
    "cây": ("trees",),
    "đạo hàm": ("derivatives", "calculus"),
    "tích phân": ("integrals", "calculus"),
    "giới hạn": ("limits", "calculus"),
    "giải tích": ("calculus",),
    "đại số": ("algebra",),
    "hình học": ("geometry",),
    "xác suất": ("probability", "statistics"),
    "thống kê": ("statistics",),
    "toán": ("mathematics", "math", "maths"),
    "vật lý": ("physics",),
    "hóa học": ("chemistry",),
    "sinh học": ("biology",),
    "tiếng anh": ("english", "ielts"),
    "luyện nói": ("speaking",),
    "viết luận": ("essays", "writing"),
}


def fold(word: str) -> str:
    """Lower case, no accents, light plural folding (same rule as ``fit-reasons.ts``)."""
    plain = unicodedata.normalize("NFD", word.casefold().replace("đ", "d"))
    plain = "".join(c for c in plain if unicodedata.category(c) != "Mn")
    plural = len(plain) > 3 and plain.endswith("s") and not plain.endswith("ss")
    return plain[:-1] if plural else plain


class Term(NamedTuple):
    """One thing the text mentions: how it was written, and word sets that mean it."""

    text: str
    means: tuple[frozenset[str], ...]


def _words(text: str) -> list[str]:
    # NFC first: macOS may send "Đạo" as separate letters and accents.
    return re.findall(r"\w+", unicodedata.normalize("NFC", text).casefold())


_PHRASES = {
    tuple(fold(w) for w in _words(phrase)): tuple(
        frozenset(fold(w) for w in _words(english)) for english in meanings
    )
    for phrase, meanings in VIETNAMESE.items()
}
_LONGEST = max(map(len, _PHRASES))


@lru_cache(maxsize=16_384)
def terms(text: str) -> tuple[Term, ...]:
    """Subject words of a text, with known Vietnamese phrases kept together."""
    words = _words(text)
    folded = [fold(word) for word in words]
    found: dict[str, Term] = {}
    at = 0
    while at < len(words):
        for size in range(min(_LONGEST, len(words) - at), 0, -1):
            key = tuple(folded[at : at + size])
            if key in _PHRASES:
                term = Term(
                    " ".join(words[at : at + size]), (frozenset(key), *_PHRASES[key])
                )
                break
        else:
            size, key = 1, (folded[at],)
            term = Term(words[at], (frozenset(key),))
        at += size
        if len(key) > 1 or key in _PHRASES or key[0] not in STOPWORDS:
            found.setdefault(" ".join(key), term)
    return tuple(found.values())


@lru_cache(maxsize=16_384)
def vocabulary(text: str) -> frozenset[str]:
    """Every folded word a profile covers, including the English for Vietnamese terms."""
    return frozenset(
        word for term in terms(text) for words in term.means for word in words
    )


class MatchingStrategy(Protocol):
    def rank(self, profile: dict, course: str, goal: str) -> dict: ...


class StoredProfileStrategy:
    name = "stored-profile-v1"
    course_max = 60
    goal_max = 30
    availability_max = 10

    def rank(self, profile: dict, course: str, goal: str) -> dict:
        requested = terms(goal)
        offered = vocabulary(
            " ".join([profile["bio"], *profile["courses"], *profile["subjects"]])
        )
        course_match = bool(course and course.casefold() in profile["courses"])
        overlap = sorted(
            term.text
            for term in requested
            if any(words <= offered for words in term.means)
        )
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
