-- FG5-1 Meowtor pre-session intake brief: one structured brief per booking,
-- written by the learner, readable by both booking participants. Additive.
CREATE TABLE IF NOT EXISTS session_briefs (
 booking_id text PRIMARY KEY REFERENCES bookings(id) ON DELETE CASCADE,
 goal text NOT NULL CHECK (length(goal) BETWEEN 1 AND 500),
 background text NOT NULL DEFAULT '' CHECK (length(background) <= 1000),
 stuck_points text NOT NULL DEFAULT '' CHECK (length(stuck_points) <= 1000),
 updated_by text NOT NULL REFERENCES users(id),
 updated_at timestamptz NOT NULL DEFAULT now()
);
ALTER TABLE session_briefs ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS brief_read ON session_briefs;
CREATE POLICY brief_read ON session_briefs FOR SELECT TO mentora_app
 USING (EXISTS(SELECT 1 FROM bookings b WHERE b.id=booking_id AND
  (b.learner_id=current_setting('mentora.user_id',true) OR b.mentor_id=current_setting('mentora.user_id',true))));
DROP POLICY IF EXISTS brief_write ON session_briefs;
CREATE POLICY brief_write ON session_briefs FOR ALL TO mentora_app
 USING (EXISTS(SELECT 1 FROM bookings b WHERE b.id=booking_id AND b.learner_id=current_setting('mentora.user_id',true)))
 WITH CHECK (updated_by=current_setting('mentora.user_id',true) AND EXISTS(SELECT 1 FROM bookings b
  WHERE b.id=booking_id AND b.status='confirmed' AND b.learner_id=current_setting('mentora.user_id',true)));
GRANT SELECT,INSERT,UPDATE ON session_briefs TO mentora_app;
