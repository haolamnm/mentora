"""Service Layer for mentor connections: authorization, RLS, and transactions."""

from uuid import UUID

import psycopg

from mentora.core.db import act_as
from mentora.core.errors import fail
from mentora.features.connections.models import ConnectionInput, UnreadCount
from mentora.features.connections.repository import ConnectionRepository


def _to_record(row: dict) -> dict:
    return {
        "id": row["id"],
        "learner": {
            "id": row["learner_id"],
            "name": row["learner_name"],
            "avatar_url": None,
        },
        "mentor": {
            "id": row["mentor_id"],
            "name": row["mentor_name"],
            "avatar_url": None,
        },
        "status": row["status"],
        "message": row["message"],
        "course": row["course"],
        "created_at": row["created_at"],
        "responded_at": row["responded_at"],
    }


def _parse_uuid(connection_id: str) -> str:
    try:
        return str(UUID(connection_id))
    except ValueError:
        fail(404, "connection_not_found", "Connection not found.")


class ConnectionService:
    def __init__(self, db):
        self.db = db

    def list_connections(self, user) -> list[dict]:
        with self.db() as conn:
            act_as(conn, user["id"])
            repo = ConnectionRepository(conn)
            if user["role"] == "learner":
                rows = repo.list_for_learner(user["id"])
            elif user["role"] == "mentor":
                rows = repo.list_for_mentor(user["id"])
                repo.mark_viewed(user["id"])
            else:
                return []
            return [_to_record(row) for row in rows]

    def unread_count(self, user) -> UnreadCount:
        if user["role"] != "mentor":
            return UnreadCount(unread=0)
        with self.db() as conn:
            act_as(conn, user["id"])
            repo = ConnectionRepository(conn)
            return UnreadCount(unread=repo.count_unread(user["id"]))

    def request_connection(self, user, body: ConnectionInput) -> tuple[dict, bool]:
        if user["role"] != "learner":
            fail(403, "learners_only", "Only learners can ask mentors to connect.")
        with self.db() as conn:
            act_as(conn, user["id"])
            repo = ConnectionRepository(conn)
            if body.mentor_id == user["id"] or not repo.published_mentor(
                body.mentor_id
            ):
                fail(404, "mentor_not_found", "Mentor not found.")
            repo.lock_pair(user["id"], body.mentor_id)
            if existing := repo.live_pair(user["id"], body.mentor_id):
                return _to_record(existing), False
            repo.delete_declined_pair(user["id"], body.mentor_id)
            try:
                with conn.transaction():
                    new_id = repo.insert(
                        user["id"], body.mentor_id, body.message, body.course
                    )
            except psycopg.errors.UniqueViolation:
                if existing := repo.live_pair(user["id"], body.mentor_id):
                    return _to_record(existing), False
                repo.delete_declined_pair(user["id"], body.mentor_id)
                new_id = repo.insert(
                    user["id"], body.mentor_id, body.message, body.course
                )
            return _to_record(repo.get(new_id)), True

    def respond_connection(self, user, connection_id: str, accept: bool) -> dict:
        cid = _parse_uuid(connection_id)
        with self.db() as conn:
            repo = ConnectionRepository(conn)
            row = repo.lock(cid)
            if not row or row["mentor_id"] != user["id"]:
                fail(404, "connection_not_found", "Connection not found.")
            if row["status"] != "pending":
                fail(
                    409,
                    "not_pending",
                    "This connection request has already been answered.",
                )
            act_as(conn, user["id"])
            repo.respond(cid, "accepted" if accept else "declined")
            return _to_record(repo.get(cid))

    def delete_connection(self, user, connection_id: str) -> None:
        cid = _parse_uuid(connection_id)
        with self.db() as conn:
            repo = ConnectionRepository(conn)
            row = repo.lock(cid)
            if not row:
                fail(404, "connection_not_found", "Connection not found.")
            allowed = (
                row["learner_id"] == user["id"]
                and row["status"] in ("pending", "accepted")
            ) or (row["mentor_id"] == user["id"] and row["status"] == "accepted")
            if not allowed:
                fail(404, "connection_not_found", "Connection not found.")
            act_as(conn, user["id"])
            repo.delete(cid)
