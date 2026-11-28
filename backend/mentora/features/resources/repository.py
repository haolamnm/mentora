"""Parameterized SQL for course resources."""

from uuid import UUID


class ResourceRepository:
    def __init__(self, conn):
        self.conn = conn

    def course_exists(self, course_code: str) -> bool:
        return bool(
            self.conn.execute(
                "SELECT 1 FROM courses WHERE code=%s", (course_code,)
            ).fetchone()
        )

    def published_profile(self, mentor_id: str) -> bool:
        return bool(
            self.conn.execute(
                "SELECT 1 FROM mentor_profiles WHERE user_id=%s AND published",
                (mentor_id,),
            ).fetchone()
        )

    def insert(self, mentor_id: str, metadata, stored):
        return self.conn.execute(
            """INSERT INTO resources
              (mentor_id,course_code,title,topic,week,filename,content_type,size_bytes,storage_key)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
            RETURNING id,mentor_id,course_code,title,topic,week,filename,content_type,
              size_bytes,status,created_at""",
            (
                mentor_id,
                metadata.course_code,
                metadata.title,
                metadata.topic,
                metadata.week,
                stored.filename,
                stored.content_type,
                stored.size_bytes,
                stored.key,
            ),
        ).fetchone()

    def list(
        self,
        user_id: str,
        course_code: str = "",
        include_own: bool = False,
        include_all: bool = False,
    ):
        return self.conn.execute(
            """SELECT id,mentor_id,course_code,title,topic,week,filename,content_type,
              size_bytes,status,created_at
            FROM resources
            WHERE (%s='' OR course_code=%s)
              AND (%s OR status='active' OR (%s AND mentor_id=%s))
            ORDER BY created_at DESC,id""",
            (course_code, course_code, include_all, include_own, user_id),
        ).fetchall()

    def active(self, resource_id):
        return self.conn.execute(
            """SELECT id,mentor_id,course_code,title,topic,week,filename,content_type,
              size_bytes,status,storage_key,created_at
            FROM resources WHERE id=%s AND status='active'""",
            (resource_id,),
        ).fetchone()

    def owned(self, resource_id: UUID, mentor_id: str):
        return self.conn.execute(
            "SELECT id,storage_key,status FROM resources WHERE id=%s AND mentor_id=%s",
            (resource_id, mentor_id),
        ).fetchone()

    def remove(self, resource_id: UUID, mentor_id: str):
        return self.conn.execute(
            """UPDATE resources SET status='removed',removed_at=coalesce(removed_at,now())
            WHERE id=%s AND mentor_id=%s AND status <> 'removed'
            RETURNING id,storage_key""",
            (resource_id, mentor_id),
        ).fetchone()

    def resource(self, resource_id: UUID):
        return self.conn.execute(
            "SELECT id,mentor_id,status,storage_key FROM resources WHERE id=%s",
            (resource_id,),
        ).fetchone()

    def report(self, resource_id: UUID, reporter_id: str, reason: str):
        return self.conn.execute(
            """INSERT INTO resource_reports(resource_id,reporter_id,reason)
            VALUES (%s,%s,%s)
            RETURNING id,resource_id,reporter_id,reason,status,created_at,resolved_at""",
            (resource_id, reporter_id, reason),
        ).fetchone()

    def report_belongs(self, resource_id: UUID, report_id) -> bool:
        return bool(
            self.conn.execute(
                "SELECT 1 FROM resource_reports WHERE id=%s AND resource_id=%s",
                (report_id, resource_id),
            ).fetchone()
        )

    def reports(self, status: str = "open"):
        return self.conn.execute(
            """SELECT id,resource_id,reporter_id,reason,status,created_at,resolved_at
            FROM resource_reports
            WHERE (%s='' OR status=%s)
            ORDER BY created_at DESC,id DESC""",
            (status, status),
        ).fetchall()

    def moderate(
        self, resource_id: UUID, report_id, admin_id: str, action: str, reason: str
    ):
        current = self.conn.execute(
            "SELECT id,status,storage_key FROM resources WHERE id=%s FOR UPDATE",
            (resource_id,),
        ).fetchone()
        if not current:
            return None
        if action in ("hide", "restore") and current["status"] == "removed":
            return {"_removed": True}

        if action == "dismiss":
            if not report_id:
                return None
            report = self.conn.execute(
                """UPDATE resource_reports SET status='dismissed',resolved_at=now()
                WHERE id=%s AND resource_id=%s AND status='open'
                RETURNING id""",
                (report_id, resource_id),
            ).fetchone()
            if not report:
                return None
            audit = self.conn.execute(
                """INSERT INTO moderation_actions(resource_id,report_id,decided_by,action,reason)
                VALUES (%s,%s,%s,%s,%s)
                RETURNING action,reason,decided_by,decided_at""",
                (resource_id, report_id, admin_id, action, reason),
            ).fetchone()
            return {"resource_id": resource_id, "status": current["status"], **audit}

        status = {"hide": "hidden", "restore": "active", "remove": "removed"}[action]
        row = self.conn.execute(
            """UPDATE resources SET status=%s,removed_at=
              CASE WHEN %s='removed' THEN coalesce(removed_at,now()) ELSE NULL END
            WHERE id=%s
            RETURNING id AS resource_id,status""",
            (status, status, resource_id),
        ).fetchone()
        if not row:
            return None
        audit = self.conn.execute(
            """INSERT INTO moderation_actions(resource_id,report_id,decided_by,action,reason)
            VALUES (%s,%s,%s,%s,%s)
            RETURNING action,reason,decided_by,decided_at""",
            (resource_id, report_id, admin_id, action, reason),
        ).fetchone()
        if report_id:
            self.conn.execute(
                "UPDATE resource_reports SET status='actioned',resolved_at=now() WHERE id=%s",
                (report_id,),
            )
        extra = {"_storage_key": current["storage_key"]} if action == "remove" else {}
        return {**row, **audit, **extra}

    def courses(self):
        return self.conn.execute(
            "SELECT code,name,level,created_at FROM courses ORDER BY code"
        ).fetchall()

    def create_course(self, course):
        return self.conn.execute(
            """INSERT INTO courses(code,name,level) VALUES (%s,%s,%s)
            RETURNING code,name,level,created_at""",
            (course.code, course.name, course.level),
        ).fetchone()

    def update_course(self, code: str, course):
        return self.conn.execute(
            """UPDATE courses SET name=%s,level=%s WHERE code=%s
            RETURNING code,name,level,created_at""",
            (course.name, course.level, code),
        ).fetchone()
