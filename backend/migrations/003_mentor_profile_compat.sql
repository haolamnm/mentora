-- Compatibility for databases whose mentor_profiles came from the data-lane import
-- (uuid id, subjects in mentor_profile_subjects) instead of 002_learning.sql.
-- Named 003_* so it sorts after 003_auth_identity.sql and BEFORE 004, which indexes
-- mentor_profiles(subjects). Additive and idempotent; a no-op on databases built
-- from 002 (the columns already exist). Existing rows and the join tables are untouched.
DO $$
BEGIN
 IF NOT EXISTS (SELECT 1 FROM information_schema.columns
   WHERE table_schema='public' AND table_name='mentor_profiles' AND column_name='subjects') THEN
  ALTER TABLE mentor_profiles ADD COLUMN subjects text[] NOT NULL DEFAULT '{}';
  -- One-time backfill from the normalised join table, casefolded like MentorProfile tags.
  IF to_regclass('public.mentor_profile_subjects') IS NOT NULL AND to_regclass('public.subjects') IS NOT NULL THEN
   UPDATE mentor_profiles p SET subjects = COALESCE((
     SELECT array_agg(DISTINCT lower(s.name) ORDER BY lower(s.name))
     FROM mentor_profile_subjects mps JOIN subjects s ON s.id = mps.subject_id
     WHERE mps.profile_id = p.id), '{}');
  END IF;
 END IF;
END $$;
ALTER TABLE mentor_profiles ADD COLUMN IF NOT EXISTS school_level text NOT NULL DEFAULT '';

-- 002 recreates mentor_profile_write on every start with a subquery on users. On
-- databases that also carry the data lane's users_read policy (which reads
-- mentor_profiles) that pair recurses: "infinite recursion detected in policy".
-- Same rule (owner AND role=mentor), evaluated by a SECURITY DEFINER lookup so it
-- does not go through users' row policies. Runs after 002 on every start, so it wins.
CREATE OR REPLACE FUNCTION mentora_is_mentor(uid text) RETURNS boolean
 LANGUAGE sql STABLE SECURITY DEFINER SET search_path=pg_catalog,public AS $$
 SELECT EXISTS(SELECT 1 FROM public.users WHERE id=uid AND role='mentor')
$$;
REVOKE ALL ON FUNCTION mentora_is_mentor(text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION mentora_is_mentor(text) TO mentora_app;
DROP POLICY IF EXISTS mentor_profile_write ON mentor_profiles;
CREATE POLICY mentor_profile_write ON mentor_profiles FOR ALL TO mentora_app
 USING (user_id=current_setting('mentora.user_id',true))
 WITH CHECK (user_id=current_setting('mentora.user_id',true) AND mentora_is_mentor(user_id));

-- The data lane's users_read policy only shows a mentor's user row to others when
-- publication_state='published' AND review_state='approved'. The app writes only the
-- older `published` flag, so a self-published mentor would stay invisible. Add both
-- columns where missing (same names and defaults as the data lane) and keep
-- publication_state in step with `published`. Admin 'hidden' and review_state are
-- never changed here, so the review gate still applies.
ALTER TABLE mentor_profiles ADD COLUMN IF NOT EXISTS publication_state text NOT NULL DEFAULT 'draft';
ALTER TABLE mentor_profiles ADD COLUMN IF NOT EXISTS review_state text NOT NULL DEFAULT 'approved';
CREATE OR REPLACE FUNCTION mentora_sync_publication() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF NEW.published AND NEW.publication_state = 'draft' THEN
  NEW.publication_state := 'published';
 ELSIF NOT NEW.published AND NEW.publication_state = 'published' THEN
  NEW.publication_state := 'draft';
 END IF;
 RETURN NEW;
END $$;
DROP TRIGGER IF EXISTS mentor_profiles_sync_publication ON mentor_profiles;
CREATE TRIGGER mentor_profiles_sync_publication BEFORE INSERT OR UPDATE OF published ON mentor_profiles
 FOR EACH ROW EXECUTE FUNCTION mentora_sync_publication();
