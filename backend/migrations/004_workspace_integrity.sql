-- S4-17: workspace / note-version / revision-asset integrity.
-- Additive, forward-only and idempotent. 002 already created the tables and RLS;
-- this migration only closes the integrity gaps left there. PA3 users, slots,
-- bookings and any existing workspace rows are not modified.
-- Rollback: no automatic down-migration. To undo, drop the constraints/triggers
-- named below (DROP TRIGGER ... / ALTER TABLE ... DROP CONSTRAINT ...); no data is lost.

-- 1. A revision asset must agree with the request that produced it. Before this,
--    request_id, workspace_id and source_version were checked independently, so an
--    asset could cite request A but another workspace's note version.
DO $$ BEGIN
 IF NOT EXISTS (SELECT FROM pg_constraint WHERE conname='revision_requests_id_ws_version_key') THEN
  ALTER TABLE revision_requests
   ADD CONSTRAINT revision_requests_id_ws_version_key UNIQUE (id, workspace_id, source_version);
 END IF;
 IF NOT EXISTS (SELECT FROM pg_constraint WHERE conname='revision_assets_request_consistent_fk') THEN
  ALTER TABLE revision_assets
   ADD CONSTRAINT revision_assets_request_consistent_fk
   FOREIGN KEY (request_id, workspace_id, source_version)
   REFERENCES revision_requests (id, workspace_id, source_version) ON DELETE CASCADE;
 END IF;
 IF NOT EXISTS (SELECT FROM pg_constraint WHERE conname='revision_assets_sha256_format') THEN
  ALTER TABLE revision_assets
   ADD CONSTRAINT revision_assets_sha256_format CHECK (source_sha256 ~ '^[0-9a-f]{64}$');
 END IF;
 IF NOT EXISTS (SELECT FROM pg_constraint WHERE conname='revision_assets_content_object') THEN
  ALTER TABLE revision_assets
   ADD CONSTRAINT revision_assets_content_object CHECK (jsonb_typeof(content)='object');
 END IF;
END $$;

-- 2. Note versions are gap-free and append-only: the next version must be
--    current_version + 1 (the repository inserts the version, then bumps the pointer).
CREATE OR REPLACE FUNCTION workspace_versions_next() RETURNS trigger
 LANGUAGE plpgsql SET search_path=pg_catalog,public AS $$
DECLARE cur integer;
BEGIN
 SELECT w.current_version INTO cur FROM public.workspaces w WHERE w.id=NEW.workspace_id;
 IF cur IS NULL OR NEW.version <> cur+1 THEN
  RAISE EXCEPTION 'workspace_versions: version % is not the next version', NEW.version
   USING ERRCODE='check_violation';
 END IF;
 RETURN NEW;
END $$;
DROP TRIGGER IF EXISTS workspace_versions_next ON workspace_versions;
CREATE TRIGGER workspace_versions_next BEFORE INSERT ON workspace_versions
 FOR EACH ROW EXECUTE FUNCTION workspace_versions_next();

-- 3. A workspace cannot be re-pointed at another booking, and current_version can
--    only move to a version that actually exists.
CREATE OR REPLACE FUNCTION workspaces_guard() RETURNS trigger
 LANGUAGE plpgsql SET search_path=pg_catalog,public AS $$
BEGIN
 IF NEW.id<>OLD.id OR NEW.booking_id<>OLD.booking_id THEN
  RAISE EXCEPTION 'workspaces: id and booking_id are immutable' USING ERRCODE='check_violation';
 END IF;
 IF NEW.current_version IS DISTINCT FROM OLD.current_version AND NEW.current_version <>
    COALESCE((SELECT max(v.version) FROM public.workspace_versions v WHERE v.workspace_id=NEW.id),0) THEN
  RAISE EXCEPTION 'workspaces: current_version must match the latest stored version'
   USING ERRCODE='check_violation';
 END IF;
 RETURN NEW;
END $$;
DROP TRIGGER IF EXISTS workspaces_guard ON workspaces;
CREATE TRIGGER workspaces_guard BEFORE UPDATE ON workspaces
 FOR EACH ROW EXECUTE FUNCTION workspaces_guard();