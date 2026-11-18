-- S4-17: lookup indexes for the workspace timeline and the revision rate limit.
-- The (workspace_id, version) primary key already serves history ordering; these
-- cover the author filter and the per-workspace recent-request count.
CREATE INDEX IF NOT EXISTS workspace_versions_author_idx
 ON workspace_versions(author_id);
CREATE INDEX IF NOT EXISTS revision_requests_workspace_created_idx
 ON revision_requests(workspace_id, created_at DESC);
