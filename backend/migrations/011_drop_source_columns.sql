-- 011: drop source/source_url/origin columns. Idempotency now uses source_id
-- (tutors, classes) and the file checksum (import batches). This assumes a
-- single source per dataset; multi-source provenance is intentionally gone.

DROP INDEX IF EXISTS classes_source_unique;
ALTER TABLE mentor_profile_sources DROP CONSTRAINT IF EXISTS mentor_profile_sources_source_source_id_key;

ALTER TABLE classes DROP COLUMN IF EXISTS source;
ALTER TABLE classes DROP COLUMN IF EXISTS source_url;
ALTER TABLE mentor_profile_sources DROP COLUMN IF EXISTS source;
ALTER TABLE mentor_profile_sources DROP COLUMN IF EXISTS source_url;
ALTER TABLE mentor_profiles DROP COLUMN IF EXISTS origin;
ALTER TABLE import_batches DROP COLUMN IF EXISTS source;
ALTER TABLE subject_aliases DROP COLUMN IF EXISTS source;
ALTER TABLE level_aliases DROP COLUMN IF EXISTS source;
ALTER TABLE area_aliases DROP COLUMN IF EXISTS source;

DO $$
DECLARE r record;
BEGIN
  FOR r IN
    SELECT conname FROM pg_constraint
    WHERE conrelid='classes'::regclass AND contype='c'
      AND pg_get_constraintdef(oid) LIKE '%source%'
  LOOP
    EXECUTE format('ALTER TABLE classes DROP CONSTRAINT %I', r.conname);
  END LOOP;
END $$;

CREATE UNIQUE INDEX IF NOT EXISTS mentor_profile_sources_source_id_key
 ON mentor_profile_sources(source_id);
CREATE UNIQUE INDEX IF NOT EXISTS classes_source_id_key
 ON classes(source_id) WHERE source_id IS NOT NULL;
