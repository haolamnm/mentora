-- Keep the discovery query on the server for the lifetime of one sign-in.
ALTER TABLE oauth_states ADD COLUMN IF NOT EXISTS discovery_query text;
