"""Deterministic provider fixtures. Never imported by application code."""

from mentora.ai.adapter import ProviderError
from mentora.features.learning.models import RevisionContent


def content():
    return RevisionContent.model_validate(
        {
            "summary": ["AVL rotations preserve balance."],
            "plan": [
                {"day": day, "task": "Recall the saved AVL notes."} for day in (1, 2, 3)
            ],
            "quiz": [
                {
                    "question": f"What do AVL notes say about concept {n}?",
                    "answer": "Recall heights and rotations.",
                    "choices": [
                        "Recall heights and rotations.",
                        "Sort all nodes.",
                        "Delete the root.",
                        "Ignore balance.",
                    ],
                    "correct_index": 0,
                }
                for n in (1, 2, 3)
            ],
            "flashcards": [
                {
                    "question": f"Concept {n}?",
                    "answer": "Heights and rotations.",
                    "difficulty": "easy",
                }
                for n in (1, 2, 3)
            ],
        }
    )


class TestProvider:
    __test__ = False
    name = "test-only"
    model = "deterministic-fixture"

    def __init__(self, callback=None):
        self.calls = []
        self.callback = callback

    def generate(self, notes):
        self.calls.append(notes)
        if self.callback:
            self.callback()
        return content()


def failing_provider(code="provider_unavailable", status=503):
    """Record the attempted source, then raise a deterministic provider error."""
    provider = TestProvider()

    def generate(notes):
        provider.calls.append(notes)
        raise ProviderError(code, status)

    provider.generate = generate
    return provider


def timeout_provider():
    return failing_provider("provider_unavailable", 503)


def refusal_provider():
    return failing_provider("provider_refused", 422)


def malformed_provider():
    """Record the attempted source, then return an incomplete contract."""
    provider = TestProvider()

    def generate(notes):
        provider.calls.append(notes)
        return {"summary": ["incomplete contract"]}

    provider.generate = generate
    return provider
