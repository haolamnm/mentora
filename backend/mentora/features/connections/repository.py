"""Repository: connection SQL on the caller's connection. Never commits or authorizes."""

_CONNECTION_SELECT = """
SELECT c.id::text AS id,
       c.learner_id, connection_party_name(c.learner_id) AS learner_name,
       c.mentor_id,  connection_party_name(c.mentor_id) AS mentor_name,
       c.status, c.message, c.course, c.created_at, c.responded_at
FROM connections c
"""


class ConnectionRepository:
    def __init__(self, conn):
        self.conn = conn

    def lock_pair(self, learner_id: str, mentor_id: str) -> None:
        self.conn.execute(
            "SELECT pg_advisory_xact_lock(hashtext(%s), hashtext(%s))",
            (learner_id, mentor_id),
        )

    def list_for_learner(self, learner_id: str):
        return self.conn.execute(
            f"{_CONNECTION_SELECT} WHERE c.learner_id = %s ORDER BY c.created_at DESC",
            (learner_id,),
        ).fetchall()

    def list_for_mentor(self, mentor_id: str):
        return self.conn.execute(
            f"{_CONNECTION_SELECT} WHERE c.mentor_id = %s ORDER BY c.created_at DESC",
            (mentor_id,),
        ).fetchall()

    def published_mentor(self, mentor_id: str) -> bool:
        return bool(
            self.conn.execute(
                """SELECT 1 FROM mentor_profiles p
                JOIN users u ON u.id = p.user_id
                WHERE p.user_id = %s AND p.published AND u.role = 'mentor'
                  AND NOT account_suspended(u.id)""",
                (mentor_id,),
            ).fetchone()
        )

    def live_pair(self, learner_id: str, mentor_id: str):
        return self.conn.execute(
            f"""{_CONNECTION_SELECT}
            WHERE c.learner_id = %s AND c.mentor_id = %s
              AND c.status IN ('pending', 'accepted')""",
            (learner_id, mentor_id),
        ).fetchone()

    def delete_declined_pair(self, learner_id: str, mentor_id: str) -> None:
        self.conn.execute(
            """DELETE FROM connections
            WHERE learner_id = %s AND mentor_id = %s AND status = 'declined'""",
            (learner_id, mentor_id),
        )

    def insert(self, learner_id: str, mentor_id: str, message: str, course: str) -> str:
        return self.conn.execute(
            """INSERT INTO connections (learner_id, mentor_id, message, course)
            VALUES (%s, %s, %s, %s)
            RETURNING id::text AS id""",
            (learner_id, mentor_id, message, course),
        ).fetchone()["id"]

    def get(self, connection_id: str):
        return self.conn.execute(
            f"{_CONNECTION_SELECT} WHERE c.id = %s::uuid",
            (connection_id,),
        ).fetchone()

    def lock(self, connection_id: str):
        return self.conn.execute(
            """SELECT id::text AS id, learner_id, mentor_id, status
            FROM connections WHERE id = %s::uuid FOR UPDATE""",
            (connection_id,),
        ).fetchone()

    def respond(self, connection_id: str, status: str) -> None:
        self.conn.execute(
            """UPDATE connections
            SET status = %s, responded_at = now()
            WHERE id = %s::uuid AND status = 'pending'""",
            (status, connection_id),
        )

    def delete(self, connection_id: str) -> None:
        self.conn.execute(
            "DELETE FROM connections WHERE id = %s::uuid",
            (connection_id,),
        )

    def is_accepted(self, learner_id: str, mentor_id: str) -> bool:
        return bool(
            self.conn.execute(
                """SELECT 1 FROM connections
                WHERE learner_id = %s AND mentor_id = %s AND status = 'accepted'
                  AND NOT account_suspended(mentor_id)""",
                (learner_id, mentor_id),
            ).fetchone()
        )

    def count_unread(self, mentor_id: str) -> int:
        row = self.conn.execute(
            """SELECT COUNT(*) AS n FROM connections
            WHERE mentor_id = %s AND status = 'pending' AND viewed_by_mentor_at IS NULL""",
            (mentor_id,),
        ).fetchone()
        return row["n"] if row else 0

    def mark_viewed(self, mentor_id: str) -> None:
        self.conn.execute(
            """UPDATE connections
            SET viewed_by_mentor_at = now()
            WHERE mentor_id = %s AND status = 'pending' AND viewed_by_mentor_at IS NULL""",
            (mentor_id,),
        )
