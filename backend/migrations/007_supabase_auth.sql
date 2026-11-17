-- Supabase Auth subject -> app user mapping (S4-05).
-- Existing accounts keep their ids and foreign keys; the first verified Supabase
-- login with the same email links the row instead of creating a duplicate.
ALTER TABLE users ADD COLUMN IF NOT EXISTS auth_user_id text;
CREATE UNIQUE INDEX IF NOT EXISTS users_auth_user_id_unique
 ON users (auth_user_id) WHERE auth_user_id IS NOT NULL;
