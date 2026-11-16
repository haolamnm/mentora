-- 009: merge class_private_details into classes and expose only a safe public
-- projection through the class_listings view.
--
-- RLS is row-level, so merging means the base table must stay private. Public
-- discovery reads the view, which selects only coarse fields.

ALTER TABLE classes ADD COLUMN IF NOT EXISTS source_status text;
ALTER TABLE classes ADD COLUMN IF NOT EXISTS address text NOT NULL DEFAULT '';
ALTER TABLE classes ADD COLUMN IF NOT EXISTS schedule text NOT NULL DEFAULT '';
ALTER TABLE classes ADD COLUMN IF NOT EXISTS student_context text NOT NULL DEFAULT '';
ALTER TABLE classes ADD COLUMN IF NOT EXISTS requirements text NOT NULL DEFAULT '';
ALTER TABLE classes ADD COLUMN IF NOT EXISTS source_url text;

UPDATE classes c SET
 source_status=d.source_status,
 address=d.address,
 schedule=d.schedule,
 student_context=d.student_context,
 requirements=d.requirements,
 source_url=d.source_url
FROM class_private_details d
WHERE d.class_id=c.id;

DROP TABLE IF EXISTS class_private_details CASCADE;

-- The base table is now owner/admin only.
DROP POLICY IF EXISTS class_read ON classes;
CREATE POLICY class_read ON classes FOR SELECT TO mentora_app
 USING (
  requester_id=current_setting('mentora.user_id',true) OR mentora_has_role('admin')
 );

-- Public projection: coarse area, schedule summary and taxonomy labels only.
DROP VIEW IF EXISTS class_listings;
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
