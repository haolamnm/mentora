"""S4-30: resource ownership and file validation.

Blocked scaffolding. The current source has no resource table, migration,
storage boundary or API route (S4-26/S4-27 are not delivered on `main` as of
2026-11-16). These cases must be enabled against the agreed contract instead of
being replaced by a prototype or an invented endpoint.

Required contract before enabling:
- upload: mentor-only multipart upload with title/course metadata and a file
- list/search: learner-readable published resources
- download: exact stored bytes with the stored content type
- delete: owner-only removal
- storage root: configured server-side path; no client-controlled traversal
"""

import pytest

pytestmark = pytest.mark.skip(
    reason="Blocked by S4-26/S4-27: no resource API, schema or storage boundary exists"
)


def test_mentor_upload_and_learner_download_round_trip(client):
    """Allowed mentor uploads; learner download returns identical bytes."""


def test_learner_cannot_upload_a_resource(client):
    """Learner upload is forbidden and creates no row or file."""


def test_outsider_cannot_download_a_private_resource(client):
    """Outsider receives 404 and no bytes or metadata leak."""


def test_oversize_and_disallowed_file_leave_no_orphan(client):
    """Oversize/disallowed upload is rejected and leaves no usable orphan."""


def test_path_traversal_filename_stays_inside_storage_root(client):
    """Traversal names are rejected or sanitized; resolved path stays in root."""


def test_missing_resource_returns_404(client):
    """Unknown resource ID returns 404 without a storage error."""


def test_owner_can_delete_and_non_owner_cannot(client):
    """Owner deletion removes row and bytes; non-owner deletion is denied."""
