"""Need-first ranking: a plain description of what the learner needs is enough."""

from mentora.features.learning.matching import StoredProfileStrategy

PROFILE = {
    "user_id": "m1",
    "bio": "Mình giúp ôn cây AVL và phép quay cây trước kỳ thi.",
    "courses": ["cs162"],
    "subjects": ["computer science"],
    "available_slots": 2,
}
rank = StoredProfileStrategy().rank


def test_need_alone_can_reach_full_score():
    match = rank(PROFILE, "", "I'm stuck on AVL tree rotations: quay cay")["match"]
    assert match["matched_terms"] == ["avl", "cay", "quay"]
    assert match["signals"] == {
        "goal_points": 90,
        "course_points": 0,
        "availability_points": 10,
    }
    assert match["score"] == 100
    assert match["max_points"] == {"goal": 90, "course": 0, "availability": 10}


def test_accents_and_filler_words_are_ignored():
    match = rank(PROFILE, "", "em cần học cây AVL")["match"]
    assert match["matched_terms"] == ["avl", "cay"]
    assert match["signals"]["goal_points"] == 90


def test_course_is_an_optional_bonus():
    match = rank(PROFILE, "CS162", "AVL")["match"]
    assert match["signals"] == {
        "goal_points": 70,
        "course_points": 20,
        "availability_points": 10,
    }
    assert rank(PROFILE, "MTH251", "AVL")["match"]["signals"]["course_points"] == 0


def test_partial_need_and_no_need():
    partial = rank(PROFILE, "", "AVL heaps graphs")["match"]
    assert (
        partial["matched_terms"] == ["avl"] and partial["signals"]["goal_points"] == 30
    )
    empty = rank({**PROFILE, "available_slots": 0}, "", "the a to")["match"]
    assert empty["score"] == 0 and empty["matched_terms"] == []


def test_plural_forms_match():
    plural = rank({**PROFILE, "bio": "AVL rotations"}, "", "I keep mixing up rotation")
    assert plural["match"]["matched_terms"] == ["rotation"]
