"""Service Layer: administrator credential review.

Authorization is server-side only: the session role decides, never a request field.
PostgreSQL RLS independently refuses a non-administrator UPDATE.
"""

from contextlib import contextmanager

from mentora.core.db import act_as
from mentora.core.errors import fail
from mentora.features.admin.repository import AdminRepository


class AdminService:
    def __init__(self, db):
        self.db = db

    @contextmanager
    def transaction(self, user):
        with self.db() as conn:
            act_as(conn, user["id"])
            yield conn

    @staticmethod
    def require_admin(user) -> None:
        # Non-admins get one flat denial: the queue's existence is not confirmed.
        if user["role"] != "admin":
            fail(403, "admin_required", "Only administrators can review credentials.")

    def queue(self, user, status: str = "pending"):
        self.require_admin(user)
        with self.transaction(user) as conn:
            rows = AdminRepository(conn).queue(status)
        return {"items": rows, "total": len(rows)}

    def decide(self, user, credential_id, outcome: str, reason: str):
        self.require_admin(user)
        with self.transaction(user) as conn:
            repo = AdminRepository(conn)
            if not repo.credential(credential_id):
                fail(404, "credential_not_found", "Credential not found.")
            decided = repo.decide(credential_id, outcome, user["id"], reason)
            if not decided:
                fail(
                    409,
                    "already_decided",
                    "This credential was already reviewed; decisions are not overwritten.",
                )
            audit = repo.audit(
                credential_id, decided["mentor_id"], user["id"], outcome, reason
            )
            return {
                "credential_id": decided["id"],
                "mentor_id": decided["mentor_id"],
                "outcome": decided["status"],
                "reason": decided["decision_reason"],
                "decided_by": decided["reviewed_by"],
                "decided_at": audit["decided_at"],
                "credential_status": repo.credential_status(decided["mentor_id"]),
            }
