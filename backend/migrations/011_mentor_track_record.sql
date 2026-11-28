-- Stored mentor track record for discovery cards (FG2).
-- Aggregates only completed sessions; no learner identity leaves the database.
-- Additive and idempotent.

CREATE INDEX IF NOT EXISTS bookings_mentor_created
 ON bookings (mentor_id, created_at DESC);

CREATE INDEX IF NOT EXISTS workspaces_completed
 ON workspaces (booking_id) WHERE completed_at IS NOT NULL;

CREATE OR REPLACE FUNCTION mentor_track_record(mentor text) RETURNS jsonb
 LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog, public AS $$
 WITH completed AS (
  SELECT b.id AS booking_id, b.learner_id,
   EXTRACT(EPOCH FROM (s.ends_at - s.starts_at)) / 3600.0 AS hours
  FROM public.bookings b
  JOIN public.slots s ON s.id = b.slot_id
  JOIN public.workspaces w ON w.booking_id = b.id
  WHERE b.mentor_id = mentor
    AND b.status = 'confirmed'
    AND w.completed_at IS NOT NULL
 ),
 per_learner AS (
  SELECT learner_id, count(*) AS sessions
  FROM completed GROUP BY learner_id
 )
 SELECT jsonb_build_object(
  'sessions_completed', (SELECT count(*) FROM completed),
  'learners_helped', (SELECT count(*) FROM per_learner),
  'returning_learners', (SELECT count(*) FROM per_learner WHERE sessions >= 2),
  'hours_taught', round(coalesce((SELECT sum(hours) FROM completed), 0)::numeric, 2),
  'bookings_last_30_days', (
   SELECT count(*) FROM public.bookings b
   WHERE b.mentor_id = mentor
     AND b.status = 'confirmed'
     AND b.created_at > now() - interval '30 days'
  )
 )
$$;
REVOKE ALL ON FUNCTION mentor_track_record(text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION mentor_track_record(text) TO mentora_app;
