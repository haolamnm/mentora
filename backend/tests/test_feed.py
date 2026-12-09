"""Acceptance tests for the study feed (spec 011): posts, replies and Helpful marks."""

import psycopg
import pytest
from fastapi.testclient import TestClient
from helpers import login

from mentora import main
from mentora.core.db import db, participant_db

MISSING = "00000000-0000-0000-0000-000000000000"


def new_post(client, body="How do AVL rotations work?", kind="question", tags=None):
    return client.post(
        "/api/posts", json={"kind": kind, "body": body, "tags": tags or []}
    )


def test_authentication_required(client):
    assert client.get("/api/feed").status_code == 401
    assert new_post(client).status_code == 401
    assert client.get(f"/api/posts/{MISSING}/replies").status_code == 401
    assert (
        client.post(f"/api/posts/{MISSING}/replies", json={"body": "hi"}).status_code
        == 401
    )
    assert (
        client.put(f"/api/posts/{MISSING}/helpful", json={"helpful": True}).status_code
        == 401
    )
    assert client.delete(f"/api/posts/{MISSING}").status_code == 401
    assert client.delete(f"/api/replies/{MISSING}").status_code == 401


def test_create_post_normalizes_and_enforces_role_kinds(client):
    login(client, "learner-tri")
    created = new_post(
        client,
        body="  How do I rebalance an AVL tree?  ",
        tags=["#CS162", " exams ", "cs162"],
    )
    assert created.status_code == 201, created.text
    data = created.json()
    assert data["kind"] == "question"
    assert data["body"] == "How do I rebalance an AVL tree?"
    assert data["tags"] == ["CS162", "exams"]
    assert data["mine"] is True
    assert data["author"] == {
        "id": "learner-tri",
        "name": "Anh Tri (demo)",
        "role": "learner",
        "headline": "",
        "avatar_url": None,
    }
    assert data["helpful_count"] == 0
    assert data["helped_by_me"] is False
    assert data["reply_count"] == 0
    assert data["next_open"] is None

    # Learners may only ask questions; only mentors may offer or tip.
    for kind in ("offer", "tip"):
        denied = new_post(client, kind=kind)
        assert denied.status_code == 403
        assert denied.json()["detail"]["code"] == "kind_not_allowed"

    # Server-side limits.
    assert new_post(client, body="").status_code == 422
    assert new_post(client, body="x" * 2001).status_code == 422
    assert new_post(client, tags=["a", "b", "c", "d", "e", "f"]).status_code == 422
    assert new_post(client, tags=["y" * 31]).status_code == 422
    assert new_post(client, tags=["#"]).status_code == 422
    assert (
        client.post(
            "/api/posts", json={"kind": "rant", "body": "hi", "tags": []}
        ).status_code
        == 422
    )
    assert (
        client.post(
            "/api/posts",
            json={"kind": "question", "body": "hi", "tags": [], "extra": 1},
        ).status_code
        == 422
    )

    # A mentor's offer reads the live next open slot.
    login(client, "mentor-hao")
    offer = new_post(client, kind="offer", body="Open times this week", tags=["AVL"])
    assert offer.status_code == 201, offer.text
    offer_data = offer.json()
    assert offer_data["author"]["role"] == "mentor"
    assert offer_data["author"]["name"] == "Hao Lam (demo)"
    assert offer_data["next_open"] is not None
    assert offer_data["next_open"]["slot_id"]
    assert new_post(client, kind="tip").status_code == 201
    assert new_post(client, kind="question").status_code == 201

    login(client, "admin-demo")
    assert new_post(client, kind="question").status_code == 201


def test_feed_ordering_author_filter_counts_and_pagination(client):
    login(client, "learner-tri")
    first = new_post(client, body="First question").json()
    second = new_post(client, body="Second question").json()
    third = new_post(client, body="Third question").json()
    with db() as conn:
        conn.execute(
            "UPDATE posts SET created_at = now() - interval '2 hours' WHERE id=%s",
            (first["id"],),
        )
        conn.execute(
            "UPDATE posts SET created_at = now() - interval '1 hour' WHERE id=%s",
            (second["id"],),
        )
        conn.execute("UPDATE posts SET created_at = now() WHERE id=%s", (third["id"],))

    login(client, "mentor-hao")
    marked = client.put(f"/api/posts/{second['id']}/helpful", json={"helpful": True})
    assert marked.status_code == 200
    login(client, "learner-minh")
    replied = client.post(
        f"/api/posts/{second['id']}/replies", json={"body": "Use a rotation."}
    )
    assert replied.status_code == 201

    login(client, "learner-tri")
    page = client.get("/api/feed", params={"limit": 2}).json()
    assert [item["id"] for item in page["items"]] == [third["id"], second["id"]]
    assert page["next_before"] is not None

    rest = client.get(
        "/api/feed", params={"limit": 2, "before": page["next_before"]}
    ).json()
    assert [item["id"] for item in rest["items"]] == [first["id"]]
    assert rest["next_before"] is None

    items = client.get("/api/feed").json()["items"]
    target = next(item for item in items if item["id"] == second["id"])
    assert target["helpful_count"] == 1
    assert target["helped_by_me"] is False
    assert target["reply_count"] == 1
    assert target["mine"] is True

    mine = client.get("/api/feed", params={"author": "learner-tri"}).json()["items"]
    assert {item["id"] for item in mine} == {first["id"], second["id"], third["id"]}
    other = client.get("/api/feed", params={"author": "mentor-hao"}).json()["items"]
    assert other == []

    assert client.get("/api/feed", params={"limit": 0}).status_code == 422
    assert client.get("/api/feed", params={"limit": 51}).status_code == 422


def test_helpful_is_idempotent_and_marks_stay_private(client):
    login(client, "learner-tri")
    post_id = new_post(client).json()["id"]

    once = client.put(f"/api/posts/{post_id}/helpful", json={"helpful": True})
    assert once.json() == {"helpful_count": 1, "helped_by_me": True}
    twice = client.put(f"/api/posts/{post_id}/helpful", json={"helpful": True})
    assert twice.json() == {"helpful_count": 1, "helped_by_me": True}

    login(client, "learner-minh")
    other = client.put(f"/api/posts/{post_id}/helpful", json={"helpful": True})
    assert other.json() == {"helpful_count": 2, "helped_by_me": True}
    item = client.get("/api/feed").json()["items"][0]
    assert item["helpful_count"] == 2
    assert item["helped_by_me"] is True

    login(client, "learner-tri")
    off = client.put(f"/api/posts/{post_id}/helpful", json={"helpful": False})
    assert off.json() == {"helpful_count": 1, "helped_by_me": False}
    again = client.put(f"/api/posts/{post_id}/helpful", json={"helpful": False})
    assert again.json() == {"helpful_count": 1, "helped_by_me": False}

    # RLS: a user reads only their own Helpful row; totals stay aggregate-only.
    with participant_db({"id": "learner-tri"}) as conn:
        assert conn.execute("SELECT * FROM post_helpfuls").fetchall() == []
    with participant_db({"id": "learner-minh"}) as conn:
        rows = conn.execute("SELECT user_id FROM post_helpfuls").fetchall()
        assert [row["user_id"] for row in rows] == ["learner-minh"]

    with pytest.raises(psycopg.errors.InsufficientPrivilege):
        with participant_db({"id": "learner-tri"}) as conn:
            conn.execute(
                """INSERT INTO post_helpfuls(post_id, user_id)
                VALUES (%s::uuid, 'learner-minh')""",
                (post_id,),
            )


def test_replies_and_author_only_delete(client):
    login(client, "learner-tri")
    post_id = new_post(client).json()["id"]

    login(client, "learner-minh")
    added = client.post(
        f"/api/posts/{post_id}/replies", json={"body": "  Try a left rotation.  "}
    )
    assert added.status_code == 201, added.text
    thread = added.json()
    assert len(thread) == 1
    reply = thread[0]
    assert reply["body"] == "Try a left rotation."
    assert reply["mine"] is True
    assert reply["author"]["name"] == "Minh Tran (demo)"

    login(client, "learner-tri")
    thread = client.get(f"/api/posts/{post_id}/replies").json()
    assert thread[0]["mine"] is False
    assert client.delete(f"/api/replies/{reply['id']}").status_code == 404
    assert client.get("/api/feed").json()["items"][0]["reply_count"] == 1

    login(client, "learner-minh")
    assert client.delete(f"/api/replies/{reply['id']}").json() == {"removed": True}
    assert client.get(f"/api/posts/{post_id}/replies").json() == []

    # Only the post author may delete the post.
    assert client.delete(f"/api/posts/{post_id}").status_code == 404
    login(client, "learner-tri")
    assert client.delete(f"/api/posts/{post_id}").json() == {"removed": True}
    assert client.get("/api/feed").json()["items"] == []
    assert client.get(f"/api/posts/{post_id}/replies").status_code == 404
    assert (
        client.put(f"/api/posts/{post_id}/helpful", json={"helpful": True}).status_code
        == 404
    )
    assert client.delete(f"/api/posts/{post_id}").status_code == 404


def test_reply_limits_unknown_ids_and_persistence(client):
    login(client, "learner-tri")
    post_id = new_post(client, body="Persisted question").json()["id"]
    assert (
        client.post(f"/api/posts/{post_id}/replies", json={"body": ""}).status_code
        == 422
    )
    assert (
        client.post(
            f"/api/posts/{post_id}/replies", json={"body": "x" * 1001}
        ).status_code
        == 422
    )
    assert client.get(f"/api/posts/{MISSING}/replies").status_code == 404
    assert (
        client.post(f"/api/posts/{MISSING}/replies", json={"body": "hi"}).status_code
        == 404
    )
    assert (
        client.put(f"/api/posts/{MISSING}/helpful", json={"helpful": True}).status_code
        == 404
    )
    assert client.delete("/api/posts/not-a-uuid").status_code == 404
    assert client.delete("/api/replies/not-a-uuid").status_code == 404

    with TestClient(main.app) as restarted:
        restarted.cookies.update(client.cookies)
        items = restarted.get("/api/feed").json()["items"]
    assert [item["id"] for item in items] == [post_id]


def test_rls_keeps_posts_owner_written_and_author_names_scoped(client):
    login(client, "learner-tri")
    post_id = new_post(client).json()["id"]

    with pytest.raises(psycopg.errors.InsufficientPrivilege):
        with participant_db({"id": "learner-minh"}) as conn:
            conn.execute(
                """INSERT INTO posts(author_id, kind, body)
                VALUES ('learner-tri', 'question', 'Impersonated')"""
            )
    # A learner may not borrow the mentor-only offer kind, even for themselves.
    with pytest.raises(psycopg.errors.InsufficientPrivilege):
        with participant_db({"id": "learner-tri"}) as conn:
            conn.execute(
                """INSERT INTO posts(author_id, kind, body)
                VALUES ('learner-tri', 'offer', 'Learner offer')"""
            )

    with participant_db({"id": "learner-minh"}) as conn:
        rows = conn.execute("SELECT author_id FROM posts").fetchall()
        assert [row["author_id"] for row in rows] == ["learner-tri"]
        # A visible post reveals its author's card ...
        card = conn.execute("SELECT feed_author('learner-tri') AS a").fetchone()["a"]
        assert card["name"] == "Anh Tri (demo)"
        # ... and a user always sees their own ...
        own = conn.execute("SELECT feed_author('learner-minh') AS a").fetchone()["a"]
        assert own["name"] == "Minh Tran (demo)"
        # ... but a user with no visible content stays hidden.
        stranger = conn.execute("SELECT feed_author('mentor-hao') AS a").fetchone()["a"]
        assert stranger is None

    # Removing the post hides it from other signed-in users.
    client.delete(f"/api/posts/{post_id}")
    with participant_db({"id": "learner-minh"}) as conn:
        assert conn.execute("SELECT * FROM posts").fetchall() == []
