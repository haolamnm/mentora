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
                     AND p.review_state = 'approved'));
        ALTER TABLE users ENABLE ROW LEVEL SECURITY"""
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
                "headline", "experience", "languages",
            }  # fmt: skip
            state = conn.execute(
                "SELECT publication_state FROM mentor_profiles WHERE user_id='mentor-hao'"
            ).fetchone()["publication_state"]
            assert state == "published"  # visible through users_read

            act_as(conn, "learner-tri")
            assert [m["user_id"] for m in repo.mentors("cs162")] == ["mentor-hao"]

            # Under users_read RLS, learner rows are hidden from mentors in public.users,
            # so connections must still resolve real party names via connection_party_name.
            from mentora.features.connections.repository import ConnectionRepository

            conn.execute("RESET ROLE")
            conn.execute("DELETE FROM connections")
            act_as(conn, "learner-tri")
            crepo = ConnectionRepository(conn)
            cid = crepo.insert("learner-tri", "mentor-hao", "AVL help", "CS162")
            learner_view = crepo.list_for_learner("learner-tri")
            assert learner_view[0]["mentor_name"] == "Hao Lam (demo)"

            act_as(conn, "mentor-hao")
            inbox = crepo.list_for_mentor("mentor-hao")
            assert len(inbox) == 1
            assert inbox[0]["id"] == cid
            assert inbox[0]["learner_name"] == "Anh Tri (demo)"
            crepo.respond(cid, "accepted")
            accepted = crepo.get(cid)
            assert accepted["status"] == "accepted"
            assert accepted["learner_name"] == "Anh Tri (demo)"

            act_as(conn, "learner-minh")
            assert (
                conn.execute(
                    "SELECT connection_party_name('learner-tri') AS n"
                ).fetchone()["n"]
                is None
            )
        finally:
            conn.rollback()


def test_reconcile_drops_the_hosted_duplicate_connection_policies(client):
    hosted = MIGRATIONS_DIR.parent / "tests" / "fixtures" / "hosted_012_connections.sql"
    with psycopg.connect(settings.database_url, row_factory=dict_row) as conn:
        try:
            conn.execute(hosted.read_text())
            for path in sorted(MIGRATIONS_DIR.glob("[0-9][0-9][0-9]_*.sql")):
                conn.execute(path.read_text())
            policies = {
                r["policyname"]
                for r in conn.execute(
                    "SELECT policyname FROM pg_policies WHERE tablename='connections'"
                ).fetchall()
            }
            assert policies == {
                "connection_participant_read",
                "connection_learner_insert",
                "connection_mentor_update",
                "connection_participant_delete",
            }
            assert not conn.execute(
                "SELECT 1 FROM pg_proc WHERE proname='mentor_is_published'"
            ).fetchone()
        finally:
            conn.rollback()
