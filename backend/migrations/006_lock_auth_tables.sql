-- Lock the identity tables this sprint added (S4-05/S4-07) on hosts that expose
-- the schema over an HTTP data API, such as Supabase.
--
-- Supabase grants anon/authenticated SELECT on every new public table by default.
-- These three tables hold verified emails, Google subjects, single-use CSRF
-- states and pending signup tickets, so an unauthenticated caller must not read
-- them. The application is unaffected: it connects as the table owner (which
-- bypasses RLS) and ``mentora_app`` was never granted access to these tables.
--
-- No policies are added on purpose: with RLS enabled and no policy, every
-- non-owner role gets zero rows. The revoke is guarded so the same migration
-- also runs on a plain PostgreSQL host without Supabase's roles.

ALTER TABLE identities ENABLE ROW LEVEL SECURITY;
ALTER TABLE oauth_states ENABLE ROW LEVEL SECURITY;
ALTER TABLE signup_tickets ENABLE ROW LEVEL SECURITY;

DO $$ BEGIN
 IF EXISTS (SELECT FROM pg_roles WHERE rolname = 'anon') THEN
  REVOKE ALL ON identities, oauth_states, signup_tickets FROM anon;
 END IF;
 IF EXISTS (SELECT FROM pg_roles WHERE rolname = 'authenticated') THEN
  REVOKE ALL ON identities, oauth_states, signup_tickets FROM authenticated;
 END IF;
END $$;
