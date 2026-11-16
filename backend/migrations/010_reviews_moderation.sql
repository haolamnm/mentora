-- FG9 data extensions from SCRUM-79: reviews, reports and moderation audit.
-- Additive and idempotent; booking/workspace rows are preserved.

CREATE TABLE IF NOT EXISTS reviews (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 booking_id text NOT NULL REFERENCES bookings(id) ON DELETE CASCADE,
 learner_id text NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 mentor_id text NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 clarity smallint NOT NULL CHECK (clarity BETWEEN 1 AND 5),
 patience smallint NOT NULL CHECK (patience BETWEEN 1 AND 5),
 punctuality smallint NOT NULL CHECK (punctuality BETWEEN 1 AND 5),
 created_at timestamptz NOT NULL DEFAULT now(),
 updated_at timestamptz NOT NULL DEFAULT now(),
 UNIQUE (booking_id, learner_id)
);

CREATE OR REPLACE FUNCTION validate_review() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
 booking_row record;
BEGIN
 SELECT b.learner_id, b.mentor_id, b.status, w.completed_at
 INTO booking_row
 FROM bookings b
 LEFT JOIN workspaces w ON w.booking_id = b.id
 WHERE b.id = NEW.booking_id;

 IF booking_row IS NULL
    OR booking_row.status <> 'confirmed'
    OR booking_row.completed_at IS NULL
    OR booking_row.learner_id <> NEW.learner_id
    OR booking_row.mentor_id <> NEW.mentor_id THEN
   RAISE EXCEPTION 'A review requires the learner''s completed confirmed session'
     USING ERRCODE = 'check_violation';
 END IF;
 RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS reviews_require_completed_session ON reviews;
CREATE TRIGGER reviews_require_completed_session
BEFORE INSERT OR UPDATE ON reviews
FOR EACH ROW EXECUTE FUNCTION validate_review();

CREATE INDEX IF NOT EXISTS reviews_mentor_created
 ON reviews (mentor_id, created_at DESC);

CREATE OR REPLACE VIEW mentor_reputation AS
 SELECT mentor_id,
   count(*)::integer AS review_count,
   round(avg(clarity)::numeric, 2) AS clarity_average,
   round(avg(patience)::numeric, 2) AS patience_average,
   round(avg(punctuality)::numeric, 2) AS punctuality_average,
   round(avg((clarity + patience + punctuality)::numeric / 3), 2) AS overall_average
 FROM reviews
 GROUP BY mentor_id;

CREATE TABLE IF NOT EXISTS resource_reports (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 resource_id uuid NOT NULL REFERENCES resources(id) ON DELETE CASCADE,
 reporter_id text NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 reason text NOT NULL CHECK (length(trim(reason)) BETWEEN 3 AND 1000),
 status text NOT NULL DEFAULT 'open'
   CHECK (status IN ('open', 'dismissed', 'actioned')),
 created_at timestamptz NOT NULL DEFAULT now(),
 resolved_at timestamptz,
 UNIQUE (resource_id, reporter_id)
);

CREATE INDEX IF NOT EXISTS resource_reports_queue
 ON resource_reports (status, created_at);

CREATE TABLE IF NOT EXISTS moderation_actions (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 resource_id uuid NOT NULL REFERENCES resources(id) ON DELETE CASCADE,
 report_id uuid REFERENCES resource_reports(id) ON DELETE SET NULL,
 decided_by text NOT NULL REFERENCES users(id),
 action text NOT NULL CHECK (action IN ('hide', 'restore', 'remove')),
 reason text NOT NULL CHECK (length(trim(reason)) BETWEEN 3 AND 1000),
 decided_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS moderation_actions_resource
 ON moderation_actions (resource_id, decided_at DESC);

CREATE UNIQUE INDEX IF NOT EXISTS courses_name_unique
 ON courses (lower(name));

ALTER TABLE courses ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS courses_admin_insert ON courses;
CREATE POLICY courses_admin_insert ON courses FOR INSERT TO mentora_app
 WITH CHECK (
   EXISTS (
     SELECT 1 FROM users
     WHERE id = current_setting('mentora.user_id', true) AND role = 'admin'
   )
 );
DROP POLICY IF EXISTS courses_admin_update ON courses;
CREATE POLICY courses_admin_update ON courses FOR UPDATE TO mentora_app
 USING (
   EXISTS (
     SELECT 1 FROM users
     WHERE id = current_setting('mentora.user_id', true) AND role = 'admin'
   )
 )
 WITH CHECK (
   EXISTS (
     SELECT 1 FROM users
     WHERE id = current_setting('mentora.user_id', true) AND role = 'admin'
   )
 );
GRANT SELECT, INSERT, UPDATE ON courses TO mentora_app;

ALTER TABLE reviews ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS review_owner_read ON reviews;
CREATE POLICY review_owner_read ON reviews FOR SELECT TO mentora_app
 USING (
   learner_id = current_setting('mentora.user_id', true)
   OR mentor_id = current_setting('mentora.user_id', true)
   OR EXISTS (
     SELECT 1 FROM users
     WHERE id = current_setting('mentora.user_id', true) AND role = 'admin'
   )
 );
DROP POLICY IF EXISTS review_learner_insert ON reviews;
CREATE POLICY review_learner_insert ON reviews FOR INSERT TO mentora_app
 WITH CHECK (
   learner_id = current_setting('mentora.user_id', true)
   AND EXISTS (
     SELECT 1 FROM users
     WHERE id = learner_id AND role = 'learner'
   )
 );
GRANT SELECT, INSERT, UPDATE ON reviews TO mentora_app;
GRANT SELECT ON mentor_reputation TO mentora_app;

ALTER TABLE resource_reports ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS resource_report_read ON resource_reports;
CREATE POLICY resource_report_read ON resource_reports FOR SELECT TO mentora_app
 USING (
   reporter_id = current_setting('mentora.user_id', true)
   OR EXISTS (
     SELECT 1 FROM users
     WHERE id = current_setting('mentora.user_id', true) AND role = 'admin'
   )
 );
DROP POLICY IF EXISTS resource_report_insert ON resource_reports;
CREATE POLICY resource_report_insert ON resource_reports FOR INSERT TO mentora_app
 WITH CHECK (reporter_id = current_setting('mentora.user_id', true));
DROP POLICY IF EXISTS resource_report_admin_update ON resource_reports;
CREATE POLICY resource_report_admin_update ON resource_reports FOR UPDATE TO mentora_app
 USING (
   EXISTS (
     SELECT 1 FROM users
     WHERE id = current_setting('mentora.user_id', true) AND role = 'admin'
   )
 );
GRANT SELECT, INSERT, UPDATE ON resource_reports TO mentora_app;

ALTER TABLE moderation_actions ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS moderation_action_read ON moderation_actions;
CREATE POLICY moderation_action_read ON moderation_actions FOR SELECT TO mentora_app
 USING (
   EXISTS (
     SELECT 1 FROM users
     WHERE id = current_setting('mentora.user_id', true) AND role = 'admin'
   )
 );
DROP POLICY IF EXISTS moderation_action_insert ON moderation_actions;
CREATE POLICY moderation_action_insert ON moderation_actions FOR INSERT TO mentora_app
 WITH CHECK (
   decided_by = current_setting('mentora.user_id', true)
   AND EXISTS (
     SELECT 1 FROM users
     WHERE id = decided_by AND role = 'admin'
   )
 );
GRANT SELECT, INSERT ON moderation_actions TO mentora_app;
