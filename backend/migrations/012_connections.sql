-- Mentor connections before booking (specs/008-mentor-connections, FG2/FG3).
-- One accepted connection per learner-mentor pair gates open times and booking.
-- Additive and idempotent; existing confirmed bookings are untouched.

CREATE TABLE IF NOT EXISTS connections (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 learner_id text NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 mentor_id text NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 status text NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','accepted','declined')),
 message text NOT NULL DEFAULT '' CHECK (length(message) <= 500),
 course text NOT NULL DEFAULT '' CHECK (length(course) <= 100),
 created_at timestamptz NOT NULL DEFAULT now(),
 responded_at timestamptz,
 CHECK (learner_id <> mentor_id),
 CHECK (
  (status = 'pending' AND responded_at IS NULL)
  OR (status IN ('accepted','declined') AND responded_at IS NOT NULL)
 )
);

CREATE UNIQUE INDEX IF NOT EXISTS connections_live_pair
 ON connections (learner_id, mentor_id) WHERE status IN ('pending','accepted');
CREATE INDEX IF NOT EXISTS connections_mentor
 ON connections (mentor_id, status);

-- SECURITY DEFINER keeps the publish check independent of users/profile RLS.
CREATE OR REPLACE FUNCTION mentor_is_published(mentor text) RETURNS boolean
 LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog, public AS $$
 SELECT EXISTS(
  SELECT 1 FROM public.users u
  JOIN public.mentor_profiles p ON p.user_id = u.id
  WHERE u.id = mentor AND u.role = 'mentor' AND p.published
 )
$$;
REVOKE ALL ON FUNCTION mentor_is_published(text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION mentor_is_published(text) TO mentora_app;

ALTER TABLE connections ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS connection_read ON connections;
CREATE POLICY connection_read ON connections FOR SELECT TO mentora_app
 USING (
  learner_id = current_setting('mentora.user_id', true)
  OR mentor_id = current_setting('mentora.user_id', true)
 );

DROP POLICY IF EXISTS connection_insert ON connections;
CREATE POLICY connection_insert ON connections FOR INSERT TO mentora_app
 WITH CHECK (
  learner_id = current_setting('mentora.user_id', true)
  AND status = 'pending'
  AND responded_at IS NULL
  AND public.mentor_is_published(mentor_id)
 );

DROP POLICY IF EXISTS connection_respond ON connections;
CREATE POLICY connection_respond ON connections FOR UPDATE TO mentora_app
 USING (
  mentor_id = current_setting('mentora.user_id', true)
  AND status = 'pending'
 )
 WITH CHECK (
  mentor_id = current_setting('mentora.user_id', true)
  AND status IN ('accepted','declined')
  AND responded_at IS NOT NULL
 );

-- A declined request can be re-opened by its learner as a fresh pending request.
DROP POLICY IF EXISTS connection_reopen ON connections;
CREATE POLICY connection_reopen ON connections FOR UPDATE TO mentora_app
 USING (
  learner_id = current_setting('mentora.user_id', true)
  AND status = 'declined'
 )
 WITH CHECK (
  learner_id = current_setting('mentora.user_id', true)
  AND status = 'pending'
  AND responded_at IS NULL
 );

DROP POLICY IF EXISTS connection_delete ON connections;
CREATE POLICY connection_delete ON connections FOR DELETE TO mentora_app
 USING (
  learner_id = current_setting('mentora.user_id', true)
  OR mentor_id = current_setting('mentora.user_id', true)
 );

GRANT SELECT, INSERT, UPDATE, DELETE ON connections TO mentora_app;
GRANT EXECUTE ON FUNCTION mentor_is_published(text) TO mentora_app;
