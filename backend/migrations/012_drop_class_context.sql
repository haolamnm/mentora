-- 012: drop two class columns with no reader left.
-- student_context was raw student information; source_status was the original
-- scraped label. classes.status keeps the coarse open/assigned state.

ALTER TABLE classes DROP COLUMN IF EXISTS student_context;
ALTER TABLE classes DROP COLUMN IF EXISTS source_status;
