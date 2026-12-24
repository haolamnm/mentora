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
    def require_admin(user, action: str = "review credentials") -> None:
        # Non-admins get one flat denial: the queue's existence is not confirmed.
        if user["role"] != "admin":
            fail(403, "admin_required", f"Only administrators can {action}.")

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

    def accounts(self, user, query: str, status: str):
        self.require_admin(user, "manage accounts")
        with self.db() as conn:
            rows = AdminRepository(conn).accounts(query, status)
        return {"items": rows, "total": len(rows)}

    def set_account_status(self, user, account_id: str, action: str, reason: str):
        """UC-16. Suspending also cancels the account's future sessions.

        Slots are locked first, in the same slot-then-booking order as UC-03, so a
        confirmation in progress either finishes before (and is cancelled here) or
        re-checks the mentor afterwards and is refused.
        """
        self.require_admin(user, "manage accounts")
        suspend = action == "suspend"
        with self.db() as conn:
            repo = AdminRepository(conn)
            if suspend:
                repo.lock_future_slots(account_id)
            account = repo.lock_account(account_id)
            if not account:
                fail(404, "account_not_found", "Account not found.")
            if account["role"] == "admin":
                fail(
                    403,
                    "admin_protected",
                    "Administrator accounts cannot be suspended here.",
                )
            if bool(account["suspended_at"]) == suspend:
                fail(409, "no_change", f"This account is already {account['status']}.")
            repo.mark_suspended(account_id, suspend)
            cancelled = repo.cancel_future_bookings(account_id) if suspend else 0
            act_as(conn, user["id"])
            repo.audit_account(account_id, user["id"], action, reason)
        return {
            "id": account_id,
            "status": "suspended" if suspend else "active",
            "cancelled_bookings": cancelled,
        }
