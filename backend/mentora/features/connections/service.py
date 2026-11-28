"""Service Layer: connection authorization, lifecycle and transactions (FG2)."""

from uuid import uuid4

from mentora.core.db import act_as
from mentora.core.errors import fail
from mentora.features.connections.repository import ConnectionRepository


class ConnectionService:
    def __init__(self, db):
        self.db = db

    def list(self, user):
        if user["role"] not in ("learner", "mentor"):
            fail(403, "role_not_allowed", "Connections are for learners and mentors.")
        with self.db() as conn:
            act_as(conn, user["id"])
            return ConnectionRepository(conn).list_for(user["id"])

    def request(self, user, body):
        """Create a request, or return the live one for the same pair unchanged."""
        if user["role"] != "learner":
            fail(403, "learners_only", "Only learners can ask to connect.")
        with self.db() as conn:
            act_as(conn, user["id"])
            repo = ConnectionRepository(conn)
            if not repo.published_mentor(body.mentor_id):
                fail(404, "mentor_not_found", "Mentor profile not found.")
            existing = repo.latest_for_pair(user["id"], body.mentor_id, lock=True)
            if existing and existing["status"] in ("pending", "accepted"):
                return repo.by_id(existing["id"]), False
            if existing:
                # A declined request is replaced in place by the new pending one.
                if repo.reopen(
                    existing["id"],
                    user["id"],
                    body.message,
                    body.course,
                ):
                    return repo.by_id(existing["id"]), True
            connection_id = str(uuid4())
            made = repo.insert(
                connection_id,
                user["id"],
                body.mentor_id,
                body.message,
                body.course,
            )
            if not made:
                # A concurrent request won the unique live-pair race.
                live = repo.latest_for_pair(user["id"], body.mentor_id)
                if not live:
                    fail(
                        409,
                        "connection_conflict",
                        "The request could not be saved. Try again.",
                    )
                return repo.by_id(live["id"]), False
            return repo.by_id(connection_id), True

    def respond(self, user, connection_id, accept: bool):
        if user["role"] != "mentor":
            fail(404, "connection_not_found", "Connection not found.")
        status = "accepted" if accept else "declined"
        with self.db() as conn:
            act_as(conn, user["id"])
            repo = ConnectionRepository(conn)
            if not repo.by_id(connection_id):
                fail(404, "connection_not_found", "Connection not found.")
            if not repo.respond(connection_id, user["id"], status):
                fail(409, "not_pending", "This request was already answered.")
            return repo.by_id(connection_id)

    def remove(self, user, connection_id):
        with self.db() as conn:
            act_as(conn, user["id"])
            if not ConnectionRepository(conn).delete(connection_id, user["id"]):
                fail(404, "connection_not_found", "Connection not found.")
