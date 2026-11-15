"""Feature Repository methods share the Service Layer's transaction; never commit."""

from uuid import uuid4

from psycopg.types.json import Jsonb


class LearningRepository:
    def __init__(self, conn):
        self.conn = conn

    def mentors(
        self,
        course="",
        subject="",
        level="",
        min_rating=0,
        available_only=False,
        limit=20,
        offset=0,
    ):
        where = ["p.published", "u.role='mentor'"]
        params = []
        for column, value in (("courses", course), ("subjects", subject)):
            if value:
                where.append(f"%s=ANY(p.{column})")
                params.append(value)
        if level:
            where.append("lower(p.school_level)=lower(%s)")
            params.append(level)
        if min_rating:
            where.append("p.rating_avg >= %s")
            params.append(min_rating)
        if available_only:
            where.append("mentor_open_slot_count(p.user_id) > 0")
        query = f"""
            SELECT p.user_id, u.name, p.bio, p.courses, p.subjects, p.school_level,
              p.course_code, p.hourly_rate, p.rating_avg, p.is_verified,
              mentor_open_slot_count(p.user_id) AS available_slots,
              count(*) OVER()::int AS total
            FROM mentor_profiles p JOIN users u ON u.id=p.user_id
            WHERE {" AND ".join(where)}
            ORDER BY p.rating_avg DESC, p.user_id
            LIMIT %s OFFSET %s
        """
        params.extend((limit, offset))
        return self.conn.execute(query, params).fetchall()

    def save_profile(self, user_id, profile):
        return self.conn.execute(
            """INSERT INTO mentor_profiles(user_id,bio,courses,subjects,school_level,published)
            VALUES (%s,%s,%s,%s,%s,%s) ON CONFLICT(user_id) DO UPDATE SET
            bio=excluded.bio,courses=excluded.courses,subjects=excluded.subjects,
            school_level=excluded.school_level,published=excluded.published RETURNING *""",
            (
                user_id,
                profile.bio,
                profile.courses,
                profile.subjects,
                profile.school_level,
                profile.published,
            ),
        ).fetchone()

    def ensure_workspace(self, booking_id):
        return self.conn.execute(
            """INSERT INTO workspaces(id,booking_id) VALUES (%s,%s)
            ON CONFLICT(booking_id) DO UPDATE SET booking_id=excluded.booking_id RETURNING *""",
            (str(uuid4()), booking_id),
        ).fetchone()

    def workspace(self, workspace_id, user_id, lock=False):
        query = """SELECT w.*,b.learner_id,b.mentor_id,b.status AS booking_status,b.topic,
            b.notes AS study_brief FROM workspaces w JOIN bookings b ON b.id=w.booking_id
            WHERE w.id=%s AND (b.learner_id=%s OR b.mentor_id=%s)"""
        if lock:
            self.conn.execute(
                """SELECT b.id FROM bookings b JOIN workspaces w ON w.booking_id=b.id
                WHERE w.id=%s AND (b.learner_id=%s OR b.mentor_id=%s) FOR UPDATE OF b""",
                (workspace_id, user_id, user_id),
            ).fetchone()
            query += " FOR UPDATE OF w"
        return self.conn.execute(query, (workspace_id, user_id, user_id)).fetchone()

    def latest(self, workspace_id, version):
        return self.conn.execute(
            """SELECT version,notes,whiteboard,author_id,created_at
            FROM workspace_versions WHERE workspace_id=%s AND version=%s""",
            (workspace_id, version),
        ).fetchone()

    def save_version(self, workspace_id, version, user_id, notes, board):
        self.conn.execute(
            """INSERT INTO workspace_versions(workspace_id,version,notes,whiteboard,author_id)
            VALUES (%s,%s,%s,%s,%s)""",
            (workspace_id, version, notes, Jsonb(board), user_id),
        )
        self.conn.execute(
            "UPDATE workspaces SET current_version=%s WHERE id=%s",
            (version, workspace_id),
        )

    def consent(self, workspace_id, user_id, allowed):
        self.conn.execute(
            """INSERT INTO workspace_consents(workspace_id,user_id,allowed) VALUES (%s,%s,%s)
            ON CONFLICT(workspace_id,user_id) DO UPDATE SET allowed=excluded.allowed,updated_at=now()""",
            (workspace_id, user_id, allowed),
        )

    def consents(self, workspace):
        rows = self.conn.execute(
            "SELECT user_id,allowed FROM workspace_consents WHERE workspace_id=%s",
            (workspace["id"],),
        ).fetchall()
        allowed = {row["user_id"]: row["allowed"] for row in rows}
        return {
            uid: allowed.get(uid, False)
            for uid in (workspace["learner_id"], workspace["mentor_id"])
        }

    def consent_epoch(self, workspace_id):
        return self.conn.execute(
            "SELECT max(updated_at) AS epoch FROM workspace_consents WHERE workspace_id=%s",
            (workspace_id,),
        ).fetchone()["epoch"]

    def assets(self, workspace_id):
        return self.conn.execute(
            """SELECT request_id,source_version,source_sha256,provider,model,prompt_version,
            content,created_at FROM revision_assets WHERE workspace_id=%s ORDER BY created_at DESC,request_id""",
            (workspace_id,),
        ).fetchall()
