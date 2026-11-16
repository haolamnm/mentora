-- 007: trim tables that no service, route or test consumes in this project.
-- The claim flow, class applications, study resources and provider identities
-- are not wired into the API; keeping them adds RLS and maintenance surface.
-- Idempotent: safe to run on every startup.

DROP FUNCTION IF EXISTS claim_mentor_profile(text, text);

DROP TABLE IF EXISTS class_applications CASCADE;
DROP TABLE IF EXISTS mentor_profile_claims CASCADE;
DROP TABLE IF EXISTS resources CASCADE;
DROP TABLE IF EXISTS auth_identities CASCADE;
