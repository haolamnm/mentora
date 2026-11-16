-- 014: read-only view with the requested column order: id, name, email, ...
-- security_invoker keeps the caller's RLS, so draft/pending profiles stay hidden.

DROP VIEW IF EXISTS mentor_profiles_ordered;
CREATE VIEW mentor_profiles_ordered WITH (security_invoker=true) AS
SELECT p.id,
       COALESCE(NULLIF(p.public_name, ''), u.name, '') AS name,
       p.email,
       p.user_id,
       p.bio,
       p.courses,
       p.published,
       p.occupation,
       p.school,
       p.major,
       p.graduation_year,
       p.publication_state,
       p.review_state,
       p.first_import_batch_id,
       p.last_import_batch_id,
       p.created_at,
       p.updated_at
FROM mentor_profiles p
LEFT JOIN users u ON u.id = p.user_id;

GRANT SELECT ON mentor_profiles_ordered TO mentora_app;
