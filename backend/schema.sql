CREATE EXTENSION IF NOT EXISTS btree_gist;
DO $$ BEGIN
 IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'mentora_app') THEN
  CREATE ROLE mentora_app NOLOGIN;
 END IF;
END $$;
CREATE TABLE IF NOT EXISTS users (
 id text PRIMARY KEY, name text NOT NULL, role text NOT NULL CHECK (role IN ('learner','mentor'))
);
CREATE TABLE IF NOT EXISTS sessions (
 token_hash text PRIMARY KEY, user_id text NOT NULL REFERENCES users(id), expires_at timestamptz NOT NULL
);
CREATE TABLE IF NOT EXISTS slots (
 id text PRIMARY KEY, mentor_id text NOT NULL REFERENCES users(id),
 starts_at timestamptz NOT NULL, ends_at timestamptz NOT NULL,
 held_by text REFERENCES users(id), held_until timestamptz,
 CHECK (ends_at > starts_at),
 EXCLUDE USING gist (mentor_id WITH =, tstzrange(starts_at, ends_at, '[)') WITH &&)
);
CREATE TABLE IF NOT EXISTS bookings (
 id text PRIMARY KEY, slot_id text NOT NULL REFERENCES slots(id),
 learner_id text NOT NULL REFERENCES users(id), mentor_id text NOT NULL REFERENCES users(id),
 topic text NOT NULL CHECK (length(trim(topic)) BETWEEN 3 AND 160),
 notes text NOT NULL DEFAULT '' CHECK (length(notes) <= 2000),
 status text NOT NULL DEFAULT 'confirmed' CHECK (status IN ('confirmed','cancelled')),
 created_at timestamptz NOT NULL DEFAULT now()
);
CREATE UNIQUE INDEX IF NOT EXISTS one_booking_per_slot ON bookings(slot_id) WHERE status='confirmed';
ALTER TABLE bookings ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS booking_participants ON bookings;
CREATE POLICY booking_participants ON bookings TO mentora_app
 USING (learner_id = current_setting('mentora.user_id', true) OR mentor_id = current_setting('mentora.user_id', true))
 WITH CHECK (learner_id = current_setting('mentora.user_id', true));
GRANT USAGE ON SCHEMA public TO mentora_app;
GRANT SELECT, INSERT, UPDATE ON bookings TO mentora_app;
GRANT SELECT ON users, slots TO mentora_app;
