-- SCRUM-79 / S4-27: Migrate resources, reviews and moderation records
-- Extends the reviews table with multi-dimension ratings, adds study_materials
-- for mentor-uploaded resources, and adds content_reports for moderation.
-- All statements are idempotent (IF NOT EXISTS / DROP POLICY IF EXISTS).

-- ============================================================
-- 1. EXTEND reviews (from 004_reviews_flashcards.sql)
--    Add per-dimension ratings alongside the original aggregate rating.
--    DEFAULT 0 handles existing rows; CHECK enforces 1-5 on new writes.
-- ============================================================
ALTER TABLE reviews ADD COLUMN IF NOT EXISTS clarity_rating     integer NOT NULL DEFAULT 0 CHECK (clarity_rating     BETWEEN 1 AND 5);
ALTER TABLE reviews ADD COLUMN IF NOT EXISTS patience_rating    integer NOT NULL DEFAULT 0 CHECK (patience_rating    BETWEEN 1 AND 5);
ALTER TABLE reviews ADD COLUMN IF NOT EXISTS punctuality_rating integer NOT NULL DEFAULT 0 CHECK (punctuality_rating BETWEEN 1 AND 5);

-- ============================================================
-- 2. study_materials: mentor-uploaded resource files
--    mentor_id  → owner (must have role='mentor', enforced by RLS)
--    course_code → optional course association
--    file_path  → relative storage path (server resolves absolute)
--    is_public  → learners can read public materials without a booking
-- ============================================================
CREATE TABLE IF NOT EXISTS study_materials (
    id               text        PRIMARY KEY,
    mentor_id        text        NOT NULL REFERENCES users(id),
    course_code      text        REFERENCES courses(code),
    title            text        NOT NULL CHECK (length(title) BETWEEN 1 AND 200),
    description      text        NOT NULL DEFAULT '',
    file_path        text        NOT NULL,
    file_size_bytes  integer     NOT NULL CHECK (file_size_bytes > 0),
    file_type        text        NOT NULL,  -- MIME type, e.g. 'application/pdf'
    is_public        boolean     NOT NULL DEFAULT false,
    created_at       timestamptz NOT NULL DEFAULT now(),
    updated_at       timestamptz NOT NULL DEFAULT now()
);

-- ============================================================
-- 3. content_reports: learner/admin moderation workflow
--    reporter_id  → user who filed the report
--    resource_id  → the study_material being reported (cascade delete)
--    status       → pending → hidden|restored|removed
--    reviewed_by  → admin who actioned the report (nullable until actioned)
--    UNIQUE(reporter_id, resource_id) prevents duplicate reports
-- ============================================================
CREATE TABLE IF NOT EXISTS content_reports (
    id           text        PRIMARY KEY,
    reporter_id  text        NOT NULL REFERENCES users(id),
    resource_id  text        NOT NULL REFERENCES study_materials(id) ON DELETE CASCADE,
    reason       text        NOT NULL CHECK (length(trim(reason)) BETWEEN 10 AND 1000),
    status       text        NOT NULL DEFAULT 'pending'
                             CHECK (status IN ('pending', 'hidden', 'restored', 'removed')),
    reviewed_by  text        REFERENCES users(id),
    reviewed_at  timestamptz,
    admin_note   text        NOT NULL DEFAULT '',
    created_at   timestamptz NOT NULL DEFAULT now(),
    UNIQUE (reporter_id, resource_id)
);

-- ============================================================
-- 4. INDEXES
-- ============================================================
-- study_materials
CREATE INDEX IF NOT EXISTS study_materials_mentor_id_idx
    ON study_materials (mentor_id);

CREATE INDEX IF NOT EXISTS study_materials_course_code_idx
    ON study_materials (course_code)
    WHERE course_code IS NOT NULL;

CREATE INDEX IF NOT EXISTS study_materials_is_public_idx
    ON study_materials (is_public)
    WHERE is_public;

-- content_reports
CREATE INDEX IF NOT EXISTS content_reports_resource_status_idx
    ON content_reports (resource_id, status);

CREATE INDEX IF NOT EXISTS content_reports_reviewer_idx
    ON content_reports (reviewed_by)
    WHERE reviewed_by IS NOT NULL;

-- reviews.booking_id is already UNIQUE (planner hint index for join plans)
CREATE INDEX IF NOT EXISTS reviews_booking_id_idx
    ON reviews (booking_id);

-- ============================================================
-- 5. ROW LEVEL SECURITY
-- ============================================================
ALTER TABLE study_materials  ENABLE ROW LEVEL SECURITY;
ALTER TABLE content_reports  ENABLE ROW LEVEL SECURITY;

-- ============================================================
-- 6. RLS POLICIES — study_materials
-- ============================================================
-- Owners and anyone for public materials may read.
DROP POLICY IF EXISTS material_read ON study_materials;
CREATE POLICY material_read ON study_materials FOR SELECT TO mentora_app
    USING (
        is_public
        OR mentor_id = current_setting('mentora.user_id', true)
    );

-- Only the owning mentor may write; role check prevents learners from uploading.
DROP POLICY IF EXISTS material_write ON study_materials;
CREATE POLICY material_write ON study_materials FOR ALL TO mentora_app
    USING (mentor_id = current_setting('mentora.user_id', true))
    WITH CHECK (
        mentor_id = current_setting('mentora.user_id', true)
        AND EXISTS (
            SELECT 1 FROM users
            WHERE id = mentor_id AND role = 'mentor'
        )
    );

-- ============================================================
-- 6. RLS POLICIES — content_reports
-- ============================================================
-- Reporters see their own reports; admins see all.
-- Note: role='admin' does not exist yet; EXISTS returns false safely.
DROP POLICY IF EXISTS report_read ON content_reports;
CREATE POLICY report_read ON content_reports FOR SELECT TO mentora_app
    USING (
        reporter_id = current_setting('mentora.user_id', true)
        OR EXISTS (
            SELECT 1 FROM users
            WHERE id = current_setting('mentora.user_id', true) AND role = 'admin'
        )
    );

-- Only the reporter may insert their own report.
DROP POLICY IF EXISTS report_insert ON content_reports;
CREATE POLICY report_insert ON content_reports FOR INSERT TO mentora_app
    WITH CHECK (reporter_id = current_setting('mentora.user_id', true));

-- Only admins may update (change status, add admin_note, set reviewed_by/at).
DROP POLICY IF EXISTS report_admin ON content_reports;
CREATE POLICY report_admin ON content_reports FOR UPDATE TO mentora_app
    USING (
        EXISTS (
            SELECT 1 FROM users
            WHERE id = current_setting('mentora.user_id', true) AND role = 'admin'
        )
    );

-- ============================================================
-- 7. GRANTS
-- ============================================================
GRANT SELECT, INSERT, UPDATE ON study_materials  TO mentora_app;
GRANT SELECT, INSERT, UPDATE ON content_reports  TO mentora_app;
