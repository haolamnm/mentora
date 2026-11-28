-- One connections implementation (010_connections.sql, SCRUM-107).
-- An unmerged branch applied its own 012_connections.sql to the hosted database,
-- adding permissive policies that would widen 010's access rules. Drop them.
DROP POLICY IF EXISTS connection_read ON connections;
DROP POLICY IF EXISTS connection_insert ON connections;
DROP POLICY IF EXISTS connection_respond ON connections;
DROP POLICY IF EXISTS connection_reopen ON connections;
DROP POLICY IF EXISTS connection_delete ON connections;
DROP FUNCTION IF EXISTS mentor_is_published(text);
