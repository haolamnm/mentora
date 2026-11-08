-- Deterministic development/demo accounts. Safe to run repeatedly.
-- These rows contain no passwords or authentication secrets.

-- The seed connection is an administrative migration session. This setting
-- works with FORCE ROW LEVEL SECURITY on both local PostgreSQL and Supabase.
SET request.jwt.claim.role = 'service_role';

INSERT INTO public.roles (code, description)
VALUES
    ('mentee', 'Learner seeking peer mentorship'),
    ('mentor', 'Peer tutor offering mentorship'),
    ('admin', 'Platform administrator')
ON CONFLICT (code) DO UPDATE
SET description = EXCLUDED.description;

INSERT INTO public.account_status (code, description)
VALUES
    ('active', 'Account can sign in and use the platform'),
    ('pending', 'Account is awaiting onboarding'),
    ('suspended', 'Account access is disabled')
ON CONFLICT (code) DO UPDATE
SET description = EXCLUDED.description;

INSERT INTO public.users (
    id, email, student_id, full_name, role_id, account_status_id
)
SELECT
    seed.id,
    seed.email,
    seed.student_id,
    seed.full_name,
    roles.id,
    account_status.id
FROM (
    VALUES
        ('00000000-0000-4000-8000-000000000001'::uuid, 'minh.tran.demo@gmail.com', 'HS240001', 'Minh Tran'),
        ('00000000-0000-4000-8000-000000000002'::uuid, 'an.pham.demo@gmail.com', '24129001', 'An Pham'),
        ('00000000-0000-4000-8000-000000000003'::uuid, 'linh.nguyen.demo@gmail.com', '21127001', 'Linh Nguyen'),
        ('00000000-0000-4000-8000-000000000004'::uuid, 'thao.le.admin@example.com', NULL, 'Thao Le')
) AS seed(id, email, student_id, full_name)
JOIN public.roles ON roles.code = CASE seed.id
    WHEN '00000000-0000-4000-8000-000000000003'::uuid THEN 'mentor'
    WHEN '00000000-0000-4000-8000-000000000004'::uuid THEN 'admin'
    ELSE 'mentee'
END
JOIN public.account_status ON account_status.code = 'active'
ON CONFLICT (id) DO UPDATE
SET email = EXCLUDED.email,
    student_id = EXCLUDED.student_id,
    full_name = EXCLUDED.full_name,
    role_id = EXCLUDED.role_id,
    account_status_id = EXCLUDED.account_status_id;

INSERT INTO public.profiles (
    user_id, display_name, school_level, school_name, bio, subjects,
    is_mentor, is_verified, hourly_rate
)
VALUES
    (
        '00000000-0000-4000-8000-000000000001',
        'Minh Tran',
        'high_school',
        'Le Hong Phong High School',
        'Grade 12 learner preparing for the national graduation exam.',
        ARRAY['Mathematics', 'Physics'],
        false,
        false,
        NULL
    ),
    (
        '00000000-0000-4000-8000-000000000002',
        'An Pham',
        'university',
        'VNU-HCM University of Science',
        'First-year student working through introductory programming and calculus.',
        ARRAY['Programming', 'Calculus'],
        false,
        false,
        NULL
    ),
    (
        '00000000-0000-4000-8000-000000000003',
        'Linh Nguyen',
        'university',
        'VNU-HCM University of Science',
        'Final-year computer science student and peer tutor with two years of mentoring experience.',
        ARRAY['Algorithms', 'Data Structures', 'Programming'],
        true,
        true,
        120000.00
    ),
    (
        '00000000-0000-4000-8000-000000000004',
        'Thao Le',
        'university',
        'Mentora Operations',
        'Trust and safety administrator.',
        ARRAY[]::text[],
        false,
        false,
        NULL
    )
ON CONFLICT (user_id) DO UPDATE
SET display_name = EXCLUDED.display_name,
    school_level = EXCLUDED.school_level,
    school_name = EXCLUDED.school_name,
    bio = EXCLUDED.bio,
    subjects = EXCLUDED.subjects,
    is_mentor = EXCLUDED.is_mentor,
    is_verified = EXCLUDED.is_verified,
    hourly_rate = EXCLUDED.hourly_rate;
