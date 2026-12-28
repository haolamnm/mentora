import pytest

from mentora.ai import adapter


class Model:
    def __init__(self, model, result):
        self.model, self.result, self.timeout, self.calls = model, result, 45, 0

    def generate(self, notes):
        self.calls += 1
        if isinstance(self.result, str):
            raise adapter.ProviderError(self.result)
        return self.result


def test_next_model_answers_when_one_is_overloaded():
    answer = object()
    chain = adapter.FallbackProvider(
        [Model("a", "provider_unavailable"), Model("b", answer)]
    )
    assert chain.generate("notes") is answer
    assert chain.model == "b"


def test_refusal_is_not_sent_to_another_model():
    spare = Model("b", object())
    chain = adapter.FallbackProvider([Model("a", "provider_refused"), spare])
    with pytest.raises(adapter.ProviderError, match="provider_refused"):
        chain.generate("notes")
    assert spare.calls == 0


def test_last_failure_is_reported_when_every_model_fails():
    chain = adapter.FallbackProvider(
        [Model("a", "provider_unavailable"), Model("b", "invalid_provider_output")]
    )
    with pytest.raises(adapter.ProviderError, match="invalid_provider_output"):
        chain.generate("notes")


def test_intake_falls_back_too():
    class Chat(Model):
        intake = Model.generate

    answer = object()
    chain = adapter.FallbackProvider(
        [Chat("a", "provider_unavailable"), Chat("b", answer)]
    )
    assert chain.intake([]) is answer
