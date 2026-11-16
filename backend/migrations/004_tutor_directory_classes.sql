-- 004: tutor directory and class requests. Evolves mentor_profiles into the one
-- profile entity for app mentors and imported listings, adds provenance, the
-- student roster, classes with protected private details, and taxonomy joins.

-- Mentor profiles: independent stable ID, optional unique owner.
ALTER TABLE mentor_profiles ADD COLUMN IF NOT EXISTS id uuid;
UPDATE mentor_profiles SET id=gen_random_uuid() WHERE id IS NULL;
ALTER TABLE mentor_profiles ALTER COLUMN id SET NOT NULL;
ALTER TABLE mentor_profiles ALTER COLUMN id SET DEFAULT gen_random_uuid();
ALTER TABLE mentor_profiles DROP CONSTRAINT IF EXISTS mentor_profiles_pkey;
DO $$ BEGIN
 IF NOT EXISTS (SELECT 1 FROM pg_constraint
   WHERE conname='mentor_profiles_id_pkey' AND conrelid='mentor_profiles'::regclass) THEN
  ALTER TABLE mentor_profiles ADD CONSTRAINT mentor_profiles_id_pkey PRIMARY KEY (id);
 END IF;
END $$;
ALTER TABLE mentor_profiles ALTER COLUMN user_id DROP NOT NULL;
CREATE UNIQUE INDEX IF NOT EXISTS mentor_profiles_user_unique
 ON mentor_profiles(user_id) WHERE user_id IS NOT NULL;

ALTER TABLE mentor_profiles ADD COLUMN IF NOT EXISTS origin text NOT NULL DEFAULT 'mentora';
ALTER TABLE mentor_profiles DROP CONSTRAINT IF EXISTS mentor_profiles_origin_check;
ALTER TABLE mentor_profiles ADD CONSTRAINT mentor_profiles_origin_check
 CHECK (origin IN ('mentora','external'));

ALTER TABLE mentor_profiles ADD COLUMN IF NOT EXISTS public_name text NOT NULL DEFAULT '';
ALTER TABLE mentor_profiles ADD COLUMN IF NOT EXISTS occupation text;
ALTER TABLE mentor_profiles DROP CONSTRAINT IF EXISTS mentor_profiles_occupation_check;
ALTER TABLE mentor_profiles ADD CONSTRAINT mentor_profiles_occupation_check
 CHECK (occupation IS NULL OR occupation IN ('student','teacher','graduate'));

ALTER TABLE mentor_profiles ADD COLUMN IF NOT EXISTS school text NOT NULL DEFAULT '';
ALTER TABLE mentor_profiles ADD COLUMN IF NOT EXISTS major text NOT NULL DEFAULT '';
ALTER TABLE mentor_profiles ADD COLUMN IF NOT EXISTS graduation_year smallint;
ALTER TABLE mentor_profiles DROP CONSTRAINT IF EXISTS mentor_profiles_graduation_check;
ALTER TABLE mentor_profiles ADD CONSTRAINT mentor_profiles_graduation_check
 CHECK (graduation_year IS NULL OR graduation_year BETWEEN 1900 AND 2100);

ALTER TABLE mentor_profiles ADD COLUMN IF NOT EXISTS delivery_mode text;
ALTER TABLE mentor_profiles ADD COLUMN IF NOT EXISTS source_note text NOT NULL DEFAULT '';
ALTER TABLE mentor_profiles DROP CONSTRAINT IF EXISTS mentor_profiles_delivery_check;
ALTER TABLE mentor_profiles ADD CONSTRAINT mentor_profiles_delivery_check
 CHECK (delivery_mode IS NULL OR delivery_mode IN ('online','offline','both'));

ALTER TABLE mentor_profiles ADD COLUMN IF NOT EXISTS publication_state text NOT NULL DEFAULT 'draft';
ALTER TABLE mentor_profiles DROP CONSTRAINT IF EXISTS mentor_profiles_publication_check;
ALTER TABLE mentor_profiles ADD CONSTRAINT mentor_profiles_publication_check
 CHECK (publication_state IN ('draft','published','hidden'));

ALTER TABLE mentor_profiles ADD COLUMN IF NOT EXISTS review_state text NOT NULL DEFAULT 'approved';
ALTER TABLE mentor_profiles DROP CONSTRAINT IF EXISTS mentor_profiles_review_check;
ALTER TABLE mentor_profiles ADD CONSTRAINT mentor_profiles_review_check
 CHECK (review_state IN ('pending','approved','rejected'));

ALTER TABLE mentor_profiles ADD COLUMN IF NOT EXISTS first_import_batch_id uuid;
ALTER TABLE mentor_profiles ADD COLUMN IF NOT EXISTS last_import_batch_id uuid;
ALTER TABLE mentor_profiles ADD COLUMN IF NOT EXISTS created_at timestamptz NOT NULL DEFAULT now();
ALTER TABLE mentor_profiles ADD COLUMN IF NOT EXISTS updated_at timestamptz NOT NULL DEFAULT now();

-- Backfill transitional columns from the pre-foundation model.
UPDATE mentor_profiles p SET public_name=u.name
 FROM users u WHERE u.id=p.user_id AND p.public_name='';
UPDATE mentor_profiles SET publication_state='published'
 WHERE published AND publication_state='draft';

-- Import provenance for listings: one source record per (source, source_id).
CREATE TABLE IF NOT EXISTS mentor_profile_sources (
 profile_id uuid PRIMARY KEY REFERENCES mentor_profiles(id) ON DELETE CASCADE,
 source text NOT NULL CHECK (length(trim(source)) > 0),
 source_id bigint NOT NULL CHECK (source_id > 0),
 source_url text,
 import_batch_id uuid REFERENCES import_batches(id) ON DELETE SET NULL,
 created_at timestamptz NOT NULL DEFAULT now(),
 UNIQUE (source, source_id)
);

-- Student roster: private administrative data, never an account.
CREATE TABLE IF NOT EXISTS student_directory (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 student_number text NOT NULL UNIQUE CHECK (length(trim(student_number)) > 0),
 full_name text NOT NULL,
 email text NOT NULL UNIQUE CHECK (email = lower(email)),
 first_import_batch_id uuid REFERENCES import_batches(id) ON DELETE SET NULL,
 last_import_batch_id uuid REFERENCES import_batches(id) ON DELETE SET NULL,
 imported_at timestamptz NOT NULL DEFAULT now()
);

-- Class requests: searchable public row plus RLS-protected private details.
CREATE TABLE IF NOT EXISTS classes (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 requester_id text REFERENCES users(id),
 source text,
 source_id bigint,
 status text NOT NULL DEFAULT 'open' CHECK (status IN ('open','assigned')),
 area_id uuid REFERENCES areas(id),
 delivery_mode text CHECK (delivery_mode IN ('online','offline')),
 sessions_per_week smallint CHECK (sessions_per_week > 0),
 minutes_per_session smallint CHECK (minutes_per_session > 0),
 schedule_summary text NOT NULL DEFAULT '',
 first_import_batch_id uuid REFERENCES import_batches(id) ON DELETE SET NULL,
 last_import_batch_id uuid REFERENCES import_batches(id) ON DELETE SET NULL,
 created_at timestamptz NOT NULL DEFAULT now(),
 updated_at timestamptz NOT NULL DEFAULT now(),
 CHECK ((source IS NULL AND source_id IS NULL) OR (source IS NOT NULL AND source_id IS NOT NULL))
);
CREATE INDEX IF NOT EXISTS classes_listing ON classes(status, area_id, created_at);

CREATE TABLE IF NOT EXISTS class_private_details (
 class_id uuid PRIMARY KEY REFERENCES classes(id) ON DELETE CASCADE,
 source_status text,
 address text NOT NULL DEFAULT '',
 schedule text NOT NULL DEFAULT '',
 student_context text NOT NULL DEFAULT '',
 requirements text NOT NULL DEFAULT '',
 source_url text,
 created_at timestamptz NOT NULL DEFAULT now(),
 updated_at timestamptz NOT NULL DEFAULT now()
);

-- Many-to-many taxonomy links.
CREATE TABLE IF NOT EXISTS mentor_profile_subjects (
 profile_id uuid NOT NULL REFERENCES mentor_profiles(id) ON DELETE CASCADE,
 subject_id uuid NOT NULL REFERENCES subjects(id) ON DELETE CASCADE,
 PRIMARY KEY (profile_id, subject_id)
);
CREATE INDEX IF NOT EXISTS mentor_profile_subjects_reverse ON mentor_profile_subjects(subject_id, profile_id);

CREATE TABLE IF NOT EXISTS mentor_profile_levels (
 profile_id uuid NOT NULL REFERENCES mentor_profiles(id) ON DELETE CASCADE,
 level_id uuid NOT NULL REFERENCES teaching_levels(id) ON DELETE CASCADE,
 PRIMARY KEY (profile_id, level_id)
);
CREATE INDEX IF NOT EXISTS mentor_profile_levels_reverse ON mentor_profile_levels(level_id, profile_id);

CREATE TABLE IF NOT EXISTS mentor_profile_areas (
 profile_id uuid NOT NULL REFERENCES mentor_profiles(id) ON DELETE CASCADE,
 area_id uuid NOT NULL REFERENCES areas(id) ON DELETE CASCADE,
 PRIMARY KEY (profile_id, area_id)
);
CREATE INDEX IF NOT EXISTS mentor_profile_areas_reverse ON mentor_profile_areas(area_id, profile_id);

CREATE TABLE IF NOT EXISTS class_subjects (
 class_id uuid NOT NULL REFERENCES classes(id) ON DELETE CASCADE,
 subject_id uuid NOT NULL REFERENCES subjects(id) ON DELETE CASCADE,
 PRIMARY KEY (class_id, subject_id)
);
CREATE INDEX IF NOT EXISTS class_subjects_reverse ON class_subjects(subject_id, class_id);

CREATE TABLE IF NOT EXISTS class_levels (
 class_id uuid NOT NULL REFERENCES classes(id) ON DELETE CASCADE,
 level_id uuid NOT NULL REFERENCES teaching_levels(id) ON DELETE CASCADE,
 PRIMARY KEY (class_id, level_id)
);
CREATE INDEX IF NOT EXISTS class_levels_reverse ON class_levels(level_id, class_id);

-- Row-level security: public rows are discoverable only after review; roster,
-- provenance, and private class details stay restricted to permitted actors.
ALTER TABLE mentor_profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE mentor_profile_sources ENABLE ROW LEVEL SECURITY;
ALTER TABLE student_directory ENABLE ROW LEVEL SECURITY;
ALTER TABLE classes ENABLE ROW LEVEL SECURITY;
ALTER TABLE class_private_details ENABLE ROW LEVEL SECURITY;
ALTER TABLE import_batches ENABLE ROW LEVEL SECURITY;
ALTER TABLE import_issues ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS mentor_profile_read ON mentor_profiles;
CREATE POLICY mentor_profile_read ON mentor_profiles FOR SELECT TO mentora_app
 USING (publication_state='published' AND review_state='approved'
   OR user_id=current_setting('mentora.user_id',true));

DROP POLICY IF EXISTS mentor_profile_write ON mentor_profiles;
CREATE POLICY mentor_profile_write ON mentor_profiles FOR ALL TO mentora_app
 USING (user_id=current_setting('mentora.user_id',true) OR mentora_has_role('admin'))
 WITH CHECK (
  (user_id=current_setting('mentora.user_id',true) AND mentora_has_role('mentor'))
  OR mentora_has_role('admin')
 );

DROP POLICY IF EXISTS profile_source_admin ON mentor_profile_sources;
CREATE POLICY profile_source_admin ON mentor_profile_sources FOR ALL TO mentora_app
 USING (mentora_has_role('admin')) WITH CHECK (mentora_has_role('admin'));

DROP POLICY IF EXISTS roster_admin ON student_directory;
CREATE POLICY roster_admin ON student_directory FOR ALL TO mentora_app
 USING (mentora_has_role('admin')) WITH CHECK (mentora_has_role('admin'));

DROP POLICY IF EXISTS class_read ON classes;
CREATE POLICY class_read ON classes FOR SELECT TO mentora_app
 USING (status='open' OR requester_id=current_setting('mentora.user_id',true)
   OR mentora_has_role('admin'));

DROP POLICY IF EXISTS class_insert ON classes;
CREATE POLICY class_insert ON classes FOR INSERT TO mentora_app
 WITH CHECK (requester_id=current_setting('mentora.user_id',true));

DROP POLICY IF EXISTS class_update ON classes;
CREATE POLICY class_update ON classes FOR UPDATE TO mentora_app
 USING (requester_id=current_setting('mentora.user_id',true) OR mentora_has_role('admin'))
 WITH CHECK (requester_id=current_setting('mentora.user_id',true) OR mentora_has_role('admin'));

DROP POLICY IF EXISTS class_details_read ON class_private_details;
CREATE POLICY class_details_read ON class_private_details FOR SELECT TO mentora_app
 USING (EXISTS(SELECT 1 FROM classes c WHERE c.id=class_id
   AND (c.requester_id=current_setting('mentora.user_id',true)
     OR mentora_has_role('admin'))));

DROP POLICY IF EXISTS batch_admin ON import_batches;
CREATE POLICY batch_admin ON import_batches FOR ALL TO mentora_app
 USING (mentora_has_role('admin')) WITH CHECK (mentora_has_role('admin'));

DROP POLICY IF EXISTS issue_admin ON import_issues;
CREATE POLICY issue_admin ON import_issues FOR ALL TO mentora_app
 USING (mentora_has_role('admin')) WITH CHECK (mentora_has_role('admin'));

GRANT SELECT, INSERT, UPDATE ON mentor_profiles TO mentora_app;
GRANT SELECT, INSERT, UPDATE, DELETE ON classes, class_private_details TO mentora_app;
GRANT SELECT, INSERT, UPDATE ON mentor_profile_subjects, mentor_profile_levels,
 mentor_profile_areas, class_subjects, class_levels TO mentora_app;
GRANT SELECT ON student_directory, mentor_profile_sources, import_batches, import_issues TO mentora_app;
