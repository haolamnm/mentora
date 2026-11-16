-- 010: one bio column, a contact email, and no legacy arrays/delivery mode.
-- Subjects and levels stay normalized in mentor_profile_subjects/levels.

ALTER TABLE mentor_profiles ADD COLUMN IF NOT EXISTS email text;

DO $$ BEGIN
 IF EXISTS (SELECT 1 FROM information_schema.columns
   WHERE table_schema='public' AND table_name='mentor_profiles'
     AND column_name='source_note') THEN
  UPDATE mentor_profiles
  SET bio = left(source_note, 2000)
  WHERE length(trim(source_note)) > 0 AND bio = '';
 END IF;
END $$;

ALTER TABLE mentor_profiles DROP COLUMN IF EXISTS source_note;
ALTER TABLE mentor_profiles DROP COLUMN IF EXISTS school_level;
ALTER TABLE mentor_profiles DROP COLUMN IF EXISTS subjects;
ALTER TABLE mentor_profiles DROP COLUMN IF EXISTS delivery_mode;

ALTER TABLE mentor_profiles DROP CONSTRAINT IF EXISTS mentor_profiles_email_check;
ALTER TABLE mentor_profiles ADD CONSTRAINT mentor_profiles_email_check
 CHECK (email IS NULL OR email ~* '^[^@[:space:]]+@[^@[:space:]]+\.[^@[:space:]]+$');

CREATE INDEX IF NOT EXISTS mentor_profiles_email ON mentor_profiles(email);

-- A mentor publishing a profile may add subjects/levels and replace the joins.
GRANT DELETE ON mentor_profile_subjects, mentor_profile_levels, mentor_profile_areas TO mentora_app;
GRANT INSERT ON subjects, teaching_levels TO mentora_app;

DROP POLICY IF EXISTS catalogue_insert ON subjects;
CREATE POLICY catalogue_insert ON subjects FOR INSERT TO mentora_app
 WITH CHECK (mentora_has_role('mentor'));

DROP POLICY IF EXISTS catalogue_insert ON teaching_levels;
CREATE POLICY catalogue_insert ON teaching_levels FOR INSERT TO mentora_app
 WITH CHECK (mentora_has_role('mentor'));
