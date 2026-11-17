"""Authorized study-progress aggregation (local-only S4-28 unblock)."""

from mentora.core.db import act_as
from mentora.features.progress.repository import ProgressRepository


class ProgressService:
    def __init__(self, db):
        self.db = db

    def summary(self, user):
        with self.db() as conn:
            act_as(conn, user["id"])
            repo = ProgressRepository(conn)
            sessions = repo.sessions(user["id"])
            revisions = repo.revision_count(user["id"])
        hours = sum(
            (row["ends_at"] - row["starts_at"]).total_seconds() / 3600
            for row in sessions
        )
        topics = sorted({row["topic"] for row in sessions})
        return {
            "role": user["role"],
            "completed_sessions": len(sessions),
            "study_hours": round(hours, 2),
            "topics": topics,
            "revision_assets": revisions,
            "scope": "own stored sessions only; confidence is not a mastery proof",
        }
