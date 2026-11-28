-- Real mentor-card profile details (FG2 / UC-02, UC-06).
-- Additive and idempotent: existing profiles keep working with empty defaults.
-- The API returns these stored values; the frontend must not invent them.

ALTER TABLE mentor_profiles ADD COLUMN IF NOT EXISTS headline text NOT NULL DEFAULT '';
ALTER TABLE mentor_profiles ADD COLUMN IF NOT EXISTS experience text NOT NULL DEFAULT '';
ALTER TABLE mentor_profiles ADD COLUMN IF NOT EXISTS languages text[] NOT NULL DEFAULT '{}';

DO $$
BEGIN
 IF NOT EXISTS (
  SELECT 1 FROM pg_constraint WHERE conname = 'mentor_profiles_headline_check'
 ) THEN
  ALTER TABLE mentor_profiles
   ADD CONSTRAINT mentor_profiles_headline_check CHECK (length(headline) <= 120);
 END IF;

 IF NOT EXISTS (
  SELECT 1 FROM pg_constraint WHERE conname = 'mentor_profiles_experience_check'
 ) THEN
  ALTER TABLE mentor_profiles
   ADD CONSTRAINT mentor_profiles_experience_check CHECK (length(experience) <= 1000);
 END IF;

 IF NOT EXISTS (
  SELECT 1 FROM pg_constraint WHERE conname = 'mentor_profiles_languages_check'
 ) THEN
  ALTER TABLE mentor_profiles
   ADD CONSTRAINT mentor_profiles_languages_check
   CHECK (cardinality(languages) <= 10);
 END IF;
END $$;
