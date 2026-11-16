"""Progress queries on the caller's RLS transaction. Never commits or authorizes."""


class ProgressRepository:
    def __init__(self, conn):
        self.conn = conn

    def sessions(self, user_id):
        return self.conn.execute(
            """SELECT b.id, b.topic, s.starts_at, s.ends_at, w.completed_at
            FROM bookings b
            JOIN slots s ON s.id=b.slot_id
            JOIN workspaces w ON w.booking_id=b.id AND w.completed_at IS NOT NULL
            WHERE b.status='confirmed' AND (b.learner_id=%s OR b.mentor_id=%s)
            ORDER BY s.starts_at""",
            (user_id, user_id),
        ).fetchall()

    def revision_count(self, user_id):
        return self.conn.execute(
            """SELECT count(*) AS n FROM revision_assets a
            JOIN workspaces w ON w.id=a.workspace_id
            JOIN bookings b ON b.id=w.booking_id
            WHERE b.status='confirmed' AND (b.learner_id=%s OR b.mentor_id=%s)""",
            (user_id, user_id),
        ).fetchone()["n"]
