-- Mentor connections before booking (SCRUM-107, spec 008).
-- Additive and idempotent: PA3 bookings, learning-core tables and profiles stay intact.

CREATE TABLE IF NOT EXISTS connections (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 learner_id text NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 mentor_id  text NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 status text NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'accepted', 'declined')),
 message text NOT NULL DEFAULT '' CHECK (char_length(message) <= 500),
 course  text NOT NULL DEFAULT '' CHECK (char_length(course) <= 100),
 created_at timestamptz NOT NULL DEFAULT now(),
 responded_at timestamptz,
 CHECK (learner_id <> mentor_id),
 CHECK (
  (status = 'pending' AND responded_at IS NULL)
  OR (status IN ('accepted', 'declined') AND responded_at IS NOT NULL)
 )
);

-- One live request per pair. A request after a decline replaces the declined row.
CREATE UNIQUE INDEX IF NOT EXISTS connections_live_pair
 ON connections (learner_id, mentor_id) WHERE status IN ('pending', 'accepted');
CREATE INDEX IF NOT EXISTS connections_mentor ON connections (mentor_id, status);
CREATE INDEX IF NOT EXISTS connections_learner ON connections (learner_id, created_at DESC);

-- Row-level security: a row is visible and deletable only by its learner and mentor.
-- Policies avoid subqueries on users to prevent recursion with users_read.
ALTER TABLE connections ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS connection_participant_read ON connections;
CREATE POLICY connection_participant_read ON connections FOR SELECT TO mentora_app
 USING (
  learner_id = current_setting('mentora.user_id', true)
  OR mentor_id = current_setting('mentora.user_id', true)
 );

DROP POLICY IF EXISTS connection_learner_insert ON connections;
CREATE POLICY connection_learner_insert ON connections FOR INSERT TO mentora_app
 WITH CHECK (
  learner_id = current_setting('mentora.user_id', true)
  AND status = 'pending'
 );

DROP POLICY IF EXISTS connection_mentor_update ON connections;
CREATE POLICY connection_mentor_update ON connections FOR UPDATE TO mentora_app
 USING (
  mentor_id = current_setting('mentora.user_id', true)
  AND status = 'pending'
 )
 WITH CHECK (
  mentor_id = current_setting('mentora.user_id', true)
  AND status IN ('accepted', 'declined')
 );

DROP POLICY IF EXISTS connection_participant_delete ON connections;
CREATE POLICY connection_participant_delete ON connections FOR DELETE TO mentora_app
 USING (
  learner_id = current_setting('mentora.user_id', true)
  OR mentor_id = current_setting('mentora.user_id', true)
 );

GRANT SELECT, INSERT, UPDATE, DELETE ON connections TO mentora_app;

-- Resolve a connection party's display name even when production Supabase RLS
-- (users_read) hides learner/unpublished-mentor rows in public.users. Only
-- returns a name to the user themselves or someone sharing a connection row.
CREATE OR REPLACE FUNCTION connection_party_name(uid text) RETURNS text
 LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog, public AS $$
 SELECT u.name FROM public.users u
 WHERE u.id = uid
   AND (
    u.id = current_setting('mentora.user_id', true)
    OR EXISTS (
     SELECT 1 FROM public.connections c
     WHERE (c.learner_id = u.id AND c.mentor_id = current_setting('mentora.user_id', true))
        OR (c.mentor_id = u.id AND c.learner_id = current_setting('mentora.user_id', true))
    )
   )
$$;
REVOKE ALL ON FUNCTION connection_party_name(text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION connection_party_name(text) TO mentora_app;

DO $$ BEGIN
 IF EXISTS (SELECT FROM pg_roles WHERE rolname = 'anon') THEN
  REVOKE ALL ON connections FROM anon;
 END IF;
 IF EXISTS (SELECT FROM pg_roles WHERE rolname = 'authenticated') THEN
  REVOKE ALL ON connections FROM authenticated;
 END IF;
END $$;
