"""Repository: feed SQL on the caller's connection. Never commits or authorizes."""

_POST_SELECT = """
SELECT p.id::text AS id, p.kind, p.body, p.tags, p.created_at,
       feed_author(p.author_id) AS author,
       post_helpful_count(p.id) AS helpful_count,
       EXISTS (
        SELECT 1 FROM post_helpfuls h
        WHERE h.post_id = p.id AND h.user_id = %s) AS helped_by_me,
       (SELECT count(*) FROM replies r
        WHERE r.post_id = p.id AND r.removed_at IS NULL
          AND NOT account_suspended(r.author_id)) AS reply_count,
       (p.author_id = %s) AS mine,
       CASE WHEN p.kind = 'offer' THEN mentor_next_open(p.author_id) END AS next_open
FROM posts p
"""

_REPLY_SELECT = """
SELECT r.id::text AS id, r.post_id::text AS post_id, r.body, r.created_at,
       feed_author(r.author_id) AS author,
       (r.author_id = %s) AS mine
FROM replies r
"""


class FeedRepository:
    def __init__(self, conn):
        self.conn = conn

    def list_posts(self, viewer_id: str, author_id: str, before, limit: int):
        return self.conn.execute(
            f"""{_POST_SELECT}
            WHERE p.removed_at IS NULL AND NOT account_suspended(p.author_id)
              AND (%s = '' OR p.author_id = %s)
              AND (%s::timestamptz IS NULL OR p.created_at < %s::timestamptz)
            ORDER BY p.created_at DESC, p.id DESC
            LIMIT %s""",
            (viewer_id, viewer_id, author_id, author_id, before, before, limit),
        ).fetchall()

    def visible_post(self, post_id: str) -> bool:
        return bool(
            self.conn.execute(
                """SELECT 1 FROM posts WHERE id = %s::uuid AND removed_at IS NULL
                AND NOT account_suspended(author_id)""",
                (post_id,),
            ).fetchone()
        )

    def get_post(self, post_id: str, viewer_id: str):
        return self.conn.execute(
            f"{_POST_SELECT} WHERE p.id = %s::uuid AND p.removed_at IS NULL",
            (viewer_id, viewer_id, post_id),
        ).fetchone()

    def insert_post(self, author_id: str, kind: str, body: str, tags: list[str]) -> str:
        return self.conn.execute(
            """INSERT INTO posts (author_id, kind, body, tags)
            VALUES (%s, %s, %s, %s)
            RETURNING id::text AS id""",
            (author_id, kind, body, tags),
        ).fetchone()["id"]

    def soft_delete_post(self, post_id: str) -> bool:
        cursor = self.conn.execute(
            """UPDATE posts SET removed_at = now()
            WHERE id = %s::uuid AND removed_at IS NULL""",
            (post_id,),
        )
        return cursor.rowcount > 0

    def list_replies(self, post_id: str, viewer_id: str):
        return self.conn.execute(
            f"""{_REPLY_SELECT}
            WHERE r.post_id = %s::uuid AND r.removed_at IS NULL
              AND NOT account_suspended(r.author_id)
            ORDER BY r.created_at ASC, r.id ASC""",
            (viewer_id, post_id),
        ).fetchall()

    def insert_reply(self, post_id: str, author_id: str, body: str) -> str:
        return self.conn.execute(
            """INSERT INTO replies (post_id, author_id, body)
            VALUES (%s::uuid, %s, %s)
            RETURNING id::text AS id""",
            (post_id, author_id, body),
        ).fetchone()["id"]

    def soft_delete_reply(self, reply_id: str) -> bool:
        cursor = self.conn.execute(
            """UPDATE replies SET removed_at = now()
            WHERE id = %s::uuid AND removed_at IS NULL""",
            (reply_id,),
        )
        return cursor.rowcount > 0

    def add_helpful(self, post_id: str, user_id: str) -> None:
        self.conn.execute(
            """INSERT INTO post_helpfuls (post_id, user_id)
            VALUES (%s::uuid, %s) ON CONFLICT DO NOTHING""",
            (post_id, user_id),
        )

    def remove_helpful(self, post_id: str, user_id: str) -> None:
        self.conn.execute(
            """DELETE FROM post_helpfuls
            WHERE post_id = %s::uuid AND user_id = %s""",
            (post_id, user_id),
        )

    def helpful_count(self, post_id: str) -> int:
        return self.conn.execute(
            "SELECT post_helpful_count(%s::uuid) AS n", (post_id,)
        ).fetchone()["n"]

    def helped(self, post_id: str, user_id: str) -> bool:
        return bool(
            self.conn.execute(
                """SELECT 1 FROM post_helpfuls
                WHERE post_id = %s::uuid AND user_id = %s""",
                (post_id, user_id),
            ).fetchone()
        )
