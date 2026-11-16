-- 013: drop class delivery mode and the stored minutes per session.
-- The schedule summary still carries the coarse "N buổi/tuần · M phút/buổi".

DROP VIEW IF EXISTS class_listings;

ALTER TABLE classes DROP COLUMN IF EXISTS delivery_mode;
ALTER TABLE classes DROP COLUMN IF EXISTS minutes_per_session;

CREATE VIEW class_listings WITH (security_invoker=false) AS
SELECT c.id, c.status, c.area_id,
       c.sessions_per_week, c.schedule_summary,
       c.created_at, c.updated_at,
       COALESCE((
         SELECT array_agg(s.name ORDER BY s.name)
         FROM class_subjects cs JOIN subjects s ON s.id=cs.subject_id
         WHERE cs.class_id=c.id
       ), '{}') AS subjects,
       COALESCE((
         SELECT array_agg(l.name ORDER BY l.name)
         FROM class_levels cl JOIN teaching_levels l ON l.id=cl.level_id
         WHERE cl.class_id=c.id
       ), '{}') AS levels
FROM classes c
WHERE c.status='open';

GRANT SELECT ON class_listings TO mentora_app;
