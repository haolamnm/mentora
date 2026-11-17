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
        goal_tokens=(),
        available_only=False,
        min_rating=None,
        sort_by="match",
        limit=20,
        offset=0,
    ):
        """Filter, score, count and page discovery candidates in PostgreSQL.

        The token expression mirrors ``matching.tokens`` for Unicode letters,
        digits and underscores. Ranking inputs are passed as data, never SQL.
        """
        query = """
            WITH candidates AS MATERIALIZED (
              SELECT p.user_id, u.name, p.bio, p.courses, p.subjects, p.school_level,
                p.teaching_scope, p.out_of_scope,
                mentor_open_slot_count(p.user_id) AS available_slots,
                coalesce(s.credential_status,'unverified') AS credential_status,
                CASE WHEN (rep.value->>'review_count')::int > 0
                  THEN (rep.value->>'overall')::numeric END AS rating,
                coalesce((rep.value->>'review_count')::int, 0) AS review_count,
                ARRAY(
                  SELECT DISTINCT offered.token
                  FROM regexp_split_to_table(
                    lower(concat_ws(' ', p.bio, array_to_string(p.courses, ' '),
                                          array_to_string(p.subjects, ' '))),
                    '[^[:alnum:]_]+'
                  ) AS offered(token)
                  WHERE offered.token <> '' AND offered.token = ANY(%s::text[])
                  ORDER BY offered.token
                ) AS matched_terms,
                (CASE WHEN %s <> '' AND %s=ANY(p.courses) THEN 60 ELSE 0 END
                 + CASE WHEN cardinality(%s::text[]) = 0 THEN 0 ELSE round(
                   30.0 * (
                     SELECT count(DISTINCT offered.token)
                     FROM regexp_split_to_table(
                       lower(concat_ws(' ', p.bio, array_to_string(p.courses, ' '),
                                             array_to_string(p.subjects, ' '))),
                       '[^[:alnum:]_]+'
                     ) AS offered(token)
                     WHERE offered.token <> '' AND offered.token = ANY(%s::text[])
                   ) / cardinality(%s::text[])
                 )::int END
                 + CASE WHEN mentor_open_slot_count(p.user_id) > 0 THEN 10 ELSE 0 END
                ) AS match_score
              FROM mentor_profiles p
              JOIN users u ON u.id=p.user_id
              LEFT JOIN mentor_credential_status s ON s.mentor_id=p.user_id
              CROSS JOIN LATERAL (SELECT mentor_reputation(p.user_id) AS value) rep
              WHERE p.published AND u.role='mentor'
                AND (%s='' OR p.courses @> ARRAY[%s]::text[])
                AND (%s='' OR p.subjects @> ARRAY[%s]::text[])
                AND (%s='' OR lower(p.school_level)=lower(%s))
            ), filtered AS MATERIALIZED (
              SELECT * FROM candidates
              WHERE (NOT %s OR available_slots > 0)
                AND (%s::numeric IS NULL OR rating >= %s::numeric)
            )
        """
        base_params = (
            list(goal_tokens),
            course,
            course,
            list(goal_tokens),
            list(goal_tokens),
            list(goal_tokens),
            course,
            course,
            subject,
            subject,
            level,
            level,
            available_only,
            min_rating,
            min_rating,
        )
        total = self.conn.execute(
            query + " SELECT count(*) AS total FROM filtered", base_params
        ).fetchone()["total"]
        ordering = (
            "rating DESC NULLS LAST, match_score DESC, user_id"
            if sort_by == "rating"
            else "match_score DESC, user_id"
        )
        rows = self.conn.execute(
            query + f" SELECT * FROM filtered ORDER BY {ordering} LIMIT %s OFFSET %s",
            (*base_params, limit, offset),
        ).fetchall()
        return rows, total

    def owner_profile(self, user_id):
        """The mentor's own row, published or not (RLS: own row only)."""
        return self.conn.execute(
            """SELECT user_id,bio,courses,subjects,school_level,published,teaching_scope,out_of_scope
            FROM mentor_profiles WHERE user_id=%s""",
            (user_id,),
        ).fetchone()

    def public_profile(self, mentor_id):
        """Published mentor only; unpublished rows are invisible to everyone else."""
        return self.conn.execute(
            """SELECT p.user_id, u.name, p.bio, p.courses, p.subjects, p.school_level,
              p.teaching_scope, p.out_of_scope,
              mentor_open_slot_count(p.user_id) AS available_slots,
              coalesce(s.credential_status,'unverified') AS credential_status
            FROM mentor_profiles p JOIN users u ON u.id=p.user_id
            LEFT JOIN mentor_credential_status s ON s.mentor_id=p.user_id
            WHERE p.user_id=%s AND p.published AND u.role='mentor'""",
            (mentor_id,),
        ).fetchone()

    def credential_status(self, user_id):
        row = self.conn.execute(
            "SELECT credential_status FROM mentor_credential_status WHERE mentor_id=%s",
            (user_id,),
        ).fetchone()
        return row["credential_status"] if row else "unverified"

    def submit_credential(self, user_id, credential):
        """A pending duplicate is a no-op, so a double submit cannot open two reviews."""
        return self.conn.execute(
            """INSERT INTO credentials(mentor_id,kind,evidence) VALUES (%s,%s,%s)
            ON CONFLICT DO NOTHING
            RETURNING id,mentor_id,kind,evidence,status,submitted_at,decision_reason""",
            (user_id, credential.kind, credential.evidence),
        ).fetchone()

    def credentials(self, user_id):
        """Owner read through RLS: only this mentor's submissions are visible."""
        return self.conn.execute(
            """SELECT id,mentor_id,kind,evidence,status,submitted_at,decision_reason
            FROM credentials WHERE mentor_id=%s ORDER BY submitted_at DESC, id""",
            (user_id,),
        ).fetchall()

    def save_profile(self, user_id, profile):
        return self.conn.execute(
            """INSERT INTO mentor_profiles(user_id,bio,courses,subjects,school_level,published,teaching_scope,out_of_scope)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s) ON CONFLICT(user_id) DO UPDATE SET
            bio=excluded.bio,courses=excluded.courses,subjects=excluded.subjects,
            school_level=excluded.school_level,published=excluded.published,
            teaching_scope=excluded.teaching_scope,out_of_scope=excluded.out_of_scope
            RETURNING user_id,bio,courses,subjects,school_level,published,teaching_scope,out_of_scope""",
            (
                user_id,
                profile.bio,
                profile.courses,
                profile.subjects,
                profile.school_level,
                profile.published,
                profile.teaching_scope,
                profile.out_of_scope,
            ),
        ).fetchone()

    def booking(self, booking_id, user_id, lock=False):
        return self.conn.execute(
            """SELECT * FROM bookings WHERE id=%s AND (learner_id=%s OR mentor_id=%s)"""
            + (" FOR UPDATE" if lock else ""),
            (booking_id, user_id, user_id),
        ).fetchone()

    def brief(self, booking_id):
        return self.conn.execute(
            "SELECT * FROM session_briefs WHERE booking_id=%s", (booking_id,)
        ).fetchone()

    def save_brief(self, booking_id, user_id, brief):
        return self.conn.execute(
            """INSERT INTO session_briefs(booking_id,goal,background,stuck_points,updated_by)
            VALUES (%s,%s,%s,%s,%s) ON CONFLICT(booking_id) DO UPDATE SET
            goal=excluded.goal,background=excluded.background,
            stuck_points=excluded.stuck_points,updated_by=excluded.updated_by,updated_at=now()
            RETURNING *""",
            (booking_id, brief.goal, brief.background, brief.stuck_points, user_id),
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

    def versions(self, workspace_id):
        """History without note bodies: the editor fetches the snapshot it needs."""
        return self.conn.execute(
            """SELECT version,author_id,created_at,length(notes) AS notes_length,
              coalesce(case when jsonb_typeof(whiteboard->'strokes')='array'
                then jsonb_array_length(whiteboard->'strokes') else 0 end,0) AS whiteboard_strokes
            FROM workspace_versions WHERE workspace_id=%s ORDER BY version DESC""",
            (workspace_id,),
        ).fetchall()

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
