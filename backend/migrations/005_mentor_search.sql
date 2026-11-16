-- S4-07 (gap closure) + S4-08 support. Additive, forward-only, idempotent.
-- Rollback: no automatic down-migration. Drop the trigger, the 3-arg function and the
-- two indexes named below; no row data is changed by this file.

-- S4-07: mentor_profiles.courses is a text[] (arrays cannot carry a foreign key), so
-- enforce "known course, no duplicates" with a trigger. Existing rows are not rewritten;
-- the rule applies to new inserts and to updates of the courses column.
CREATE OR REPLACE FUNCTION mentor_profiles_validate() RETURNS trigger
 LANGUAGE plpgsql SET search_path=pg_catalog,public AS $$
BEGIN
 IF cardinality(NEW.courses) <> (SELECT count(DISTINCT c) FROM unnest(NEW.courses) AS c) THEN
  RAISE EXCEPTION 'mentor_profiles: duplicate course' USING ERRCODE='unique_violation';
 END IF;
 IF EXISTS (SELECT 1 FROM unnest(NEW.courses) AS c
            WHERE NOT EXISTS (SELECT 1 FROM public.courses k WHERE k.code=c)) THEN
  RAISE EXCEPTION 'mentor_profiles: unknown course code' USING ERRCODE='foreign_key_violation';
 END IF;
 RETURN NEW;
END $$;
DROP TRIGGER IF EXISTS mentor_profiles_validate ON mentor_profiles;
CREATE TRIGGER mentor_profiles_validate BEFORE INSERT OR UPDATE OF courses ON mentor_profiles
 FOR EACH ROW EXECUTE FUNCTION mentor_profiles_validate();

-- S4-08 query indexes.
CREATE INDEX IF NOT EXISTS mentor_profiles_level_idx ON mentor_profiles (lower(school_level)) WHERE published;
CREATE INDEX IF NOT EXISTS slots_mentor_start_idx ON slots (mentor_id, starts_at);

-- S4-08: open-slot count inside an optional window. SECURITY DEFINER for the same reason
-- as the 1-arg version in 002: occupancy must be seen across users, not hidden by RLS.
CREATE OR REPLACE FUNCTION mentor_open_slot_count(mentor text, window_start timestamptz, window_end timestamptz)
 RETURNS integer LANGUAGE sql STABLE SECURITY DEFINER SET search_path=pg_catalog,public AS $$
 SELECT count(*)::int FROM public.slots s WHERE s.mentor_id=mentor AND s.starts_at>now()
  AND (window_start IS NULL OR s.starts_at>=window_start)
  AND (window_end IS NULL OR s.starts_at<window_end)
  AND (s.held_until IS NULL OR s.held_until<=now())
  AND NOT EXISTS(SELECT 1 FROM public.bookings b WHERE b.slot_id=s.id AND b.status='confirmed')
$$;
REVOKE ALL ON FUNCTION mentor_open_slot_count(text,timestamptz,timestamptz) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION mentor_open_slot_count(text,timestamptz,timestamptz) TO mentora_app;
