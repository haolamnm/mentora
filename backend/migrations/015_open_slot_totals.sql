-- Open times of every mentor in one pass, for ranking the whole catalogue (NFR-05).
-- Same rule as mentor_open_slot_count (002): counts only, no booking row leaves the
-- database. Additive and idempotent.
CREATE OR REPLACE FUNCTION mentors_open_slots() RETURNS TABLE (mentor_id text, open_slots int)
 LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog, public AS $$
 SELECT s.mentor_id, count(*)::int FROM public.slots s
 WHERE s.starts_at > now() AND (s.held_until IS NULL OR s.held_until <= now())
  AND NOT EXISTS (SELECT 1 FROM public.bookings b WHERE b.slot_id = s.id AND b.status = 'confirmed')
 GROUP BY s.mentor_id
$$;
REVOKE ALL ON FUNCTION mentors_open_slots() FROM PUBLIC;
GRANT EXECUTE ON FUNCTION mentors_open_slots() TO mentora_app;
