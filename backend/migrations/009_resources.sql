-- Course resources (FG9 / UC-07). Additive and idempotent.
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
