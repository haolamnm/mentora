-- Supabase's postgres role is not a superuser. It can create mentora_app but,
-- unlike a local superuser, it also needs the SET option to switch into it.
DO $$ BEGIN
 IF EXISTS (SELECT FROM pg_roles WHERE rolname = 'mentora_app')
    AND EXISTS (SELECT FROM pg_roles WHERE rolname = 'postgres') THEN
  GRANT mentora_app TO postgres WITH SET TRUE, INHERIT FALSE;
 END IF;
END $$;
