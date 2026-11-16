"""Expected public schema after migrations 001-006 (spec 005).

Keep in sync with specs/005-schema-reconciliation/contracts/schema-inventory.md.
"""

EXPECTED_TABLES = {
    "area_aliases",
    "areas",
    "bookings",
    "class_levels",
    "class_subjects",
    "classes",
    "import_batches",
    "import_issues",
    "level_aliases",
    "mentor_profile_areas",
    "mentor_profile_levels",
    "mentor_profile_sources",
    "mentor_profile_subjects",
    "mentor_profiles",
    "revision_assets",
    "revision_requests",
    "sessions",
    "slots",
    "student_directory",
    "subject_aliases",
    "subjects",
    "teaching_levels",
    "user_roles",
    "users",
    "workspace_consents",
    "workspace_versions",
    "workspaces",
}

KEY_COLUMNS = {
    ("mentor_profiles", "id"): "uuid",
    ("mentor_profiles", "user_id"): "text",
    ("mentor_profile_sources", "source_id"): "bigint",
    ("classes", "id"): "uuid",
    ("classes", "area_id"): "uuid",
    ("bookings", "class_id"): "uuid",
    ("student_directory", "student_number"): "text",
    ("areas", "id"): "uuid",
    ("area_aliases", "normalized"): "text",
    ("import_batches", "id"): "uuid",
}

# Objects the supplied diagram shows that no migration creates. They must not
# appear as real tables/views, and the reconciliation table must name them.
ABSENT_TABLES = {
    "credentials",
    "credential_decisions",
    "application_events",
    "courses",
    "oauth_states",
    "signup_tickets",
    "identities",
    "auth_identities",
    "mentor_profile_claims",
    "class_applications",
    "resources",
    "class_private_details",
    "mentor_areas",
    "mentor_contact",
    "mentor_credential_status",
}

ABSENT_COLUMNS = {
    ("users", "email"),
    ("users", "onboarded_at"),
    ("mentor_profiles", "teaching_scope"),
    ("mentor_profiles", "out_of_scope"),
}

CANONICAL_NAMES = {
    "mentor_profile_areas": {"mentor_areas"},
    "mentor_profile_sources": set(),
}

SERVER_ONLY = {"sessions"}

# Tables whose policy must never be an unconditional public read.
NEVER_PUBLIC = {"student_directory", "classes"}
