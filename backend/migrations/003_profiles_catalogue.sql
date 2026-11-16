-- Additive profiles/catalogue migration for S4-07. Forward-only and idempotent:
-- no automatic down-migration; rehearse on a copy before production data changes.
ALTER TABLE users DROP CONSTRAINT IF EXISTS users_role_check;
ALTER TABLE users ADD CONSTRAINT users_role_check
 CHECK (role IN ('learner','mentor','admin'));

CREATE TABLE IF NOT EXISTS courses (
 code text PRIMARY KEY CHECK (code=lower(code) AND length(code) BETWEEN 2 AND 40),
 name text NOT NULL CHECK (length(trim(name)) BETWEEN 2 AND 160),
 level text NOT NULL CHECK (length(trim(level)) BETWEEN 2 AND 80)
);
INSERT INTO courses(code,name,level) VALUES
 ('cs101','Introduction to Programming','university'),
 ('cs162','Data Structures','university'),
 ('eng101','Academic Writing','university'),
 ('math101','Calculus I','university'),
 ('phys101','Physics I','university')
ON CONFLICT (code) DO NOTHING;

ALTER TABLE mentor_profiles
 ADD COLUMN IF NOT EXISTS teaching_scope text[] NOT NULL DEFAULT '{}',
 ADD COLUMN IF NOT EXISTS out_of_scope text[] NOT NULL DEFAULT '{}';
ALTER TABLE mentor_profiles DROP CONSTRAINT IF EXISTS mentor_profile_scope_size;
ALTER TABLE mentor_profiles ADD CONSTRAINT mentor_profile_scope_size
 CHECK (cardinality(teaching_scope) <= 20 AND cardinality(out_of_scope) <= 20);
CREATE INDEX IF NOT EXISTS mentor_profiles_courses_gin ON mentor_profiles USING gin (courses);
CREATE INDEX IF NOT EXISTS mentor_profiles_subjects_gin ON mentor_profiles USING gin (subjects);

CREATE TABLE IF NOT EXISTS credentials (
 mentor_id text NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 kind text NOT NULL CHECK (length(trim(kind)) BETWEEN 2 AND 80),
 evidence text NOT NULL DEFAULT '' CHECK (length(evidence) <= 4000),
 status text NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','approved','rejected')),
 reviewed_by text REFERENCES users(id),
 reviewed_at timestamptz,
 created_at timestamptz NOT NULL DEFAULT now(),
 PRIMARY KEY (mentor_id, kind),
 CHECK ((status='pending' AND reviewed_by IS NULL AND reviewed_at IS NULL)
   OR (status<>'pending' AND reviewed_by IS NOT NULL AND reviewed_at IS NOT NULL)),
 CHECK (reviewed_by IS NULL OR reviewed_by<>mentor_id)
);
CREATE INDEX IF NOT EXISTS credentials_review_queue ON credentials(created_at) WHERE status='pending';

ALTER TABLE credentials ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS credential_read ON credentials;
CREATE POLICY credential_read ON credentials FOR SELECT TO mentora_app
 USING (mentor_id=current_setting('mentora.user_id',true) OR status='approved'
   OR EXISTS(SELECT 1 FROM users WHERE id=current_setting('mentora.user_id',true) AND role='admin'));
DROP POLICY IF EXISTS credential_insert ON credentials;
CREATE POLICY credential_insert ON credentials FOR INSERT TO mentora_app
 WITH CHECK (mentor_id=current_setting('mentora.user_id',true) AND status='pending'
   AND reviewed_by IS NULL AND EXISTS(SELECT 1 FROM users WHERE id=mentor_id AND role='mentor'));
DROP POLICY IF EXISTS credential_review ON credentials;
CREATE POLICY credential_review ON credentials FOR UPDATE TO mentora_app
 USING (EXISTS(SELECT 1 FROM users WHERE id=current_setting('mentora.user_id',true) AND role='admin'))
 WITH CHECK (EXISTS(SELECT 1 FROM users WHERE id=current_setting('mentora.user_id',true) AND role='admin')
   AND status IN ('approved','rejected') AND reviewed_by=current_setting('mentora.user_id',true));

GRANT SELECT ON courses TO mentora_app;
GRANT SELECT,INSERT,UPDATE ON credentials TO mentora_app;
