"""Directory repository: import/provenance SQL on the caller's connection (US1, US5).

No commits, HTTP errors or authorization decisions here. Every statement is
parameterized and scoped to ``(source, source_id)`` for imported records.
"""

import unicodedata

TUTOR_SOURCE = "trungtamdaykem.com"
PLACEHOLDER_PREFIX = "ext-"


def contact_email(name: str) -> str:
    """Deterministic contact email from a display name (e.g. ten@gmail.com)."""
    decomposed = unicodedata.normalize("NFD", name or "")
    without_marks = "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")
    without_marks = without_marks.replace("đ", "d").replace("Đ", "D")
    slug = "".join(ch for ch in without_marks.lower() if ch.isalnum())
    return f"{slug}@gmail.com" if slug else ""


def placeholder_user_id(source: str, source_id: int) -> str:
    label = source.lower().split(".")[0]
    slug = "".join(ch for ch in label if ch.isalnum())
    return f"{PLACEHOLDER_PREFIX}{slug}-{source_id}"


class DirectoryRepository:
    # -- taxonomy ----------------------------------------------------------

    def subject_by_alias(self, conn, normalized):
        return conn.execute(
            "SELECT subject_id AS id FROM subject_aliases WHERE normalized=%s",
            (normalized,),
        ).fetchone()

    def level_by_alias(self, conn, normalized):
        return conn.execute(
            "SELECT level_id AS id FROM level_aliases WHERE normalized=%s",
            (normalized,),
        ).fetchone()

    def area_by_alias(self, conn, normalized):
        return conn.execute(
            "SELECT area_id AS id FROM area_aliases WHERE normalized=%s",
            (normalized,),
        ).fetchone()

    # -- batches and issues ------------------------------------------------

    def batch_by_checksum(self, conn, checksum):
        return conn.execute(
            """SELECT id FROM import_batches
            WHERE file_checksum=%s
            AND state='completed' AND issue_count=0
            ORDER BY started_at LIMIT 1""",
            (checksum,),
        ).fetchone()

    def start_batch(self, conn, checksum, operator):
        return conn.execute(
            """INSERT INTO import_batches(file_checksum,state,operator)
            VALUES (%s,'running',%s) RETURNING id""",
            (checksum, operator),
        ).fetchone()["id"]

    def finish_batch(self, conn, batch_id, state, counts):
        conn.execute(
            """UPDATE import_batches SET state=%s,input_count=%s,inserted_count=%s,
            updated_count=%s,rejected_count=%s,issue_count=%s,finished_at=now()
            WHERE id=%s""",
            (
                state,
                counts["input"],
                counts["inserted"],
                counts["updated"],
                counts["rejected"],
                counts["issues"],
                batch_id,
            ),
        )

    def add_issue(self, conn, batch_id, issue):
        conn.execute(
            """INSERT INTO import_issues(batch_id,row_number,entity,field,code,raw_label)
            VALUES (%s,%s,%s,%s,%s,%s)""",
            (
                batch_id,
                issue["row_number"],
                issue["entity"],
                issue["field"],
                issue["code"],
                issue["raw_label"],
            ),
        )

    # -- roster ------------------------------------------------------------

    def upsert_roster(self, conn, batch_id, record):
        row = conn.execute(
            """INSERT INTO student_directory
            (student_number,full_name,email,first_import_batch_id,
             last_import_batch_id,imported_at)
            VALUES (%s,%s,%s,%s,%s,now())
            ON CONFLICT (student_number) DO UPDATE SET
            full_name=excluded.full_name,email=excluded.email,
            last_import_batch_id=excluded.last_import_batch_id,imported_at=now()
            RETURNING (xmax=0) AS inserted""",
            (
                record["student_number"],
                record["full_name"],
                record["email"],
                batch_id,
                batch_id,
            ),
        ).fetchone()
        return bool(row["inserted"])

    # -- tutor profiles ----------------------------------------------------

    def profile_by_source(self, conn, source_id):
        return conn.execute(
            """SELECT p.id,p.user_id FROM mentor_profile_sources s
            JOIN mentor_profiles p ON p.id=s.profile_id
            WHERE s.source_id=%s""",
            (source_id,),
        ).fetchone()

    def insert_external_profile(self, conn, batch_id, record):
        user_id = placeholder_user_id(TUTOR_SOURCE, record["source_id"])
        conn.execute(
            """INSERT INTO users(id,name,role) VALUES (%s,%s,'mentor')
            ON CONFLICT (id) DO UPDATE SET name=excluded.name""",
            (user_id, record["public_name"]),
        )
        conn.execute(
            """INSERT INTO user_roles(user_id,role) VALUES (%s,'mentor')
            ON CONFLICT DO NOTHING""",
            (user_id,),
        )
        profile_id = conn.execute(
            """INSERT INTO mentor_profiles
            (user_id,public_name,occupation,school,major,graduation_year,
             bio,email,publication_state,review_state,
             first_import_batch_id,last_import_batch_id)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,'draft','pending',%s,%s)
            RETURNING id""",
            (
                user_id,
                record["public_name"],
                record["occupation"],
                record["school"],
                record["major"],
                record["graduation_year"],
                record["note"],
                contact_email(record["public_name"]),
                batch_id,
                batch_id,
            ),
        ).fetchone()["id"]
        conn.execute(
            """INSERT INTO mentor_profile_sources
            (profile_id,source_id,import_batch_id)
            VALUES (%s,%s,%s)""",
            (profile_id, record["source_id"], batch_id),
        )
        return profile_id

    def touch_profile_source(self, conn, batch_id, profile_id, record):
        """Refresh source-controlled fields; never ownership or moderation state."""
        conn.execute(
            """UPDATE mentor_profiles SET
            public_name=CASE WHEN user_id IS NULL OR user_id LIKE 'ext-%%' THEN %s ELSE public_name END,
            occupation=CASE WHEN user_id IS NULL OR user_id LIKE 'ext-%%' THEN %s ELSE occupation END,
            school=CASE WHEN user_id IS NULL OR user_id LIKE 'ext-%%' THEN %s ELSE school END,
            major=CASE WHEN user_id IS NULL OR user_id LIKE 'ext-%%' THEN %s ELSE major END,
            graduation_year=CASE WHEN user_id IS NULL OR user_id LIKE 'ext-%%' THEN %s ELSE graduation_year END,
            bio=CASE WHEN user_id IS NULL OR user_id LIKE 'ext-%%' THEN %s ELSE bio END,
            email=CASE WHEN user_id IS NULL OR user_id LIKE 'ext-%%' THEN %s ELSE email END,
            last_import_batch_id=%s,updated_at=now()
            WHERE id=%s""",
            (
                record["public_name"],
                record["occupation"],
                record["school"],
                record["major"],
                record["graduation_year"],
                record["note"],
                contact_email(record["public_name"]),
                batch_id,
                profile_id,
            ),
        )
        conn.execute(
            """UPDATE mentor_profile_sources SET import_batch_id=%s
            WHERE profile_id=%s""",
            (batch_id, profile_id),
        )

    def link_profile_subject(self, conn, profile_id, subject_id):
        conn.execute(
            """INSERT INTO mentor_profile_subjects(profile_id,subject_id)
            VALUES (%s,%s) ON CONFLICT DO NOTHING""",
            (profile_id, subject_id),
        )

    def link_profile_level(self, conn, profile_id, level_id):
        conn.execute(
            """INSERT INTO mentor_profile_levels(profile_id,level_id)
            VALUES (%s,%s) ON CONFLICT DO NOTHING""",
            (profile_id, level_id),
        )

    def link_profile_area(self, conn, profile_id, area_id):
        conn.execute(
            """INSERT INTO mentor_profile_areas(profile_id,area_id)
            VALUES (%s,%s) ON CONFLICT DO NOTHING""",
            (profile_id, area_id),
        )

    # -- classes -----------------------------------------------------------

    def class_by_source(self, conn, source_id):
        return conn.execute(
            """SELECT id,requester_id FROM classes WHERE source_id=%s""",
            (source_id,),
        ).fetchone()

    def insert_class(self, conn, batch_id, record):
        return conn.execute(
            """INSERT INTO classes
            (source_id,status,sessions_per_week,schedule_summary,
             first_import_batch_id,last_import_batch_id,address,schedule,requirements)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
            RETURNING id""",
            (
                record["source_id"],
                record["status"],
                record["sessions_per_week"],
                record["schedule_summary"],
                batch_id,
                batch_id,
                record["address"],
                record["schedule"],
                record["requirements"],
            ),
        ).fetchone()["id"]

    def touch_class_source(self, conn, batch_id, class_id, record):
        conn.execute(
            """UPDATE classes SET
            status=CASE WHEN requester_id IS NULL THEN %s ELSE status END,
            sessions_per_week=CASE WHEN requester_id IS NULL THEN %s
              ELSE sessions_per_week END,
            schedule_summary=CASE WHEN requester_id IS NULL THEN %s
              ELSE schedule_summary END,
            address=CASE WHEN requester_id IS NULL THEN %s ELSE address END,
            schedule=CASE WHEN requester_id IS NULL THEN %s ELSE schedule END,
            requirements=CASE WHEN requester_id IS NULL THEN %s
              ELSE requirements END,
            last_import_batch_id=%s,updated_at=now()
            WHERE id=%s""",
            (
                record["status"],
                record["sessions_per_week"],
                record["schedule_summary"],
                record["address"],
                record["schedule"],
                record["requirements"],
                batch_id,
                class_id,
            ),
        )

    def link_class_subject(self, conn, class_id, subject_id):
        conn.execute(
            """INSERT INTO class_subjects(class_id,subject_id)
            VALUES (%s,%s) ON CONFLICT DO NOTHING""",
            (class_id, subject_id),
        )

    def link_class_level(self, conn, class_id, level_id):
        conn.execute(
            """INSERT INTO class_levels(class_id,level_id)
            VALUES (%s,%s) ON CONFLICT DO NOTHING""",
            (class_id, level_id),
        )

    def set_class_area(self, conn, class_id, area_id):
        conn.execute(
            """UPDATE classes SET area_id=%s, updated_at=now()
            WHERE id=%s AND requester_id IS NULL""",
            (area_id, class_id),
        )

    # -- rollback ----------------------------------------------------------

    def rollback_counts(self, conn, batch_id):
        deletable = {
            "roster": self._count(
                conn,
                """SELECT count(*) AS n FROM student_directory
                WHERE first_import_batch_id=%s AND last_import_batch_id=%s""",
                batch_id,
            ),
            "profiles": self._count(
                conn,
                """SELECT count(*) AS n FROM mentor_profiles p
                WHERE first_import_batch_id=%s AND last_import_batch_id=%s
                AND p.user_id LIKE 'ext-%%'
                AND NOT EXISTS(SELECT 1 FROM slots s
                  WHERE s.mentor_id=p.user_id OR s.held_by=p.user_id)
                AND NOT EXISTS(SELECT 1 FROM bookings b
                  WHERE b.mentor_id=p.user_id OR b.learner_id=p.user_id)""",
                batch_id,
            ),
            "classes": self._count(
                conn,
                """SELECT count(*) AS n FROM classes c
                WHERE first_import_batch_id=%s AND last_import_batch_id=%s
                AND c.requester_id IS NULL""",
                batch_id,
            ),
        }
        conflicts = {
            "roster": 0,
            "profiles": self._count(
                conn,
                """SELECT count(*) AS n FROM mentor_profiles p
                WHERE first_import_batch_id=%s AND last_import_batch_id=%s
                AND (
                  p.user_id IS NULL OR p.user_id NOT LIKE 'ext-%%'
                  OR EXISTS(SELECT 1 FROM slots s
                    WHERE s.mentor_id=p.user_id OR s.held_by=p.user_id)
                  OR EXISTS(SELECT 1 FROM bookings b
                    WHERE b.mentor_id=p.user_id OR b.learner_id=p.user_id)
                )""",
                batch_id,
            ),
            "classes": self._count(
                conn,
                """SELECT count(*) AS n FROM classes c
                WHERE first_import_batch_id=%s AND last_import_batch_id=%s
                AND c.requester_id IS NOT NULL""",
                batch_id,
            ),
        }
        return deletable, conflicts

    def delete_batch_rows(self, conn, batch_id):
        conn.execute(
            """DELETE FROM student_directory
            WHERE first_import_batch_id=%s AND last_import_batch_id=%s""",
            (batch_id, batch_id),
        )
        conn.execute(
            """WITH gone AS (
              DELETE FROM mentor_profiles p
              WHERE first_import_batch_id=%s AND last_import_batch_id=%s
              AND p.user_id LIKE 'ext-%%'
              AND NOT EXISTS(SELECT 1 FROM slots s
                WHERE s.mentor_id=p.user_id OR s.held_by=p.user_id)
              AND NOT EXISTS(SELECT 1 FROM bookings b
                WHERE b.mentor_id=p.user_id OR b.learner_id=p.user_id)
              RETURNING p.user_id
            )
            DELETE FROM users WHERE id IN (SELECT user_id FROM gone)""",
            (batch_id, batch_id),
        )
        conn.execute(
            """DELETE FROM classes c
            WHERE first_import_batch_id=%s AND last_import_batch_id=%s
            AND c.requester_id IS NULL""",
            (batch_id, batch_id),
        )

    def mark_rolled_back(self, conn, batch_id):
        conn.execute(
            "UPDATE import_batches SET state='rolled_back',finished_at=now() WHERE id=%s",
            (batch_id,),
        )

    @staticmethod
    def _count(conn, query, batch_id):
        return conn.execute(query, (batch_id, batch_id)).fetchone()["n"]
