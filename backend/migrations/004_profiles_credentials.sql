-- Mentor teaching scope, course catalogue and credential review records (S4-06/S4-07).
-- Additive and idempotent: PA3 bookings, learning-core tables and profiles keep working.
-- S4-16 (admin decisions) and S4-26/S4-36 (catalogue) build on these tables.

-- 1. Teaching scope answers "what will this mentor teach, and what not".
ALTER TABLE mentor_profiles ADD COLUMN IF NOT EXISTS teaching_scope text[] NOT NULL DEFAULT '{}';
ALTER TABLE mentor_profiles ADD COLUMN IF NOT EXISTS out_of_scope text[] NOT NULL DEFAULT '{}';

-- 2. Course catalogue: resources and discovery reference a stable code.
CREATE TABLE IF NOT EXISTS courses (
 code text PRIMARY KEY CHECK (code = lower(code) AND length(code) BETWEEN 2 AND 20),
 name text NOT NULL CHECK (length(trim(name)) BETWEEN 2 AND 160),
 level text NOT NULL DEFAULT '' CHECK (length(level) <= 80),
 created_at timestamptz NOT NULL DEFAULT now()
);
INSERT INTO courses(code,name,level) VALUES
 ('cs101','Introduction to Programming','university'),
 ('cs162','Data Structures and Algorithms','university'),
 ('math101','Calculus I','university')
ON CONFLICT (code) DO NOTHING;

-- 3. Credentials are claims a mentor submits; an administrator decides (S4-16).
CREATE TABLE IF NOT EXISTS credentials (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 mentor_id text NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 kind text NOT NULL CHECK (kind IN ('degree','certificate','license','experience')),
 evidence text NOT NULL CHECK (length(trim(evidence)) BETWEEN 3 AND 2000),
 status text NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','approved','rejected')),
 submitted_at timestamptz NOT NULL DEFAULT now(),
 reviewed_by text REFERENCES users(id),
 reviewed_at timestamptz,
 decision_reason text CHECK (decision_reason IS NULL OR length(decision_reason) <= 1000),
 -- A decided credential always records who decided it and why; a pending one never does.
 CHECK (
  (status = 'pending' AND reviewed_by IS NULL AND reviewed_at IS NULL AND decision_reason IS NULL)
  OR (status <> 'pending' AND reviewed_by IS NOT NULL AND reviewed_at IS NOT NULL
      AND decision_reason IS NOT NULL AND length(trim(decision_reason)) > 0)
 )
);
CREATE INDEX IF NOT EXISTS credentials_mentor_status ON credentials (mentor_id, status);
CREATE UNIQUE INDEX IF NOT EXISTS credentials_one_pending_kind
 ON credentials (mentor_id, kind) WHERE status='pending';

-- 4. Administrators are assigned separately; never self-selected at onboarding.
ALTER TABLE users DROP CONSTRAINT IF EXISTS users_role_check;
ALTER TABLE users ADD CONSTRAINT users_role_check
 CHECK (role IN ('learner','mentor','admin'));

-- 5. Discovery filters on array membership: GIN indexes keep that a single lookup.
CREATE INDEX IF NOT EXISTS mentor_profiles_courses_gin ON mentor_profiles USING gin (courses);
CREATE INDEX IF NOT EXISTS mentor_profiles_subjects_gin ON mentor_profiles USING gin (subjects);

-- 6. Public credential status must not leak evidence or decision reasons. The view
-- exposes only the derived status; RLS on credentials keeps the rows private.
CREATE OR REPLACE VIEW mentor_credential_status AS
 SELECT u.id AS mentor_id,
  CASE
   WHEN EXISTS (SELECT 1 FROM credentials c WHERE c.mentor_id=u.id AND c.status='approved') THEN 'verified'
   WHEN EXISTS (SELECT 1 FROM credentials c WHERE c.mentor_id=u.id AND c.status='pending') THEN 'pending'
   WHEN EXISTS (SELECT 1 FROM credentials c WHERE c.mentor_id=u.id AND c.status='rejected') THEN 'rejected'
   ELSE 'unverified'
  END AS credential_status
 FROM users u;

-- 7. Row-level security: a mentor reads and submits only their own credentials.
ALTER TABLE credentials ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS credential_owner_read ON credentials;
CREATE POLICY credential_owner_read ON credentials FOR SELECT TO mentora_app
 USING (mentor_id=current_setting('mentora.user_id',true)
        OR EXISTS (SELECT 1 FROM users a WHERE a.id=current_setting('mentora.user_id',true) AND a.role='admin'));
DROP POLICY IF EXISTS credential_owner_insert ON credentials;
CREATE POLICY credential_owner_insert ON credentials FOR INSERT TO mentora_app
 WITH CHECK (mentor_id=current_setting('mentora.user_id',true) AND status='pending'
             AND EXISTS (SELECT 1 FROM users u WHERE u.id=mentor_id AND u.role='mentor'));
-- Only an administrator can move a credential to a decided state (S4-16).
DROP POLICY IF EXISTS credential_admin_update ON credentials;
CREATE POLICY credential_admin_update ON credentials FOR UPDATE TO mentora_app
 USING (EXISTS (SELECT 1 FROM users a WHERE a.id=current_setting('mentora.user_id',true) AND a.role='admin'))
 WITH CHECK (EXISTS (SELECT 1 FROM users a WHERE a.id=current_setting('mentora.user_id',true) AND a.role='admin'));

GRANT SELECT ON courses, mentor_credential_status TO mentora_app;
GRANT SELECT, INSERT, UPDATE ON credentials TO mentora_app;
