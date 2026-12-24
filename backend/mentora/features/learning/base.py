"""What the learning services share: one transaction per step and room authorization."""

from contextlib import contextmanager

from mentora.ai import adapter as ai_adapter
from mentora.core.db import act_as
from mentora.core.errors import fail
from mentora.features.learning.matching import StoredProfileStrategy


class LearningBase:
    def __init__(self, db, provider_factory=None, strategy=None):
        self.db = db
        self.provider_factory = provider_factory or ai_adapter.configured_provider
        self.strategy = strategy or StoredProfileStrategy()

    @contextmanager
    def transaction(self, user):
        with self.db() as conn:
            act_as(conn, user["id"])
            yield conn

    @staticmethod
    def authorized(repo, workspace_id, user_id, lock=False):
        workspace = repo.workspace(workspace_id, user_id, lock=lock)
        if not workspace:
            fail(404, "workspace_not_found", "Workspace not found.")
        if workspace["booking_status"] != "confirmed":
            fail(
                409,
                "booking_cancelled",
                "The booking was cancelled; workspace access is closed.",
            )
        return workspace
