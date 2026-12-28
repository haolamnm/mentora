-- Connection unread badge for mentors (SCRUM-128, spec 016).
-- Idempotent: safe to run more than once.

ALTER TABLE connections
    ADD COLUMN IF NOT EXISTS viewed_by_mentor_at TIMESTAMPTZ DEFAULT NULL;

-- Index so COUNT(*) WHERE viewed_by_mentor_at IS NULL is fast.
CREATE INDEX IF NOT EXISTS connections_mentor_unread
    ON connections (mentor_id)
    WHERE viewed_by_mentor_at IS NULL AND status = 'pending';

-- Allow the mentor to stamp rows as viewed (UPDATE the new column).
-- The existing connection_mentor_update policy only permits status transitions
-- (pending → accepted/declined). We need a separate policy for viewed_by_mentor_at.
DROP POLICY IF EXISTS connection_mentor_mark_viewed ON connections;
CREATE POLICY connection_mentor_mark_viewed ON connections
    FOR UPDATE TO mentora_app
    USING  (mentor_id = current_setting('mentora.user_id', true))
    WITH CHECK (mentor_id = current_setting('mentora.user_id', true));
