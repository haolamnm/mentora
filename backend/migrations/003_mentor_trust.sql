-- Mentor card trust information (Tri, S4-04 follow-up, 2026-11-15).
-- Self-reported profile fields are labelled as such in the UI; the track record is
-- derived only from stored, completed sessions, and exposes aggregates, never learners.
ALTER TABLE mentor_profiles
  ADD COLUMN IF NOT EXISTS headline text NOT NULL DEFAULT '' CHECK (length(headline) <= 120),
  ADD COLUMN IF NOT EXISTS experience text NOT NULL DEFAULT '' CHECK (length(experience) <= 1000),
  ADD COLUMN IF NOT EXISTS languages text[] NOT NULL DEFAULT '{}',
  ADD COLUMN IF NOT EXISTS avatar_url text CHECK (avatar_url IS NULL OR (avatar_url ~ '^https://' AND length(avatar_url) <= 500)),
  ADD COLUMN IF NOT EXISTS created_at timestamptz NOT NULL DEFAULT now();

CREATE OR REPLACE FUNCTION mentor_track_record(mentor text)
 RETURNS TABLE(sessions_completed integer, learners_helped integer, returning_learners integer,
               hours_taught numeric, bookings_last_30_days integer)
 LANGUAGE sql STABLE SECURITY DEFINER SET search_path=pg_catalog,public AS $$
 WITH done AS (
   SELECT b.learner_id, s.starts_at, s.ends_at
   FROM public.bookings b
   JOIN public.workspaces w ON w.booking_id = b.id AND w.completed_at IS NOT NULL
   JOIN public.slots s ON s.id = b.slot_id
   WHERE b.mentor_id = mentor AND b.status = 'confirmed'
 )
 SELECT
   (SELECT count(*)::int FROM done),
   (SELECT count(DISTINCT learner_id)::int FROM done),
   (SELECT count(*)::int FROM (SELECT learner_id FROM done GROUP BY learner_id HAVING count(*) > 1) r),
   (SELECT coalesce(round((sum(extract(epoch FROM ends_at - starts_at)) / 3600.0)::numeric, 1), 0) FROM done),
   (SELECT count(*)::int FROM public.bookings b
     WHERE b.mentor_id = mentor AND b.status = 'confirmed' AND b.created_at > now() - interval '30 days')
$$;
REVOKE ALL ON FUNCTION mentor_track_record(text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION mentor_track_record(text) TO mentora_app;
