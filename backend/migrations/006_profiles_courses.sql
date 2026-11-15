-- S4-07: additive profile, course and identity columns. PA3 bookings, sessions
-- and learning workspaces are preserved; every statement is re-runnable.
CREATE TABLE IF NOT EXISTS courses (
 code text PRIMARY KEY,
 name text NOT NULL,
 department text NOT NULL DEFAULT ''
);

INSERT INTO courses(code,name,department) VALUES
 ('cs162','Data Structures','Computer Science'),
 ('cs163','Discrete Structures','Computer Science'),
 ('cs201','Programming Systems','Computer Science')
ON CONFLICT (code) DO NOTHING;

INSERT INTO courses(code,name)
SELECT DISTINCT lower(c), initcap(replace(c,'-',' '))
FROM mentor_profiles, unnest(courses) c
ON CONFLICT (code) DO NOTHING;

ALTER TABLE users ADD COLUMN IF NOT EXISTS email text;
ALTER TABLE users ADD COLUMN IF NOT EXISTS full_name text;
ALTER TABLE users ADD COLUMN IF NOT EXISTS created_at timestamptz NOT NULL DEFAULT now();
UPDATE users SET full_name=name WHERE full_name IS NULL;
UPDATE users SET email=lower(replace(id,' ','.'))||'@mentora.local' WHERE email IS NULL;
ALTER TABLE users ALTER COLUMN email SET NOT NULL;
ALTER TABLE users ALTER COLUMN full_name SET NOT NULL;
CREATE UNIQUE INDEX IF NOT EXISTS users_email_unique ON users(lower(email));

ALTER TABLE mentor_profiles ADD COLUMN IF NOT EXISTS course_code text REFERENCES courses(code);
ALTER TABLE mentor_profiles ADD COLUMN IF NOT EXISTS hourly_rate numeric(10,2) NOT NULL DEFAULT 0
 CHECK (hourly_rate >= 0);
ALTER TABLE mentor_profiles ADD COLUMN IF NOT EXISTS rating_avg numeric(3,2) NOT NULL DEFAULT 0
 CHECK (rating_avg BETWEEN 0 AND 5);
ALTER TABLE mentor_profiles ADD COLUMN IF NOT EXISTS is_verified boolean NOT NULL DEFAULT false;

UPDATE mentor_profiles p SET course_code=(
 SELECT c.code FROM courses c WHERE c.code=ANY(p.courses) ORDER BY c.code LIMIT 1
) WHERE p.course_code IS NULL;

CREATE INDEX IF NOT EXISTS mentor_profiles_published_idx
 ON mentor_profiles(published) WHERE published;
CREATE INDEX IF NOT EXISTS mentor_profiles_courses_gin ON mentor_profiles USING gin(courses);
CREATE INDEX IF NOT EXISTS mentor_profiles_subjects_gin ON mentor_profiles USING gin(subjects);
CREATE INDEX IF NOT EXISTS mentor_profiles_level_idx ON mentor_profiles(lower(school_level));
CREATE INDEX IF NOT EXISTS mentor_profiles_rating_idx ON mentor_profiles(rating_avg DESC, user_id);

GRANT SELECT ON courses TO mentora_app;
