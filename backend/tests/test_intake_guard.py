import pytest

from mentora.features.learning.profiles import _approves, _gibberish


@pytest.mark.parametrize("text", ["!!!???", "12345", "aaaaaaaaaa", "sdfghjkl qwrtp"])
def test_noise_is_stopped_before_the_model(text):
    assert _gibberish(text)


@pytest.mark.parametrize("text", ["ok", "yes", "đúng rồi", "i stuck on IELTS", "SQL"])
def test_real_answers_pass(text):
    assert not _gibberish(text)


@pytest.mark.parametrize(
    "text", ["yes", "ok", "yep that's it", "đúng rồi đạo hàm lớp 12, khó quá", "Ừ"]
)
def test_a_yes_with_extra_words_approves(text):
    assert _approves(text)


@pytest.mark.parametrize(
    "text", ["no", "yes but the limits part", "không phải", "đừng", "the reading part"]
)
def test_corrections_do_not_approve(text):
    assert not _approves(text)
