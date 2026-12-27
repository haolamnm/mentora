"""The words of a need: accents, Vietnamese study terms and words that mean nothing."""

import unicodedata

import pytest

from mentora.features.learning.matching import StoredProfileStrategy, vocabulary


def match(goal, bio="", subjects=()):
    profile = {
        "bio": bio,
        "courses": [],
        "subjects": list(subjects),
        "available_slots": 0,
    }
    return StoredProfileStrategy().rank(profile, "", goal)["match"]


@pytest.mark.parametrize("form", ["NFC", "NFD"])
@pytest.mark.parametrize("goal", ["Đạo hàm lớp 12", "dao ham lop 12"])
def test_a_vietnamese_need_finds_an_english_profile(goal, form):
    result = match(unicodedata.normalize(form, goal), subjects=["calculus"])
    assert result["signals"]["goal_points"] == 15
    assert result["matched_terms"] == [" ".join(goal.casefold().split()[:2])]


def test_an_english_need_finds_a_vietnamese_profile():
    assert match("derivatives", bio="Mình dạy đạo hàm và tích phân.")["score"] == 30


def test_accents_do_not_matter():
    assert match("quy hoach dong", bio="Quy hoạch động cơ bản")["score"] == 30


def test_singular_and_plural_are_the_same_word():
    assert match("avl tree", bio="AVL trees")["score"] == 30


def test_a_two_word_meaning_needs_both_words():
    assert match("cấu trúc dữ liệu", bio="open data")["score"] == 0
    assert match("cấu trúc dữ liệu", bio="data structures")["score"] == 30


def test_filler_words_neither_match_nor_lower_the_score():
    bio = "Ready for my learners before a test. AVL trees."
    result = match("Can you help me with AVL before my trip", bio=bio)
    assert result["matched_terms"] == ["avl"]
    assert result["signals"]["goal_points"] == 15
    assert match("please help me", bio=bio)["score"] == 0


def test_an_unrelated_need_still_scores_nothing():
    assert match("IELTS speaking", bio="AVL trees and heaps")["score"] == 0
    assert vocabulary("") == frozenset()
