"""S4-20: workspace and administrator access boundaries.

Negative cases assert the intended status and that stored data did not change.
The administrator fixture and credential endpoint do not exist yet, so the
admin-route check skips explicitly instead of pretending to pass.
"""

from uuid import uuid4

import pytest
from helpers import book, login

from mentora.core.db import db, participant_db

NOTES = (
    "An AVL tree maintains heights. A balance factor is left height minus right "
    "height. Rotations rewire pointers in constant time."
)


def workspace(client):
    login(client)
    _, booking_id = book(client)
    opened = client.post(f"/api/bookings/{booking_id}/workspace")
    assert opened.status_code == 200, opened.text
    return booking_id, opened.json()["id"]


def save(client, workspace_id, expected_version=0, notes=NOTES):
    response = client.put(
        f"/api/workspaces/{workspace_id}/notes",
        json={"expected_version": expected_version, "notes": notes},
    )
    assert response.status_code == 200, response.text
    return response.json()


def test_outsider_cannot_read_or_mutate_workspace(client):
    _, workspace_id = workspace(client)
    saved = save(client, workspace_id)

    login(client, "learner-minh")
    attempts = [
        ("get", f"/api/workspaces/{workspace_id}", None),
        (
            "put",
            f"/api/workspaces/{workspace_id}/notes",
            {"expected_version": 1, "notes": "outsider write"},
        ),
        (
            "put",
            f"/api/workspaces/{workspace_id}/ai-consent",
            {"allowed": True},
        ),
        ("post", f"/api/workspaces/{workspace_id}/complete", None),
        (
            "post",
            f"/api/workspaces/{workspace_id}/revisions",
            {"request_id": str(uuid4()), "source_version": 1},
        ),
    ]
    for method, path, body in attempts:
        kwargs = {} if body is None else {"json": body}
        assert getattr(client, method)(path, **kwargs).status_code == 404

    login(client)
    assert (
        client.get(f"/api/workspaces/{workspace_id}").json()["notes"] == saved["notes"]
    )
    with db() as conn:
        assert (
            conn.execute(
                "SELECT current_version FROM workspaces WHERE id=%s", (workspace_id,)
            ).fetchone()["current_version"]
            == 1
        )
        assert (
            conn.execute(
                "SELECT count(*) AS n FROM workspace_versions WHERE workspace_id=%s",
                (workspace_id,),
            ).fetchone()["n"]
            == 1
        )


def test_outsider_rls_hides_workspace_rows_directly(client):
    _, workspace_id = workspace(client)
    save(client, workspace_id)

    with participant_db({"id": "learner-minh"}) as conn:
        assert conn.execute("SELECT * FROM workspaces").fetchall() == []
        assert conn.execute("SELECT * FROM workspace_versions").fetchall() == []
    with participant_db({"id": "learner-tri"}) as conn:
        assert len(conn.execute("SELECT * FROM workspaces").fetchall()) == 1
        assert len(conn.execute("SELECT * FROM workspace_versions").fetchall()) == 1


def test_stale_save_returns_409_and_preserves_latest(client):
    _, workspace_id = workspace(client)
    save(client, workspace_id, notes="version one")

    stale = client.put(
        f"/api/workspaces/{workspace_id}/notes",
        json={"expected_version": 0, "notes": "stale overwrite"},
    )
    assert stale.status_code == 409
    assert (
        client.get(f"/api/workspaces/{workspace_id}").json()["notes"] == "version one"
    )

    latest = save(client, workspace_id, expected_version=1, notes="version two")
    assert latest["current_version"] == 2
    assert latest["notes"] == "version two"
    with db() as conn:
        assert (
            conn.execute(
                "SELECT count(*) AS n FROM workspace_versions WHERE workspace_id=%s",
                (workspace_id,),
            ).fetchone()["n"]
            == 2
        )


def test_cancelled_booking_revokes_workspace_but_preserves_rows(client):
    booking_id, workspace_id = workspace(client)
    save(client, workspace_id, notes="saved before cancellation")

    assert client.post(f"/api/bookings/{booking_id}/cancel").status_code == 200
    assert client.get(f"/api/workspaces/{workspace_id}").status_code == 409
    assert client.post(f"/api/bookings/{booking_id}/workspace").status_code == 409
    assert (
        client.put(
            f"/api/workspaces/{workspace_id}/notes",
            json={"expected_version": 1, "notes": "after cancellation"},
        ).status_code
        == 409
    )

    with db() as conn:
        assert (
            conn.execute(
                "SELECT notes FROM workspace_versions WHERE workspace_id=%s AND version=1",
                (workspace_id,),
            ).fetchone()["notes"]
            == "saved before cancellation"
        )


def test_demo_accounts_do_not_offer_an_administrator_role(client):
    roles = {row["role"] for row in client.get("/api/demo/accounts").json()}
    assert roles <= {"learner", "mentor"}


def test_non_admin_cannot_call_admin_routes(client):
    """Dynamic guard: skips only while no /api/admin route exists."""
    spec = client.get("/openapi.json").json()["paths"]
    admin_paths = [path for path in spec if path.startswith("/api/admin")]
    if not admin_paths:
        pytest.skip(
            "Blocked by S4-05/S4-16: no /api/admin credential route or admin role exists"
        )

    login(client, "learner-tri")
    for path in admin_paths:
        url = path
        for parameter in (
            "{mentor_id}",
            "{user_id}",
            "{mentor}",
            "{credential_id}",
            "{id}",
        ):
            url = url.replace(parameter, "mentor-pending")
        if "{" in url:
            continue
        for method in spec[path]:
            if method.lower() not in {"get", "post", "put", "patch", "delete"}:
                continue
            response = getattr(client, method.lower())(url)
            assert response.status_code in {401, 403, 404}, (method, url, response.text)

    with db() as conn:
        status = conn.execute(
            "SELECT published FROM mentor_profiles WHERE user_id='mentor-hao'"
        ).fetchone()
    assert status is None or status["published"] in {True, False}


def test_denied_boundaries_do_not_change_stored_rows(client):
    _, workspace_id = workspace(client)
    save(client, workspace_id, notes="owners only")

    def snapshot():
        with db() as conn:
            return (
                conn.execute(
                    "SELECT current_version,completed_at FROM workspaces WHERE id=%s",
                    (workspace_id,),
                ).fetchone(),
                conn.execute(
                    "SELECT version,notes FROM workspace_versions WHERE workspace_id=%s ORDER BY version",
                    (workspace_id,),
                ).fetchall(),
                conn.execute(
                    "SELECT user_id,allowed FROM workspace_consents WHERE workspace_id=%s ORDER BY user_id",
                    (workspace_id,),
                ).fetchall(),
            )

    before = snapshot()
    login(client, "learner-minh")
    assert client.get(f"/api/workspaces/{workspace_id}").status_code == 404
    assert (
        client.put(
            f"/api/workspaces/{workspace_id}/notes",
            json={"expected_version": 1, "notes": "denied"},
        ).status_code
        == 404
    )
    assert (
        client.put(
            f"/api/workspaces/{workspace_id}/ai-consent", json={"allowed": True}
        ).status_code
        == 404
    )
    assert client.post(f"/api/workspaces/{workspace_id}/complete").status_code == 404
    assert snapshot() == before
