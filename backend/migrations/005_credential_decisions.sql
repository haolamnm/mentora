-- Credential review decisions and their audit trail (S4-16).
-- Append-only: one decision per submitted credential, recording who decided,
-- when and why. The credentials row keeps the same values as current state.

-- Some local/data-lane databases already had a legacy table named credentials
-- without the UUID key introduced by 004. CREATE TABLE IF NOT EXISTS in 004
-- leaves that shape untouched, so upgrade it before declaring this FK.
DO $$
BEGIN
 IF to_regclass('public.credentials') IS NOT NULL
    AND NOT EXISTS (
      SELECT 1 FROM information_schema.columns
      WHERE table_schema='public' AND table_name='credentials' AND column_name='id'
    ) THEN
  ALTER TABLE public.credentials ADD COLUMN id uuid;
 END IF;
 IF to_regclass('public.credentials') IS NOT NULL THEN
  UPDATE public.credentials SET id=gen_random_uuid() WHERE id IS NULL;
  ALTER TABLE public.credentials ALTER COLUMN id SET DEFAULT gen_random_uuid();
  ALTER TABLE public.credentials ALTER COLUMN id SET NOT NULL;
  CREATE UNIQUE INDEX IF NOT EXISTS credentials_id_compat_unique
   ON public.credentials(id);
 END IF;
END $$;

CREATE TABLE IF NOT EXISTS credential_decisions (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 credential_id uuid NOT NULL REFERENCES credentials(id) ON DELETE CASCADE,
 mentor_id text NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 decided_by text NOT NULL REFERENCES users(id),
 outcome text NOT NULL CHECK (outcome IN ('approved','rejected')),
 reason text NOT NULL CHECK (length(trim(reason)) BETWEEN 3 AND 1000),
 decided_at timestamptz NOT NULL DEFAULT now()
);
-- A credential is decided once; a second decision is a conflict, not an overwrite.
CREATE UNIQUE INDEX IF NOT EXISTS one_decision_per_credential
 ON credential_decisions (credential_id);
CREATE INDEX IF NOT EXISTS credential_decisions_mentor
 ON credential_decisions (mentor_id, decided_at DESC);

ALTER TABLE credential_decisions ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS decision_read ON credential_decisions;
CREATE POLICY decision_read ON credential_decisions FOR SELECT TO mentora_app
 USING (mentor_id=current_setting('mentora.user_id',true)
        OR EXISTS (SELECT 1 FROM users a WHERE a.id=current_setting('mentora.user_id',true) AND a.role='admin'));
DROP POLICY IF EXISTS decision_admin_insert ON credential_decisions;
CREATE POLICY decision_admin_insert ON credential_decisions FOR INSERT TO mentora_app
 WITH CHECK (decided_by=current_setting('mentora.user_id',true)
             AND EXISTS (SELECT 1 FROM users a WHERE a.id=decided_by AND a.role='admin'));

GRANT SELECT, INSERT ON credential_decisions TO mentora_app;

-- The queue needs mentor contact details; the public profile deliberately omits
-- email, so administrators read them here through the restricted role.
CREATE OR REPLACE VIEW mentor_contact AS
 SELECT u.id AS mentor_id, u.name, u.email FROM users u WHERE u.role='mentor';
GRANT SELECT ON mentor_contact TO mentora_app;
