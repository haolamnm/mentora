-- Study feed (spec 011): posts, replies and Helpful marks.
-- Additive and idempotent: PA3 booking, learning-core and practice tables stay intact.
-- Content is visible to every signed-in user, so reads are not participant-scoped;
-- writes are owner-only and aggregates never reveal who reacted.

-- Role/kind rule used by the posts insert policy (mentors may offer open times).
CREATE OR REPLACE FUNCTION feed_role_can_post(p_uid text, p_kind text) RETURNS boolean
 LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog, public AS $$
 SELECT coalesce((
  SELECT CASE WHEN u.role = 'mentor' THEN p_kind IN ('question', 'offer', 'tip')
              ELSE p_kind = 'question' END
  FROM public.users u WHERE u.id = p_uid
 ), false)
$$;
REVOKE ALL ON FUNCTION feed_role_can_post(text, text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION feed_role_can_post(text, text) TO mentora_app;

-- Tag limits (<=5 tags, each 1-30 characters). Pydantic validates the same rule;
-- the constraint keeps direct SQL writes honest.
CREATE OR REPLACE FUNCTION feed_tags_ok(p_tags text[]) RETURNS boolean
 LANGUAGE sql IMMUTABLE AS $$
 SELECT coalesce(cardinality(p_tags), 0) <= 5
   AND coalesce(
    (SELECT bool_and(char_length(tag) BETWEEN 1 AND 30) FROM unnest(p_tags) AS tag),
    true)
$$;
REVOKE ALL ON FUNCTION feed_tags_ok(text[]) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION feed_tags_ok(text[]) TO mentora_app;

CREATE TABLE IF NOT EXISTS posts (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 author_id text NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 kind text NOT NULL CHECK (kind IN ('question', 'offer', 'tip')),
 body text NOT NULL CHECK (char_length(body) BETWEEN 1 AND 2000),
 tags text[] NOT NULL DEFAULT '{}' CHECK (feed_tags_ok(tags)),
 created_at timestamptz NOT NULL DEFAULT now(),
 removed_at timestamptz
);

CREATE TABLE IF NOT EXISTS replies (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 post_id uuid NOT NULL REFERENCES posts(id) ON DELETE CASCADE,
 author_id text NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 body text NOT NULL CHECK (char_length(body) BETWEEN 1 AND 1000),
 created_at timestamptz NOT NULL DEFAULT now(),
 removed_at timestamptz
);

CREATE TABLE IF NOT EXISTS post_helpfuls (
 post_id uuid NOT NULL REFERENCES posts(id) ON DELETE CASCADE,
 user_id text NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 created_at timestamptz NOT NULL DEFAULT now(),
 PRIMARY KEY (post_id, user_id)
);

CREATE INDEX IF NOT EXISTS posts_created
 ON posts (created_at DESC, id DESC) WHERE removed_at IS NULL;
CREATE INDEX IF NOT EXISTS posts_author_created
 ON posts (author_id, created_at DESC) WHERE removed_at IS NULL;
CREATE INDEX IF NOT EXISTS replies_post_created
 ON replies (post_id, created_at) WHERE removed_at IS NULL;

-- Helpful counts are aggregate-only: RLS shows a user only their own mark, so
-- totals come from a SECURITY DEFINER function that does not expose rows.
CREATE OR REPLACE FUNCTION post_helpful_count(p_post uuid) RETURNS integer
 LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog, public AS $$
 SELECT count(*)::int FROM public.post_helpfuls h WHERE h.post_id = p_post
$$;
REVOKE ALL ON FUNCTION post_helpful_count(uuid) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION post_helpful_count(uuid) TO mentora_app;

-- The next free slot for a mentor offer, read live (taken or held slots excluded).
CREATE OR REPLACE FUNCTION mentor_next_open(p_mentor text) RETURNS jsonb
 LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog, public AS $$
 SELECT jsonb_build_object(
  'slot_id', s.id, 'starts_at', s.starts_at, 'ends_at', s.ends_at)
 FROM public.slots s
 WHERE s.mentor_id = p_mentor
   AND s.starts_at > now()
   AND (s.held_until IS NULL OR s.held_until <= now())
   AND NOT EXISTS (
    SELECT 1 FROM public.bookings b
    WHERE b.slot_id = s.id AND b.status = 'confirmed')
 ORDER BY s.starts_at
 LIMIT 1
$$;
REVOKE ALL ON FUNCTION mentor_next_open(text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION mentor_next_open(text) TO mentora_app;

-- Author card for a post or reply. Posts are public to signed-in users, so a
-- name is resolved even when production users_read hides learner rows; the
-- function still returns only the viewer or someone who has visible content.
CREATE OR REPLACE FUNCTION feed_author(p_uid text) RETURNS jsonb
 LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog, public AS $$
 SELECT jsonb_build_object(
  'id', u.id, 'name', u.name, 'role', u.role,
  'headline', coalesce(p.headline, ''), 'avatar_url', NULL::text)
 FROM public.users u
 LEFT JOIN public.mentor_profiles p ON p.user_id = u.id AND p.published
 WHERE u.id = p_uid
   AND (
    p_uid = current_setting('mentora.user_id', true)
    OR EXISTS (
     SELECT 1 FROM public.posts po
     WHERE po.author_id = u.id AND po.removed_at IS NULL)
    OR EXISTS (
     SELECT 1 FROM public.replies r
     WHERE r.author_id = u.id AND r.removed_at IS NULL)
   )
$$;
REVOKE ALL ON FUNCTION feed_author(text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION feed_author(text) TO mentora_app;

ALTER TABLE posts ENABLE ROW LEVEL SECURITY;
ALTER TABLE replies ENABLE ROW LEVEL SECURITY;
ALTER TABLE post_helpfuls ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS post_read ON posts;
CREATE POLICY post_read ON posts FOR SELECT TO mentora_app
 USING (
  removed_at IS NULL
  OR author_id = current_setting('mentora.user_id', true)
 );

DROP POLICY IF EXISTS post_insert ON posts;
CREATE POLICY post_insert ON posts FOR INSERT TO mentora_app
 WITH CHECK (
  author_id = current_setting('mentora.user_id', true)
  AND feed_role_can_post(author_id, kind)
 );

DROP POLICY IF EXISTS post_author_update ON posts;
CREATE POLICY post_author_update ON posts FOR UPDATE TO mentora_app
 USING (author_id = current_setting('mentora.user_id', true))
 WITH CHECK (author_id = current_setting('mentora.user_id', true));

DROP POLICY IF EXISTS reply_read ON replies;
CREATE POLICY reply_read ON replies FOR SELECT TO mentora_app
 USING (
  author_id = current_setting('mentora.user_id', true)
  OR (
   removed_at IS NULL
   AND EXISTS (
    SELECT 1 FROM posts p WHERE p.id = replies.post_id AND p.removed_at IS NULL)
  )
 );

DROP POLICY IF EXISTS reply_insert ON replies;
CREATE POLICY reply_insert ON replies FOR INSERT TO mentora_app
 WITH CHECK (
  author_id = current_setting('mentora.user_id', true)
  AND removed_at IS NULL
  AND EXISTS (
   SELECT 1 FROM posts p WHERE p.id = replies.post_id AND p.removed_at IS NULL)
 );

DROP POLICY IF EXISTS reply_author_update ON replies;
CREATE POLICY reply_author_update ON replies FOR UPDATE TO mentora_app
 USING (author_id = current_setting('mentora.user_id', true))
 WITH CHECK (author_id = current_setting('mentora.user_id', true));

DROP POLICY IF EXISTS helpful_read ON post_helpfuls;
CREATE POLICY helpful_read ON post_helpfuls FOR SELECT TO mentora_app
 USING (user_id = current_setting('mentora.user_id', true));

DROP POLICY IF EXISTS helpful_insert ON post_helpfuls;
CREATE POLICY helpful_insert ON post_helpfuls FOR INSERT TO mentora_app
 WITH CHECK (
  user_id = current_setting('mentora.user_id', true)
  AND EXISTS (
   SELECT 1 FROM posts p WHERE p.id = post_helpfuls.post_id AND p.removed_at IS NULL)
 );

DROP POLICY IF EXISTS helpful_delete ON post_helpfuls;
CREATE POLICY helpful_delete ON post_helpfuls FOR DELETE TO mentora_app
 USING (user_id = current_setting('mentora.user_id', true));

GRANT SELECT, INSERT, UPDATE ON posts, replies TO mentora_app;
GRANT SELECT, INSERT, DELETE ON post_helpfuls TO mentora_app;

DO $$ BEGIN
 IF EXISTS (SELECT FROM pg_roles WHERE rolname = 'anon') THEN
  REVOKE ALL ON posts, replies, post_helpfuls FROM anon;
 END IF;
 IF EXISTS (SELECT FROM pg_roles WHERE rolname = 'authenticated') THEN
  REVOKE ALL ON posts, replies, post_helpfuls FROM authenticated;
 END IF;
END $$;
