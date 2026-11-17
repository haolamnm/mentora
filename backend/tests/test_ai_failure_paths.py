"""S4-29: notes-to-revision persistence and AI failure paths.

The provider is deterministic and test-only. Every assertion checks that saved
notes, completion and stored assets remain coherent; no live provider is used.
"""

import hashlib
from uuid import uuid4

import pytest
from fakes import TestProvider
from helpers import book, login

from mentora import main
from mentora.ai.adapter import ProviderError

NOTES_V1 = (
    "An AVL tree maintains heights. A balance factor is left height minus right "
    "height. Rotations rewire pointers in constant time."
)
NOTES_V2 = NOTES_V1 + " A double rotation first rotates the child, then the node."


@pytest.fixture(autouse=True)
def restore_provider():
    original = main.learning.provider_factory
    yield
    main.learning.provider_factory = original


def workspace(client):
    login(client)
    _, booking_id = book(client)
    opened = client.post(f"/api/bookings/{booking_id}/workspace")
    assert opened.status_code == 200, opened.text
    return opened.json()["id"]


def save(client, workspace_id, notes, expected_version):
    response = client.put(
        f"/api/workspaces/{workspace_id}/notes",
        json={"expected_version": expected_version, "notes": notes},
    )
    assert response.status_code == 200, response.text
    return response.json()


def consent_both(client, workspace_id):
    for user in ("learner-tri", "mentor-hao"):
        login(client, user)
        assert (
            client.put(
                f"/api/workspaces/{workspace_id}/ai-consent", json={"allowed": True}
            ).status_code
            == 200
        )
    login(client)


def complete(client, workspace_id):
    assert client.post(f"/api/workspaces/{workspace_id}/complete").status_code == 200


def generate(client, workspace_id, key=None, version=1):
    return client.post(
        f"/api/workspaces/{workspace_id}/revisions",
        json={"request_id": str(key or uuid4()), "source_version": version},
    )


def test_consent_denial_never_calls_provider_and_preserves_workspace(client):
    workspace_id = workspace(client)
    save(client, workspace_id, NOTES_V1, 0)
    complete(client, workspace_id)
    provider = TestProvider()
    main.learning.provider_factory = lambda: provider

    result = generate(client, workspace_id)
    assert result.status_code == 403
    assert provider.calls == []

    snapshot = client.get(f"/api/workspaces/{workspace_id}").json()
    assert snapshot["notes"] == NOTES_V1
    assert snapshot["completed_at"]
    assert snapshot["revisions"] == []


def test_provider_receives_the_selected_saved_version_only(client):
    workspace_id = workspace(client)
    save(client, workspace_id, NOTES_V1, 0)
    save(client, workspace_id, NOTES_V2, 1)
    consent_both(client, workspace_id)
    complete(client, workspace_id)

    provider = TestProvider()
    main.learning.provider_factory = lambda: provider
    result = generate(client, workspace_id, version=2)
    assert result.status_code == 200, result.text

    asset = result.json()
    assert provider.calls == [NOTES_V2]
    assert asset["source_version"] == 2
    assert asset["source_sha256"] == hashlib.sha256(NOTES_V2.encode()).hexdigest()
    assert NOTES_V1 not in provider.calls


def test_failed_request_id_cannot_be_reused_and_new_id_retries(client):
    workspace_id = workspace(client)
    save(client, workspace_id, NOTES_V1, 0)
    consent_both(client, workspace_id)
    complete(client, workspace_id)

    def timeout():
        raise ProviderError("provider_timeout", 504)

    provider = TestProvider()
    provider.generate = lambda notes: timeout()
    main.learning.provider_factory = lambda: provider
    key = uuid4()
    assert generate(client, workspace_id, key).status_code == 504
    assert generate(client, workspace_id, key).status_code == 409

    snapshot = client.get(f"/api/workspaces/{workspace_id}").json()
    assert snapshot["notes"] == NOTES_V1
    assert snapshot["completed_at"]
    assert snapshot["revisions"] == []

    main.learning.provider_factory = lambda: TestProvider()
    assert generate(client, workspace_id).status_code == 200


def test_malformed_output_does_not_persist_an_asset(client):
    workspace_id = workspace(client)
    save(client, workspace_id, NOTES_V1, 0)
    consent_both(client, workspace_id)
    complete(client, workspace_id)

    provider = TestProvider()
    provider.generate = lambda notes: {"summary": ["incomplete contract"]}
    main.learning.provider_factory = lambda: provider
    key = uuid4()
    result = generate(client, workspace_id, key)
    assert result.status_code in {502, 503}
    assert "incomplete contract" not in result.text

    snapshot = client.get(f"/api/workspaces/{workspace_id}").json()
    assert snapshot["notes"] == NOTES_V1
    assert snapshot["completed_at"]
    assert snapshot["revisions"] == []
    assert generate(client, workspace_id, key).status_code == 409

    main.learning.provider_factory = lambda: TestProvider()
    assert generate(client, workspace_id).status_code == 200
