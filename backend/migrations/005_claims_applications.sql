-- 005: profile ownership claims, class applications, booking-to-class link, and
-- the remaining row-level-security gaps in the data foundation. Additive and
-- idempotent; the migration runner applies every file on each startup.

-- A claim target has one owner, and the owner column must be referenceable by
-- class_applications.mentor_id, so replace the partial unique index with a full
-- unique constraint (NULLs remain allowed and do not conflict).
DO $$ BEGIN
 IF NOT EXISTS (SELECT 1 FROM pg_constraint
   WHERE conname='mentor_profiles_user_key' AND conrelid='mentor_profiles'::regclass) THEN
  ALTER TABLE mentor_profiles ADD CONSTRAINT mentor_profiles_user_key UNIQUE (user_id);
 END IF;
END $$;

ALTER TABLE bookings ADD COLUMN IF NOT EXISTS class_id uuid REFERENCES classes(id) ON DELETE SET NULL;
CREATE INDEX IF NOT EXISTS bookings_class ON bookings(class_id) WHERE class_id IS NOT NULL;

CREATE TABLE IF NOT EXISTS mentor_profile_claims (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 profile_id uuid NOT NULL REFERENCES mentor_profiles(id) ON DELETE CASCADE,
 claimant_user_id text NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 state text NOT NULL DEFAULT 'pending'
   CHECK (state IN ('pending','approved','rejected','withdrawn')),
 note text NOT NULL DEFAULT '' CHECK (length(note) <= 2000),
 created_at timestamptz NOT NULL DEFAULT now(),
 decided_at timestamptz
);
CREATE UNIQUE INDEX IF NOT EXISTS one_pending_claim_per_profile
 ON mentor_profile_claims(profile_id) WHERE state='pending';
CREATE INDEX IF NOT EXISTS claims_by_claimant ON mentor_profile_claims(claimant_user_id, state);

CREATE TABLE IF NOT EXISTS class_applications (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 class_id uuid NOT NULL REFERENCES classes(id) ON DELETE CASCADE,
 mentor_id text NOT NULL REFERENCES mentor_profiles(user_id) ON DELETE CASCADE,
 state text NOT NULL DEFAULT 'pending'
   CHECK (state IN ('pending','accepted','rejected','withdrawn')),
 note text NOT NULL DEFAULT '' CHECK (length(note) <= 2000),
 created_at timestamptz NOT NULL DEFAULT now(),
 decided_at timestamptz,
 UNIQUE (class_id, mentor_id)
);
CREATE UNIQUE INDEX IF NOT EXISTS one_accepted_application_per_class
 ON class_applications(class_id) WHERE state='accepted';
CREATE INDEX IF NOT EXISTS applications_by_mentor ON class_applications(mentor_id, state);

-- Atomic ownership transfer for an imported profile. Runs only through the
-- privileged service connection; the runtime role cannot call it.
CREATE OR REPLACE FUNCTION claim_mentor_profile(placeholder_user_id text, claimant_user_id text)
RETURNS uuid
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path=pg_catalog,public
AS $$
DECLARE
 profile uuid;
 hit boolean;
BEGIN
  SELECT id INTO profile FROM mentor_profiles
   WHERE user_id=placeholder_user_id FOR UPDATE;
  IF profile IS NULL THEN
    RAISE EXCEPTION 'claim_refused: profile not owned by placeholder';
  END IF;

  IF EXISTS (SELECT 1 FROM auth_identities WHERE user_id=placeholder_user_id) THEN
    RAISE EXCEPTION 'claim_refused: placeholder has a login identity';
  END IF;
  IF EXISTS (SELECT 1 FROM slots WHERE mentor_id=placeholder_user_id OR held_by=placeholder_user_id) THEN
    RAISE EXCEPTION 'claim_refused: placeholder has slots';
  END IF;
  IF EXISTS (SELECT 1 FROM bookings WHERE mentor_id=placeholder_user_id OR learner_id=placeholder_user_id) THEN
    RAISE EXCEPTION 'claim_refused: placeholder has bookings';
  END IF;

  -- The credentials table is not part of this schema yet; the guard turns on
  -- automatically when a later migration creates it.
  IF to_regclass('public.credentials') IS NOT NULL THEN
    EXECUTE 'SELECT true FROM public.credentials WHERE user_id=$1 LIMIT 1'
      INTO hit USING placeholder_user_id;
    IF hit THEN
      RAISE EXCEPTION 'claim_refused: placeholder has credentials';
    END IF;
  END IF;

  IF EXISTS (SELECT 1 FROM mentor_profiles WHERE user_id=claimant_user_id) THEN
    RAISE EXCEPTION 'claim_refused: claimant already owns a profile';
  END IF;

  UPDATE mentor_profiles SET user_id=claimant_user_id, updated_at=now() WHERE id=profile;
  DELETE FROM user_roles WHERE user_id=placeholder_user_id;
  DELETE FROM users WHERE id=placeholder_user_id;
  RETURN profile;
END
$$;
REVOKE ALL ON FUNCTION claim_mentor_profile(text, text) FROM PUBLIC;
REVOKE ALL ON FUNCTION claim_mentor_profile(text, text) FROM mentora_app;

-- Row-level security for the remaining public tables. Lookup catalogues are
-- readable by every actor; identity/session tables stay server-only.
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE sessions ENABLE ROW LEVEL SECURITY;
ALTER TABLE slots ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_roles ENABLE ROW LEVEL SECURITY;
ALTER TABLE auth_identities ENABLE ROW LEVEL SECURITY;
ALTER TABLE subjects ENABLE ROW LEVEL SECURITY;
ALTER TABLE teaching_levels ENABLE ROW LEVEL SECURITY;
ALTER TABLE areas ENABLE ROW LEVEL SECURITY;
ALTER TABLE subject_aliases ENABLE ROW LEVEL SECURITY;
ALTER TABLE level_aliases ENABLE ROW LEVEL SECURITY;
ALTER TABLE area_aliases ENABLE ROW LEVEL SECURITY;
ALTER TABLE mentor_profile_subjects ENABLE ROW LEVEL SECURITY;
ALTER TABLE mentor_profile_levels ENABLE ROW LEVEL SECURITY;
ALTER TABLE mentor_profile_areas ENABLE ROW LEVEL SECURITY;
ALTER TABLE class_subjects ENABLE ROW LEVEL SECURITY;
ALTER TABLE class_levels ENABLE ROW LEVEL SECURITY;
ALTER TABLE mentor_profile_claims ENABLE ROW LEVEL SECURITY;
ALTER TABLE class_applications ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS users_read ON users;
CREATE POLICY users_read ON users FOR SELECT TO mentora_app
 USING (
  id=current_setting('mentora.user_id',true)
  OR mentora_has_role('admin')
  OR EXISTS (
   SELECT 1 FROM bookings b
   WHERE (b.learner_id=current_setting('mentora.user_id',true) AND b.mentor_id=users.id)
      OR (b.mentor_id=current_setting('mentora.user_id',true) AND b.learner_id=users.id)
  )
  OR EXISTS (
   SELECT 1 FROM mentor_profiles p
   WHERE p.user_id=users.id AND p.published
     AND p.publication_state='published' AND p.review_state='approved'
  )
 );

DROP POLICY IF EXISTS slots_read ON slots;
CREATE POLICY slots_read ON slots FOR SELECT TO mentora_app
 USING (
  mentor_id=current_setting('mentora.user_id',true)
  OR held_by=current_setting('mentora.user_id',true)
  OR mentora_has_role('admin')
  OR EXISTS (
   SELECT 1 FROM bookings b WHERE b.slot_id=slots.id
    AND (b.learner_id=current_setting('mentora.user_id',true)
      OR b.mentor_id=current_setting('mentora.user_id',true))
  )
 );

DROP POLICY IF EXISTS slots_hold ON slots;
CREATE POLICY slots_hold ON slots FOR UPDATE TO mentora_app
 USING (
  mentor_id=current_setting('mentora.user_id',true)
  OR held_by=current_setting('mentora.user_id',true)
  OR mentora_has_role('admin')
 )
 WITH CHECK (
  mentor_id=current_setting('mentora.user_id',true)
  OR held_by=current_setting('mentora.user_id',true)
  OR mentora_has_role('admin')
 );

DROP POLICY IF EXISTS user_roles_read ON user_roles;
CREATE POLICY user_roles_read ON user_roles FOR SELECT TO mentora_app
 USING (
  user_id=current_setting('mentora.user_id',true) OR mentora_has_role('admin')
 );

DROP POLICY IF EXISTS catalogue_read ON subjects;
CREATE POLICY catalogue_read ON subjects FOR SELECT TO mentora_app USING (true);
DROP POLICY IF EXISTS catalogue_read ON teaching_levels;
CREATE POLICY catalogue_read ON teaching_levels FOR SELECT TO mentora_app USING (true);
DROP POLICY IF EXISTS catalogue_read ON areas;
CREATE POLICY catalogue_read ON areas FOR SELECT TO mentora_app USING (true);
DROP POLICY IF EXISTS catalogue_read ON subject_aliases;
CREATE POLICY catalogue_read ON subject_aliases FOR SELECT TO mentora_app USING (true);
DROP POLICY IF EXISTS catalogue_read ON level_aliases;
CREATE POLICY catalogue_read ON level_aliases FOR SELECT TO mentora_app USING (true);
DROP POLICY IF EXISTS catalogue_read ON area_aliases;
CREATE POLICY catalogue_read ON area_aliases FOR SELECT TO mentora_app USING (true);

DROP POLICY IF EXISTS profile_taxonomy_read ON mentor_profile_subjects;
CREATE POLICY profile_taxonomy_read ON mentor_profile_subjects FOR SELECT TO mentora_app
 USING (EXISTS (SELECT 1 FROM mentor_profiles p WHERE p.id=profile_id));
DROP POLICY IF EXISTS profile_taxonomy_write ON mentor_profile_subjects;
CREATE POLICY profile_taxonomy_write ON mentor_profile_subjects FOR ALL TO mentora_app
 USING (EXISTS (SELECT 1 FROM mentor_profiles p WHERE p.id=profile_id
   AND (p.user_id=current_setting('mentora.user_id',true) OR mentora_has_role('admin'))))
 WITH CHECK (EXISTS (SELECT 1 FROM mentor_profiles p WHERE p.id=profile_id
   AND (p.user_id=current_setting('mentora.user_id',true) OR mentora_has_role('admin'))));

DROP POLICY IF EXISTS profile_taxonomy_read ON mentor_profile_levels;
CREATE POLICY profile_taxonomy_read ON mentor_profile_levels FOR SELECT TO mentora_app
 USING (EXISTS (SELECT 1 FROM mentor_profiles p WHERE p.id=profile_id));
DROP POLICY IF EXISTS profile_taxonomy_write ON mentor_profile_levels;
CREATE POLICY profile_taxonomy_write ON mentor_profile_levels FOR ALL TO mentora_app
 USING (EXISTS (SELECT 1 FROM mentor_profiles p WHERE p.id=profile_id
   AND (p.user_id=current_setting('mentora.user_id',true) OR mentora_has_role('admin'))))
 WITH CHECK (EXISTS (SELECT 1 FROM mentor_profiles p WHERE p.id=profile_id
   AND (p.user_id=current_setting('mentora.user_id',true) OR mentora_has_role('admin'))));

DROP POLICY IF EXISTS profile_taxonomy_read ON mentor_profile_areas;
CREATE POLICY profile_taxonomy_read ON mentor_profile_areas FOR SELECT TO mentora_app
 USING (EXISTS (SELECT 1 FROM mentor_profiles p WHERE p.id=profile_id));
DROP POLICY IF EXISTS profile_taxonomy_write ON mentor_profile_areas;
CREATE POLICY profile_taxonomy_write ON mentor_profile_areas FOR ALL TO mentora_app
 USING (EXISTS (SELECT 1 FROM mentor_profiles p WHERE p.id=profile_id
   AND (p.user_id=current_setting('mentora.user_id',true) OR mentora_has_role('admin'))))
 WITH CHECK (EXISTS (SELECT 1 FROM mentor_profiles p WHERE p.id=profile_id
   AND (p.user_id=current_setting('mentora.user_id',true) OR mentora_has_role('admin'))));

DROP POLICY IF EXISTS class_taxonomy_read ON class_subjects;
CREATE POLICY class_taxonomy_read ON class_subjects FOR SELECT TO mentora_app
 USING (EXISTS (SELECT 1 FROM classes c WHERE c.id=class_id));
DROP POLICY IF EXISTS class_taxonomy_write ON class_subjects;
CREATE POLICY class_taxonomy_write ON class_subjects FOR ALL TO mentora_app
 USING (EXISTS (SELECT 1 FROM classes c WHERE c.id=class_id
   AND (c.requester_id=current_setting('mentora.user_id',true) OR mentora_has_role('admin'))))
 WITH CHECK (EXISTS (SELECT 1 FROM classes c WHERE c.id=class_id
   AND (c.requester_id=current_setting('mentora.user_id',true) OR mentora_has_role('admin'))));

DROP POLICY IF EXISTS class_taxonomy_read ON class_levels;
CREATE POLICY class_taxonomy_read ON class_levels FOR SELECT TO mentora_app
 USING (EXISTS (SELECT 1 FROM classes c WHERE c.id=class_id));
DROP POLICY IF EXISTS class_taxonomy_write ON class_levels;
CREATE POLICY class_taxonomy_write ON class_levels FOR ALL TO mentora_app
 USING (EXISTS (SELECT 1 FROM classes c WHERE c.id=class_id
   AND (c.requester_id=current_setting('mentora.user_id',true) OR mentora_has_role('admin'))))
 WITH CHECK (EXISTS (SELECT 1 FROM classes c WHERE c.id=class_id
   AND (c.requester_id=current_setting('mentora.user_id',true) OR mentora_has_role('admin'))));

DROP POLICY IF EXISTS claims_read ON mentor_profile_claims;
CREATE POLICY claims_read ON mentor_profile_claims FOR SELECT TO mentora_app
 USING (
  claimant_user_id=current_setting('mentora.user_id',true) OR mentora_has_role('admin')
 );
DROP POLICY IF EXISTS claims_insert ON mentor_profile_claims;
CREATE POLICY claims_insert ON mentor_profile_claims FOR INSERT TO mentora_app
 WITH CHECK (claimant_user_id=current_setting('mentora.user_id',true));
DROP POLICY IF EXISTS claims_update ON mentor_profile_claims;
CREATE POLICY claims_update ON mentor_profile_claims FOR UPDATE TO mentora_app
 USING (
  claimant_user_id=current_setting('mentora.user_id',true) OR mentora_has_role('admin')
 )
 WITH CHECK (
  claimant_user_id=current_setting('mentora.user_id',true) OR mentora_has_role('admin')
 );

DROP POLICY IF EXISTS applications_read ON class_applications;
CREATE POLICY applications_read ON class_applications FOR SELECT TO mentora_app
 USING (
  mentor_id=current_setting('mentora.user_id',true)
  OR mentora_has_role('admin')
  OR EXISTS (SELECT 1 FROM classes c WHERE c.id=class_id
    AND c.requester_id=current_setting('mentora.user_id',true))
 );
DROP POLICY IF EXISTS applications_insert ON class_applications;
CREATE POLICY applications_insert ON class_applications FOR INSERT TO mentora_app
 WITH CHECK (
  mentor_id=current_setting('mentora.user_id',true)
  AND EXISTS (SELECT 1 FROM mentor_profiles p WHERE p.user_id=mentor_id)
 );
DROP POLICY IF EXISTS applications_update ON class_applications;
CREATE POLICY applications_update ON class_applications FOR UPDATE TO mentora_app
 USING (
  mentor_id=current_setting('mentora.user_id',true)
  OR mentora_has_role('admin')
  OR EXISTS (SELECT 1 FROM classes c WHERE c.id=class_id
    AND c.requester_id=current_setting('mentora.user_id',true))
 )
 WITH CHECK (
  mentor_id=current_setting('mentora.user_id',true)
  OR mentora_has_role('admin')
  OR EXISTS (SELECT 1 FROM classes c WHERE c.id=class_id
    AND c.requester_id=current_setting('mentora.user_id',true))
 );

GRANT SELECT ON user_roles TO mentora_app;
GRANT SELECT, UPDATE ON slots TO mentora_app;
GRANT SELECT, INSERT, UPDATE ON mentor_profile_claims, class_applications TO mentora_app;
