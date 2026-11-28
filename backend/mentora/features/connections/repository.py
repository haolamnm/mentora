"""Connection SQL on the caller's transaction; never commits or authorizes."""


class ConnectionRepository:
    def __init__(self, conn):
        self.conn = conn

    _SELECT = """
        SELECT c.id, c.status, c.message, c.course, c.created_at, c.responded_at,
          jsonb_build_object('id', l.id, 'name', l.name, 'avatar_url', NULL) AS learner,
          jsonb_build_object('id', m.id, 'name', m.name, 'avatar_url', NULL) AS mentor
        FROM connections c
        JOIN users l ON l.id = c.learner_id
        JOIN users m ON m.id = c.mentor_id
    """

    def list_for(self, user_id):
        return self.conn.execute(
            self._SELECT
            + """ WHERE c.learner_id=%s OR c.mentor_id=%s
                  ORDER BY c.created_at DESC, c.id DESC""",
            (user_id, user_id),
        ).fetchall()

    def by_id(self, connection_id):
        return self.conn.execute(
            self._SELECT + " WHERE c.id=%s", (connection_id,)
        ).fetchone()

    def latest_for_pair(self, learner_id, mentor_id, lock=False):
        return self.conn.execute(
            """SELECT id,status FROM connections
            WHERE learner_id=%s AND mentor_id=%s
            ORDER BY created_at DESC, id DESC LIMIT 1"""
            + (" FOR UPDATE" if lock else ""),
            (learner_id, mentor_id),
        ).fetchone()

    def published_mentor(self, mentor_id):
        return self.conn.execute(
            """SELECT 1 FROM users u JOIN mentor_profiles p ON p.user_id=u.id
            WHERE u.id=%s AND u.role='mentor' AND p.published""",
            (mentor_id,),
        ).fetchone()

    def reopen(self, connection_id, learner_id, message, course):
        return self.conn.execute(
            """UPDATE connections SET status='pending', message=%s, course=%s,
            created_at=now(), responded_at=NULL
            WHERE id=%s AND learner_id=%s AND status='declined'
            RETURNING id""",
            (message, course, connection_id, learner_id),
        ).fetchone()

    def insert(self, connection_id, learner_id, mentor_id, message, course):
        return self.conn.execute(
            """INSERT INTO connections(id,learner_id,mentor_id,message,course)
            VALUES (%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING RETURNING id""",
            (connection_id, learner_id, mentor_id, message, course),
        ).fetchone()

    def delete(self, connection_id, user_id):
        return self.conn.execute(
            """DELETE FROM connections WHERE id=%s
            AND (learner_id=%s OR mentor_id=%s) RETURNING id""",
            (connection_id, user_id, user_id),
        ).fetchone()

    def respond(self, connection_id, mentor_id, status):
        return self.conn.execute(
            """UPDATE connections SET status=%s, responded_at=now()
            WHERE id=%s AND mentor_id=%s AND status='pending'
            RETURNING id""",
            (status, connection_id, mentor_id),
        ).fetchone()
