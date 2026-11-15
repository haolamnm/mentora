-- Additive learning-core migration. PA3 users, sessions, slots and bookings stay intact.
CREATE TABLE IF NOT EXISTS mentor_profiles (
 user_id text PRIMARY KEY REFERENCES users(id),
 bio text NOT NULL DEFAULT '' CHECK (length(bio) <= 2000),
 courses text[] NOT NULL DEFAULT '{}', subjects text[] NOT NULL DEFAULT '{}',
 school_level text NOT NULL DEFAULT '', published boolean NOT NULL DEFAULT false
);
CREATE TABLE IF NOT EXISTS workspaces (
 id text PRIMARY KEY, booking_id text NOT NULL UNIQUE REFERENCES bookings(id) ON DELETE CASCADE,
 current_version integer NOT NULL DEFAULT 0 CHECK (current_version >= 0),
 completed_at timestamptz, created_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS workspace_versions (
 workspace_id text NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
 version integer NOT NULL CHECK (version > 0),
 notes text NOT NULL CHECK (length(notes) <= 12000),
 whiteboard jsonb NOT NULL DEFAULT '{"strokes":[]}',
 author_id text NOT NULL REFERENCES users(id), created_at timestamptz NOT NULL DEFAULT now(),
 PRIMARY KEY (workspace_id, version)
);
CREATE TABLE IF NOT EXISTS workspace_consents (
 workspace_id text NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
 user_id text NOT NULL REFERENCES users(id), allowed boolean NOT NULL,
 updated_at timestamptz NOT NULL DEFAULT now(), PRIMARY KEY (workspace_id, user_id)
);
CREATE TABLE IF NOT EXISTS revision_requests (
 id uuid PRIMARY KEY, workspace_id text NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
 requested_by text NOT NULL REFERENCES users(id), source_version integer NOT NULL,
 status text NOT NULL CHECK (status IN ('pending','succeeded','failed')),
 error_code text, created_at timestamptz NOT NULL DEFAULT now(), updated_at timestamptz NOT NULL DEFAULT now(),
 FOREIGN KEY (workspace_id, source_version) REFERENCES workspace_versions(workspace_id, version) ON DELETE CASCADE
);
CREATE UNIQUE INDEX IF NOT EXISTS one_pending_revision_per_workspace ON revision_requests(workspace_id) WHERE status='pending';
CREATE TABLE IF NOT EXISTS revision_assets (
 request_id uuid PRIMARY KEY REFERENCES revision_requests(id) ON DELETE CASCADE,
 workspace_id text NOT NULL, source_version integer NOT NULL,
 source_sha256 text NOT NULL, provider text NOT NULL, model text NOT NULL,
 prompt_version text NOT NULL, content jsonb NOT NULL,
 created_at timestamptz NOT NULL DEFAULT now(),
 FOREIGN KEY (workspace_id, source_version) REFERENCES workspace_versions(workspace_id, version) ON DELETE CASCADE
);

-- Defence in depth: every learning transaction runs as mentora_app with the
-- authenticated user ID. Table owners remain migration-only connections.
ALTER TABLE mentor_profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE workspaces ENABLE ROW LEVEL SECURITY;
ALTER TABLE workspace_versions ENABLE ROW LEVEL SECURITY;
ALTER TABLE workspace_consents ENABLE ROW LEVEL SECURITY;
ALTER TABLE revision_requests ENABLE ROW LEVEL SECURITY;
ALTER TABLE revision_assets ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS mentor_profile_read ON mentor_profiles;
CREATE POLICY mentor_profile_read ON mentor_profiles FOR SELECT TO mentora_app
 USING (published OR user_id=current_setting('mentora.user_id',true));
DROP POLICY IF EXISTS mentor_profile_write ON mentor_profiles;
CREATE POLICY mentor_profile_write ON mentor_profiles FOR ALL TO mentora_app
 USING (user_id=current_setting('mentora.user_id',true))
 WITH CHECK (user_id=current_setting('mentora.user_id',true) AND EXISTS(SELECT 1 FROM users WHERE id=user_id AND role='mentor'));
DROP POLICY IF EXISTS workspace_participants ON workspaces;
CREATE POLICY workspace_participants ON workspaces TO mentora_app
 USING (EXISTS(SELECT 1 FROM bookings b WHERE b.id=booking_id AND
   (b.learner_id=current_setting('mentora.user_id',true) OR b.mentor_id=current_setting('mentora.user_id',true))))
 WITH CHECK (EXISTS(SELECT 1 FROM bookings b WHERE b.id=booking_id AND b.status='confirmed' AND
   (b.learner_id=current_setting('mentora.user_id',true) OR b.mentor_id=current_setting('mentora.user_id',true))));
DROP POLICY IF EXISTS version_read ON workspace_versions;
CREATE POLICY version_read ON workspace_versions FOR SELECT TO mentora_app
 USING (EXISTS(SELECT 1 FROM workspaces w WHERE w.id=workspace_id));
DROP POLICY IF EXISTS version_insert ON workspace_versions;
CREATE POLICY version_insert ON workspace_versions FOR INSERT TO mentora_app
 WITH CHECK (author_id=current_setting('mentora.user_id',true) AND EXISTS(SELECT 1 FROM workspaces w WHERE w.id=workspace_id AND w.completed_at IS NULL));
DROP POLICY IF EXISTS consent_read ON workspace_consents;
CREATE POLICY consent_read ON workspace_consents FOR SELECT TO mentora_app
 USING (EXISTS(SELECT 1 FROM workspaces w WHERE w.id=workspace_id));
DROP POLICY IF EXISTS consent_write ON workspace_consents;
CREATE POLICY consent_write ON workspace_consents FOR ALL TO mentora_app
 USING (user_id=current_setting('mentora.user_id',true) AND EXISTS(SELECT 1 FROM workspaces w WHERE w.id=workspace_id))
 WITH CHECK (user_id=current_setting('mentora.user_id',true) AND EXISTS(SELECT 1 FROM workspaces w WHERE w.id=workspace_id));
DROP POLICY IF EXISTS request_read ON revision_requests;
CREATE POLICY request_read ON revision_requests FOR SELECT TO mentora_app
 USING (EXISTS(SELECT 1 FROM workspaces w WHERE w.id=workspace_id));
DROP POLICY IF EXISTS request_insert ON revision_requests;
CREATE POLICY request_insert ON revision_requests FOR INSERT TO mentora_app
 WITH CHECK (requested_by=current_setting('mentora.user_id',true) AND EXISTS(SELECT 1 FROM workspaces w WHERE w.id=workspace_id));
DROP POLICY IF EXISTS request_update ON revision_requests;
CREATE POLICY request_update ON revision_requests FOR UPDATE TO mentora_app
 USING (EXISTS(SELECT 1 FROM workspaces w WHERE w.id=workspace_id))
 WITH CHECK (EXISTS(SELECT 1 FROM workspaces w WHERE w.id=workspace_id));
DROP POLICY IF EXISTS asset_read ON revision_assets;
CREATE POLICY asset_read ON revision_assets FOR SELECT TO mentora_app
 USING (EXISTS(SELECT 1 FROM workspaces w WHERE w.id=workspace_id));
DROP POLICY IF EXISTS asset_insert ON revision_assets;
CREATE POLICY asset_insert ON revision_assets FOR INSERT TO mentora_app
 WITH CHECK (EXISTS(SELECT 1 FROM revision_requests r WHERE r.id=request_id AND r.workspace_id=revision_assets.workspace_id AND r.requested_by=current_setting('mentora.user_id',true)));
GRANT SELECT,INSERT,UPDATE ON mentor_profiles,workspaces,workspace_consents,revision_requests TO mentora_app;
GRANT SELECT,INSERT ON workspace_versions,revision_assets TO mentora_app;
-- Public availability aggregate must see occupancy across users without exposing
-- the booking rows hidden by RLS. No dynamic SQL; fixed schema; read-only result.
CREATE OR REPLACE FUNCTION mentor_open_slot_count(mentor text) RETURNS integer
 LANGUAGE sql STABLE SECURITY DEFINER SET search_path=pg_catalog,public AS $$
 SELECT count(*)::int FROM public.slots s WHERE s.mentor_id=mentor AND s.starts_at>now()
  AND (s.held_until IS NULL OR s.held_until<=now())
  AND NOT EXISTS(SELECT 1 FROM public.bookings b WHERE b.slot_id=s.id AND b.status='confirmed')
$$;
REVOKE ALL ON FUNCTION mentor_open_slot_count(text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION mentor_open_slot_count(text) TO mentora_app;
