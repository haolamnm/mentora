-- Google OAuth identity, onboarding tickets and session support (S4-05).
-- Additive only: PA3 users, sessions, slots and bookings stay intact and every
-- statement is safe to re-run at startup and in tests.

ALTER TABLE users ADD COLUMN IF NOT EXISTS email text;
-- Existing PA3/S4 accounts were seeded or created by demo sign-in, so they have
-- already chosen a role. New Google accounts exist only after onboarding.
ALTER TABLE users ADD COLUMN IF NOT EXISTS onboarded_at timestamptz;
UPDATE users SET onboarded_at = coalesce(onboarded_at, now());

-- One account per verified email; NULL emails (legacy synthetic identities) stay allowed.
CREATE UNIQUE INDEX IF NOT EXISTS users_email_unique
 ON users (lower(email)) WHERE email IS NOT NULL;

-- Provider subject ("sub") is the stable Google identifier; email can change.
CREATE TABLE IF NOT EXISTS identities (
 provider text NOT NULL CHECK (provider IN ('google')),
 subject text NOT NULL CHECK (length(subject) BETWEEN 1 AND 255),
 user_id text NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 email text,
 linked_at timestamptz NOT NULL DEFAULT now(),
 PRIMARY KEY (provider, subject)
);
CREATE UNIQUE INDEX IF NOT EXISTS one_identity_per_provider_account
 ON identities (provider, user_id);

-- Single-use CSRF state for the authorization-code redirect.
CREATE TABLE IF NOT EXISTS oauth_states (
 token_hash text PRIMARY KEY,
 created_at timestamptz NOT NULL DEFAULT now(),
 expires_at timestamptz NOT NULL,
 used_at timestamptz
);

-- A first-time provider identity is not a user yet: onboarding (role choice)
-- must complete server-side before any account or session exists.
CREATE TABLE IF NOT EXISTS signup_tickets (
 token_hash text PRIMARY KEY,
 provider text NOT NULL CHECK (provider IN ('google')),
 subject text NOT NULL,
 email text NOT NULL,
 display_name text NOT NULL,
 created_at timestamptz NOT NULL DEFAULT now(),
 expires_at timestamptz NOT NULL,
 used_at timestamptz
);

-- Identity, state and ticket rows are read only by the privileged service
-- connection, like sessions. mentora_app is deliberately not granted access.
