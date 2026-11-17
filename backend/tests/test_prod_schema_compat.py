"""The shared Supabase database carries the data lane's mentor_profiles shape (uuid id,
publication_state/review_state, no subjects/school_level) and a users_read policy that
reads mentor_profiles. Startup migrations and profile writes must survive that shape.
Everything runs in one transaction that is rolled back, so the test DB is untouched."""

import psycopg
from psycopg.rows import dict_row

from mentora.core.config import settings
from mentora.core.db import MIGRATIONS_DIR, act_as
from mentora.features.learning.models import MentorProfile
from mentora.features.learning.repository import LearningRepository


def reshape_like_production(conn):
    conn.execute(
        """DROP VIEW IF EXISTS mentor_credential_status CASCADE;
        ALTER TABLE mentor_profiles
          DROP COLUMN subjects, DROP COLUMN school_level,
          DROP COLUMN IF EXISTS teaching_scope, DROP COLUMN IF EXISTS out_of_scope,
          DROP COLUMN IF EXISTS publication_state, DROP COLUMN IF EXISTS review_state;
        ALTER TABLE mentor_profiles
          ADD COLUMN publication_state text NOT NULL DEFAULT 'draft',
          ADD COLUMN review_state text NOT NULL DEFAULT 'approved',
          ADD COLUMN public_name text NOT NULL DEFAULT '';
        DROP POLICY IF EXISTS users_read ON users;
        CREATE POLICY users_read ON users FOR SELECT TO mentora_app USING (
          id = current_setting('mentora.user_id', true)
          OR EXISTS (SELECT 1 FROM mentor_profiles p WHERE p.user_id = users.id
                     AND p.published AND p.publication_state = 'published'
                     AND p.review_state = 'approved'))"""
    )


def test_migrations_and_profile_save_on_the_data_lane_shape(client):
    with psycopg.connect(settings.database_url, row_factory=dict_row) as conn:
        try:
            conn.execute("DELETE FROM mentor_profiles")
            reshape_like_production(conn)
            for _ in range(2):  # re-applied on every start, so it must be idempotent
                for path in sorted(MIGRATIONS_DIR.glob("[0-9][0-9][0-9]_*.sql")):
                    conn.execute(path.read_text())

            act_as(conn, "mentor-hao")
            repo = LearningRepository(conn)
            saved = repo.save_profile(
                "mentor-hao", MentorProfile(courses=["cs162"], published=True)
            )
            assert set(saved) == {
                "user_id", "bio", "courses", "subjects", "school_level",
                "published", "teaching_scope", "out_of_scope",
            }  # fmt: skip
            state = conn.execute(
                "SELECT publication_state FROM mentor_profiles WHERE user_id='mentor-hao'"
            ).fetchone()["publication_state"]
            assert state == "published"  # visible through users_read

            act_as(conn, "learner-tri")
            mentors, total = repo.mentors("cs162")
            assert total == 1
            assert [m["user_id"] for m in mentors] == ["mentor-hao"]
        finally:
            conn.rollback()


def test_credential_decision_migration_upgrades_legacy_credentials_without_id(client):
    with psycopg.connect(settings.database_url, row_factory=dict_row) as conn:
        try:
            conn.execute("DROP TABLE credentials CASCADE")
            conn.execute("CREATE TABLE credentials(mentor_id text NOT NULL)")
            conn.execute("INSERT INTO credentials(mentor_id) VALUES ('mentor-hao')")
            migration = (MIGRATIONS_DIR / "005_credential_decisions.sql").read_text()
            conn.execute(migration)

            credential = conn.execute(
                "SELECT id FROM credentials WHERE mentor_id='mentor-hao'"
            ).fetchone()
            assert credential["id"] is not None
            decision = conn.execute(
                """INSERT INTO credential_decisions(credential_id,mentor_id,decided_by,
                outcome,reason) VALUES (%s,'mentor-hao','admin-demo','approved','Verified')
                RETURNING credential_id""",
                (credential["id"],),
            ).fetchone()
            assert decision["credential_id"] == credential["id"]
        finally:
            conn.rollback()
