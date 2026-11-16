-- 006: study-resource metadata. Files live outside PostgreSQL; this table holds
-- only a location reference, classification, review state and contributor.

CREATE TABLE IF NOT EXISTS resources (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 title text NOT NULL CHECK (length(trim(title)) BETWEEN 1 AND 300),
 contributor_user_id text NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 subject_id uuid REFERENCES subjects(id) ON DELETE SET NULL,
 level_id uuid REFERENCES teaching_levels(id) ON DELETE SET NULL,
 location_kind text NOT NULL CHECK (location_kind IN ('r2_object','external_url')),
 r2_object text,
 external_url text,
 checksum text,
 size_bytes bigint CHECK (size_bytes IS NULL OR size_bytes >= 0),
 review_state text NOT NULL DEFAULT 'pending'
   CHECK (review_state IN ('pending','approved','rejected')),
 publication_state text NOT NULL DEFAULT 'draft'
   CHECK (publication_state IN ('draft','published','hidden')),
 created_at timestamptz NOT NULL DEFAULT now(),
 updated_at timestamptz NOT NULL DEFAULT now(),
 CHECK (
  (location_kind='r2_object' AND r2_object IS NOT NULL AND external_url IS NULL)
  OR (location_kind='external_url' AND external_url IS NOT NULL AND r2_object IS NULL)
 ),
 CHECK (publication_state <> 'published' OR review_state='approved'),
 CHECK (publication_state <> 'published' OR subject_id IS NOT NULL OR level_id IS NOT NULL)
);
CREATE INDEX IF NOT EXISTS resources_public ON resources(publication_state, review_state);
CREATE INDEX IF NOT EXISTS resources_by_contributor ON resources(contributor_user_id);
CREATE UNIQUE INDEX IF NOT EXISTS resources_checksum_unique
 ON resources(checksum) WHERE checksum IS NOT NULL;

ALTER TABLE resources ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS resources_read ON resources;
CREATE POLICY resources_read ON resources FOR SELECT TO mentora_app
 USING (
  (publication_state='published' AND review_state='approved')
  OR contributor_user_id=current_setting('mentora.user_id',true)
  OR mentora_has_role('admin')
 );

DROP POLICY IF EXISTS resources_write ON resources;
CREATE POLICY resources_write ON resources FOR ALL TO mentora_app
 USING (
  contributor_user_id=current_setting('mentora.user_id',true) OR mentora_has_role('admin')
 )
 WITH CHECK (
  contributor_user_id=current_setting('mentora.user_id',true) OR mentora_has_role('admin')
 );

GRANT SELECT, INSERT, UPDATE, DELETE ON resources TO mentora_app;
