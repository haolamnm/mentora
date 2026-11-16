"""S4-29/Revision Assets: explicit content contract for generated assets."""

import hashlib
from uuid import uuid4

import pytest
from fakes import TestProvider
from helpers import completed_workspace, consent_both

from mentora import main


@pytest.fixture(autouse=True)
def restore_provider():
    original = main.learning.provider_factory
    yield
    main.learning.provider_factory = original


def test_generated_asset_matches_the_persisted_content_contract(client):
    _, workspace_id = completed_workspace(client)
    consent_both(client, workspace_id)
    provider = TestProvider()
    main.learning.provider_factory = lambda: provider

    response = client.post(
        f"/api/workspaces/{workspace_id}/revisions",
        json={"request_id": str(uuid4()), "source_version": 1},
    )
    assert response.status_code == 200, response.text
    asset = response.json()
    content = asset["content"]

    assert 1 <= len(content["summary"]) <= 8
    assert [day["day"] for day in content["plan"]] == [1, 2, 3]
    assert 3 <= len(content["quiz"]) <= 5
    for item in content["quiz"]:
        assert len(item["choices"]) == 4
        assert len(set(item["choices"])) == 4
        assert item["answer"] == item["choices"][item["correct_index"]]
    assert 3 <= len(content["flashcards"]) <= 10
    assert all(
        card["difficulty"] in {"easy", "medium", "hard"}
        for card in content["flashcards"]
    )

    assert asset["source_version"] == 1
    saved_notes = client.get(f"/api/workspaces/{workspace_id}").json()["notes"]
    assert asset["source_sha256"] == hashlib.sha256(saved_notes.encode()).hexdigest()
    assert provider.calls == [saved_notes]
