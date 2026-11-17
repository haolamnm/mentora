-- Local-only S4-35/S4-28 schema used to unblock S4-39 acceptance.
-- Additive and idempotent: PA3 booking and learning tables are unchanged.
-- Renumbered from 006 to 009 because 003-008 landed on main before this branch.

CREATE TABLE IF NOT EXISTS reviews (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 booking_id text NOT NULL UNIQUE REFERENCES bookings(id) ON DELETE CASCADE,
 learner_id text NOT NULL REFERENCES users(id),
 mentor_id text NOT NULL REFERENCES users(id),
 clarity_rating integer NOT NULL CHECK (clarity_rating BETWEEN 1 AND 5),
 patience_rating integer NOT NULL CHECK (patience_rating BETWEEN 1 AND 5),
 punctuality_rating integer NOT NULL CHECK (punctuality_rating BETWEEN 1 AND 5),
 comment text NOT NULL DEFAULT '' CHECK (length(comment) <= 2000),
 created_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS reviews_mentor_created
 ON reviews (mentor_id, created_at DESC);
CREATE INDEX IF NOT EXISTS reviews_learner_created
 ON reviews (learner_id, created_at DESC);

ALTER TABLE reviews ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS review_read ON reviews;
CREATE POLICY review_read ON reviews FOR SELECT TO mentora_app
 USING (
  learner_id = current_setting('mentora.user_id', true)
  OR mentor_id = current_setting('mentora.user_id', true)
 );
DROP POLICY IF EXISTS review_insert ON reviews;
CREATE POLICY review_insert ON reviews FOR INSERT TO mentora_app
 WITH CHECK (
  learner_id = current_setting('mentora.user_id', true)
  AND EXISTS (
   SELECT 1 FROM bookings b
   JOIN workspaces w ON w.booking_id = b.id
   WHERE b.id = reviews.booking_id
     AND b.learner_id = reviews.learner_id
     AND b.mentor_id = reviews.mentor_id
     AND b.status = 'confirmed'
     AND w.completed_at IS NOT NULL
  )
 );

GRANT SELECT, INSERT ON reviews TO mentora_app;

-- Aggregate without exposing another learner's individual review rows.
CREATE OR REPLACE FUNCTION mentor_reputation(mentor text) RETURNS jsonb
 LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog, public AS $$
 SELECT jsonb_build_object(
  'review_count', count(*),
  'clarity', round(coalesce(avg(clarity_rating), 0)::numeric, 2),
  'patience', round(coalesce(avg(patience_rating), 0)::numeric, 2),
  'punctuality', round(coalesce(avg(punctuality_rating), 0)::numeric, 2),
  'overall', round(coalesce(avg((clarity_rating + patience_rating + punctuality_rating) / 3.0), 0)::numeric, 2)
 )
 FROM public.reviews WHERE mentor_id = mentor
$$;
REVOKE ALL ON FUNCTION mentor_reputation(text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION mentor_reputation(text) TO mentora_app;
