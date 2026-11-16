"""Feature Repository methods share the Service Layer's transaction; never commit."""

import unicodedata
from uuid import uuid4

from psycopg.types.json import Jsonb


def _normalized(label: str) -> str:
    decomposed = unicodedata.normalize("NFD", label or "")
    without_marks = "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")
    return " ".join(without_marks.casefold().split())


class LearningRepository:
    def __init__(self, conn):
        self.conn = conn

    def mentors(self, course="", subject="", level=""):
        return self.conn.execute(
            """
            SELECT p.user_id, u.name, p.bio, p.courses,
              COALESCE((
                SELECT array_agg(s.name ORDER BY s.name)
                FROM mentor_profile_subjects ms JOIN subjects s ON s.id=ms.subject_id
                WHERE ms.profile_id=p.id
              ), '{}') AS subjects,
              COALESCE((
                SELECT string_agg(l.name, ', ' ORDER BY l.name)
                FROM mentor_profile_levels ml JOIN teaching_levels l ON l.id=ml.level_id
                WHERE ml.profile_id=p.id
              ), '') AS school_level,
              mentor_open_slot_count(p.user_id) AS available_slots
            FROM mentor_profiles p JOIN users u ON u.id=p.user_id
            WHERE p.published AND u.role='mentor'
              AND (%s='' OR %s=ANY(p.courses))
              AND (%s='' OR EXISTS (
                SELECT 1 FROM mentor_profile_subjects ms
                JOIN subjects s ON s.id=ms.subject_id
                WHERE ms.profile_id=p.id AND lower(s.name)=lower(%s)))
              AND (%s='' OR EXISTS (
                SELECT 1 FROM mentor_profile_levels ml
                JOIN teaching_levels l ON l.id=ml.level_id
                WHERE ml.profile_id=p.id AND lower(l.name)=lower(%s)))
            ORDER BY p.user_id
            """,
            (course, course, subject, subject, level, level),
        ).fetchall()

    def save_profile(self, user_id, profile):
        row = self.conn.execute(
            """INSERT INTO mentor_profiles(user_id,bio,courses,published)
            VALUES (%s,%s,%s,%s) ON CONFLICT(user_id) DO UPDATE SET
            bio=excluded.bio,courses=excluded.courses,published=excluded.published
            RETURNING id,user_id,bio,courses,published""",
            (user_id, profile.bio, profile.courses, profile.published),
        ).fetchone()
        self._set_subjects(row["id"], profile.subjects)
        self._set_levels(row["id"], profile.school_level)
        subjects = [
            item["name"]
            for item in self.conn.execute(
                """SELECT s.name FROM mentor_profile_subjects ms
                JOIN subjects s ON s.id=ms.subject_id
                WHERE ms.profile_id=%s ORDER BY s.name""",
                (row["id"],),
            ).fetchall()
        ]
        levels = [
            item["name"]
            for item in self.conn.execute(
                """SELECT l.name FROM mentor_profile_levels ml
                JOIN teaching_levels l ON l.id=ml.level_id
                WHERE ml.profile_id=%s ORDER BY l.name""",
                (row["id"],),
            ).fetchall()
        ]
        return {
            "user_id": row["user_id"],
            "bio": row["bio"],
            "courses": row["courses"],
            "subjects": subjects,
            "school_level": ", ".join(levels),
            "published": row["published"],
        }

    def _set_subjects(self, profile_id, labels):
        self.conn.execute(
            "DELETE FROM mentor_profile_subjects WHERE profile_id=%s", (profile_id,)
        )
        for label in sorted({label.strip() for label in labels if label.strip()}):
            found = self.conn.execute(
                "SELECT id FROM subjects WHERE lower(name)=lower(%s)", (label,)
            ).fetchone()
            if not found:
                found = self.conn.execute(
                    "SELECT subject_id AS id FROM subject_aliases WHERE normalized=%s",
                    (_normalized(label),),
                ).fetchone()
            if not found:
                self.conn.execute(
                    "INSERT INTO subjects(name) VALUES (%s) ON CONFLICT (name) DO NOTHING",
                    (label,),
                )
                found = self.conn.execute(
                    "SELECT id FROM subjects WHERE name=%s", (label,)
                ).fetchone()
            self.conn.execute(
                """INSERT INTO mentor_profile_subjects(profile_id,subject_id)
                VALUES (%s,%s) ON CONFLICT DO NOTHING""",
                (profile_id, found["id"]),
            )

    def _set_levels(self, profile_id, school_level):
        self.conn.execute(
            "DELETE FROM mentor_profile_levels WHERE profile_id=%s", (profile_id,)
        )
        labels = [
            part.strip() for part in (school_level or "").split(",") if part.strip()
        ]
        for label in sorted(set(labels)):
            found = self.conn.execute(
                "SELECT id FROM teaching_levels WHERE lower(name)=lower(%s)", (label,)
            ).fetchone()
            if not found:
                found = self.conn.execute(
                    "SELECT level_id AS id FROM level_aliases WHERE normalized=%s",
                    (_normalized(label),),
                ).fetchone()
            if not found:
                self.conn.execute(
                    """INSERT INTO teaching_levels(name,category) VALUES (%s,'special')
                    ON CONFLICT (name) DO NOTHING""",
                    (label,),
                )
                found = self.conn.execute(
                    "SELECT id FROM teaching_levels WHERE name=%s", (label,)
                ).fetchone()
            self.conn.execute(
                """INSERT INTO mentor_profile_levels(profile_id,level_id)
                VALUES (%s,%s) ON CONFLICT DO NOTHING""",
                (profile_id, found["id"]),
            )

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
