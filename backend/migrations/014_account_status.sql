-- Account suspension and its audit trail (spec 015, UC-16). Additive and idempotent.
ALTER TABLE users ADD COLUMN IF NOT EXISTS suspended_at timestamptz;

-- Append-only: who suspended or restored an account, when and why.
CREATE TABLE IF NOT EXISTS account_actions (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 user_id text NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 decided_by text NOT NULL REFERENCES users(id),
 action text NOT NULL CHECK (action IN ('suspend','restore')),
 reason text NOT NULL CHECK (length(trim(reason)) BETWEEN 3 AND 1000),
 decided_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS account_actions_user
 ON account_actions (user_id, decided_at DESC);

ALTER TABLE account_actions ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS account_action_read ON account_actions;
CREATE POLICY account_action_read ON account_actions FOR SELECT TO mentora_app
 USING (EXISTS (SELECT 1 FROM users a WHERE a.id=current_setting('mentora.user_id',true) AND a.role='admin'));
DROP POLICY IF EXISTS account_action_insert ON account_actions;
CREATE POLICY account_action_insert ON account_actions FOR INSERT TO mentora_app
 WITH CHECK (decided_by=current_setting('mentora.user_id',true)
             AND EXISTS (SELECT 1 FROM users a WHERE a.id=decided_by AND a.role='admin'));
GRANT SELECT, INSERT ON account_actions TO mentora_app;
DO $$ BEGIN
 IF EXISTS (SELECT FROM pg_roles WHERE rolname='anon') THEN
  REVOKE ALL ON account_actions FROM anon;
 END IF;
 IF EXISTS (SELECT FROM pg_roles WHERE rolname='authenticated') THEN
  REVOKE ALL ON account_actions FROM authenticated;
 END IF;
END $$;

-- Restricted reads must exclude suspended people even where users' own row
-- policy hides them, so the flag is answered without exposing the row.
CREATE OR REPLACE FUNCTION account_suspended(p_uid text) RETURNS boolean
 LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog, public AS $$
 SELECT EXISTS (SELECT 1 FROM public.users WHERE id=p_uid AND suspended_at IS NOT NULL)
$$;
REVOKE ALL ON FUNCTION account_suspended(text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION account_suspended(text) TO mentora_app;
