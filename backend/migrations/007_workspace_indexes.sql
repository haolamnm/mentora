-- S4-17 (SCRUM-69): Workspace integrity audit – add missing indexes.
-- The rate-limit query filters revision_requests by workspace_id and created_at;
-- the history query filters workspace_versions by author_id. Neither index existed,
-- causing full-table scans on every note save. All statements are idempotent.

-- Speeds up: "find all revisions for a workspace, ordered by time"
-- Used by: revision rate-limit check and history list in LearningService
CREATE INDEX IF NOT EXISTS revision_requests_workspace_created_idx
    ON revision_requests(workspace_id, created_at DESC);

-- Speeds up: "find versions saved by a specific user" (audit / attribution queries)
CREATE INDEX IF NOT EXISTS workspace_versions_author_idx
    ON workspace_versions(author_id);

-- Speeds up: workspace lookup by booking (already unique FK, but explicit index
-- helps the planner when joining bookings → workspaces in availability queries)
CREATE INDEX IF NOT EXISTS workspaces_booking_id_idx
    ON workspaces(booking_id);

-- Speeds up: completed_at IS NULL filter used in the version_insert RLS policy
-- and in workspace completion checks.
CREATE INDEX IF NOT EXISTS workspaces_completed_at_idx
    ON workspaces(completed_at) WHERE completed_at IS NULL;
