-- 008: drop columns no service reads.
-- verified_user_id had no verification flow, resolved was never updated, and
-- sort_order was never read. Idempotent for existing databases.

DROP INDEX IF EXISTS import_issues_batch_resolution;

ALTER TABLE student_directory DROP COLUMN IF EXISTS verified_user_id;
ALTER TABLE import_issues DROP COLUMN IF EXISTS resolved;
ALTER TABLE teaching_levels DROP COLUMN IF EXISTS sort_order;
