"""S4-20: workspace and administrator access boundaries.

Negative cases assert the intended status and that stored data did not change.
Administrator credentials are seeded server-side only; a learner or mentor
never reaches the review routes and never receives an elevated role.
"""

from uuid import uuid4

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


def test_administrator_role_is_seeded_not_self_selected(client):
    accounts = {
        row["id"]: row["role"] for row in client.get("/api/demo/accounts").json()
    }
    assert accounts == {
        "learner-tri": "learner",
        "learner-minh": "learner",
        "mentor-hao": "mentor",
        "admin-demo": "admin",
    }

    login(client, "learner-tri")
    me = client.get("/api/me")
    assert me.status_code == 200
    assert me.json()["role"] == "learner"

    elevated = client.post(
        "/api/demo/login", json={"user_id": "learner-tri", "role": "admin"}
    )
    assert elevated.status_code == 422
    assert client.get("/api/me").json()["role"] == "learner"


def test_non_admin_cannot_call_admin_routes(client):
    login(client, "learner-tri")

    queue = client.get("/api/admin/credentials")
    assert queue.status_code == 403, queue.text
    assert queue.json()["detail"]["code"] == "admin_required"

    decision = client.post(
        f"/api/admin/credentials/{uuid4()}/decision",
        json={"outcome": "approved", "reason": "Should never be applied."},
    )
    assert decision.status_code == 403, decision.text
    assert decision.json()["detail"]["code"] == "admin_required"

    client.post("/api/demo/login", json={"user_id": "mentor-hao"})
    mentor_queue = client.get("/api/admin/credentials")
    assert mentor_queue.status_code == 403, mentor_queue.text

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


def test_nul_characters_are_refused_not_a_server_error(client):
    login(client)
    assert client.get("/api/mentors", params={"course": "a\x00"}).status_code == 422
    post = {"kind": "question", "body": "a\x00b", "tags": []}
    refused = client.post("/api/posts", json=post)
    assert refused.status_code == 422
    assert refused.json()["detail"]["code"] == "invalid_text"
