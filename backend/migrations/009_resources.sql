-- Course resources and moderation (FG9 / UC-07, UC-11). Additive and idempotent.

-- Preserve the earlier resource schema used by some local databases. These
-- tables use different names/columns and cannot safely be treated as the new
-- API schema; renaming keeps their rows and foreign-key history intact.
DO $$
BEGIN
 IF to_regclass('public.course_resources') IS NOT NULL
    AND to_regclass('public.legacy_course_resources') IS NULL THEN
  ALTER TABLE public.course_resources RENAME TO legacy_course_resources;
 END IF;

 IF to_regclass('public.resource_reports') IS NOT NULL
    AND NOT EXISTS (
      SELECT 1 FROM information_schema.columns
      WHERE table_schema='public' AND table_name='resource_reports'
        AND column_name='reporter_id'
    )
    AND to_regclass('public.legacy_resource_reports') IS NULL THEN
  ALTER TABLE public.resource_reports RENAME TO legacy_resource_reports;
 END IF;

 IF to_regclass('public.moderation_audit_log') IS NOT NULL
    AND to_regclass('public.legacy_moderation_audit_log') IS NULL THEN
  ALTER TABLE public.moderation_audit_log RENAME TO legacy_moderation_audit_log;
 END IF;
END $$;

-- Course lookups run as mentora_app. This migration enables RLS on courses, so
-- without a SELECT policy every catalogue/upload existence check would silently
-- see no rows. The catalogue is readable by any signed-in user; only
-- administrators may write (policies below).
DROP POLICY IF EXISTS courses_read ON courses;
CREATE POLICY courses_read ON courses FOR SELECT TO mentora_app USING (true);
GRANT SELECT ON courses TO mentora_app;

CREATE TABLE IF NOT EXISTS resources (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 mentor_id text NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 course_code text NOT NULL REFERENCES courses(code),
 title text NOT NULL CHECK (length(trim(title)) BETWEEN 1 AND 200),
 topic text NOT NULL DEFAULT '' CHECK (length(topic) <= 200),
 week integer CHECK (week IS NULL OR week BETWEEN 1 AND 52),
 filename text NOT NULL CHECK (length(trim(filename)) BETWEEN 1 AND 255),
 content_type text NOT NULL CHECK (content_type = 'application/pdf'),
 size_bytes integer NOT NULL CHECK (size_bytes > 0 AND size_bytes <= 52428800),
 storage_key text NOT NULL UNIQUE,
 status text NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'hidden', 'removed')),
 created_at timestamptz NOT NULL DEFAULT now(),
 removed_at timestamptz,
 CHECK (status <> 'removed' OR removed_at IS NOT NULL)
);

CREATE INDEX IF NOT EXISTS resources_course_status_created
 ON resources (course_code, status, created_at DESC);
CREATE INDEX IF NOT EXISTS resources_mentor_created
 ON resources (mentor_id, created_at DESC);

ALTER TABLE resources ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS resource_read ON resources;
CREATE POLICY resource_read ON resources FOR SELECT TO mentora_app
 USING (
   status = 'active'
   OR mentor_id = current_setting('mentora.user_id', true)
   OR EXISTS (
     SELECT 1 FROM users
     WHERE id = current_setting('mentora.user_id', true) AND role = 'admin'
   )
 );
DROP POLICY IF EXISTS resource_insert ON resources;
CREATE POLICY resource_insert ON resources FOR INSERT TO mentora_app
 WITH CHECK (
   mentor_id = current_setting('mentora.user_id', true)
   AND EXISTS (
     SELECT 1 FROM users
     WHERE id = mentor_id AND role = 'mentor'
   )
 );
DROP POLICY IF EXISTS resource_owner_update ON resources;
CREATE POLICY resource_owner_update ON resources FOR UPDATE TO mentora_app
 USING (
   mentor_id = current_setting('mentora.user_id', true)
   OR EXISTS (
     SELECT 1 FROM users
     WHERE id = current_setting('mentora.user_id', true) AND role = 'admin'
   )
 )
 WITH CHECK (
   mentor_id = current_setting('mentora.user_id', true)
   OR EXISTS (
     SELECT 1 FROM users
     WHERE id = current_setting('mentora.user_id', true) AND role = 'admin'
   )
 );

GRANT SELECT, INSERT, UPDATE ON resources TO mentora_app;

-- Moderation: learner reports and administrator audit trail (UC-11).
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
 action text NOT NULL CHECK (action IN ('dismiss', 'hide', 'restore', 'remove')),
 reason text NOT NULL CHECK (length(trim(reason)) BETWEEN 3 AND 1000),
 decided_at timestamptz NOT NULL DEFAULT now()
);

-- Also upgrades the constraint when this migration was previously applied.
DO $$
DECLARE action_check text;
BEGIN
 SELECT pg_get_constraintdef(oid) INTO action_check
 FROM pg_constraint
 WHERE conrelid='public.moderation_actions'::regclass
   AND conname='moderation_actions_action_check';
 IF action_check IS NULL THEN
  ALTER TABLE public.moderation_actions
   ADD CONSTRAINT moderation_actions_action_check
   CHECK (action IN ('dismiss', 'hide', 'restore', 'remove'));
 ELSIF action_check NOT LIKE '%dismiss%' THEN
  ALTER TABLE public.moderation_actions
   DROP CONSTRAINT moderation_actions_action_check;
  ALTER TABLE public.moderation_actions
   ADD CONSTRAINT moderation_actions_action_check
   CHECK (action IN ('dismiss', 'hide', 'restore', 'remove'));
 END IF;
END $$;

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
