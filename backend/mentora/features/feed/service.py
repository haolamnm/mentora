"""Service Layer for the study feed: authorization and transaction scope."""

from uuid import UUID

from mentora.core.db import act_as
from mentora.core.errors import fail
from mentora.features.feed.repository import FeedRepository


def _parse_uuid(value: str, code: str, message: str) -> str:
    try:
        return str(UUID(value))
    except ValueError:
        fail(404, code, message)


class FeedService:
    def __init__(self, db):
        self.db = db

    @staticmethod
    def _allowed_kinds(role: str) -> tuple[str, ...]:
        return ("question", "offer", "tip") if role == "mentor" else ("question",)

    def list_feed(self, user, before, limit: int, author_id: str) -> dict:
        with self.db() as conn:
            act_as(conn, user["id"])
            rows = FeedRepository(conn).list_posts(user["id"], author_id, before, limit)
        next_before = rows[-1]["created_at"] if len(rows) == limit else None
        return {"items": rows, "next_before": next_before}

    def create_post(self, user, body) -> dict:
        if body.kind not in self._allowed_kinds(user["role"]):
            fail(
                403,
                "kind_not_allowed",
                "Learners post questions; mentors can also post offers and tips.",
            )
        with self.db() as conn:
            act_as(conn, user["id"])
            repo = FeedRepository(conn)
            post_id = repo.insert_post(user["id"], body.kind, body.body, body.tags)
            return repo.get_post(post_id, user["id"])

    def delete_post(self, user, post_id: str) -> dict:
        pid = _parse_uuid(post_id, "post_not_found", "Post not found.")
        with self.db() as conn:
            act_as(conn, user["id"])
            repo = FeedRepository(conn)
            if not repo.visible_post(pid) or not repo.soft_delete_post(pid):
                fail(404, "post_not_found", "Post not found.")
        return {"removed": True}

    def set_helpful(self, user, post_id: str, body) -> dict:
        pid = _parse_uuid(post_id, "post_not_found", "Post not found.")
        with self.db() as conn:
            act_as(conn, user["id"])
            repo = FeedRepository(conn)
            if not repo.visible_post(pid):
                fail(404, "post_not_found", "Post not found.")
            if body.helpful:
                repo.add_helpful(pid, user["id"])
            else:
                repo.remove_helpful(pid, user["id"])
            return {
                "helpful_count": repo.helpful_count(pid),
                "helped_by_me": repo.helped(pid, user["id"]),
            }

    def list_replies(self, user, post_id: str) -> list[dict]:
        pid = _parse_uuid(post_id, "post_not_found", "Post not found.")
        with self.db() as conn:
            act_as(conn, user["id"])
            repo = FeedRepository(conn)
            if not repo.visible_post(pid):
                fail(404, "post_not_found", "Post not found.")
            return repo.list_replies(pid, user["id"])

    def add_reply(self, user, post_id: str, body) -> list[dict]:
        pid = _parse_uuid(post_id, "post_not_found", "Post not found.")
        with self.db() as conn:
            act_as(conn, user["id"])
            repo = FeedRepository(conn)
            if not repo.visible_post(pid):
                fail(404, "post_not_found", "Post not found.")
            repo.insert_reply(pid, user["id"], body.body)
            return repo.list_replies(pid, user["id"])

    def delete_reply(self, user, reply_id: str) -> dict:
        rid = _parse_uuid(reply_id, "reply_not_found", "Reply not found.")
        with self.db() as conn:
            act_as(conn, user["id"])
            if not FeedRepository(conn).soft_delete_reply(rid):
                fail(404, "reply_not_found", "Reply not found.")
        return {"removed": True}
