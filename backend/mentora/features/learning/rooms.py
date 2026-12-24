"""FG4 and the FG5 brief: study rooms, saved versions, consent and the end of a session."""

from mentora.core.errors import fail
from mentora.features.learning.base import LearningBase
from mentora.features.learning.repository import LearningRepository


class RoomService(LearningBase):
    def open_booking(self, booking_id, user):
        with self.transaction(user) as conn:
            booking = conn.execute(
                """SELECT * FROM bookings WHERE id=%s
                AND (learner_id=%s OR mentor_id=%s) FOR UPDATE""",
                (booking_id, user["id"], user["id"]),
            ).fetchone()
            if not booking:
                fail(404, "booking_not_found", "Booking not found.")
            if booking["status"] != "confirmed":
                fail(
                    409,
                    "booking_cancelled",
                    "A cancelled booking cannot open a workspace.",
                )
            return LearningRepository(conn).ensure_workspace(booking_id)

    def save_brief(self, booking_id, user, body):
        """Learner-owned pre-session brief; stored without any AI call so it never blocks booking."""
        with self.transaction(user) as conn:
            repo = LearningRepository(conn)
            booking = repo.booking(booking_id, user["id"], lock=True)
            if not booking:
                fail(404, "booking_not_found", "Booking not found.")
            if booking["learner_id"] != user["id"]:
                fail(403, "learner_required", "Only the learner can edit the brief.")
            if booking["status"] != "confirmed":
                fail(
                    409, "booking_cancelled", "A cancelled booking cannot take a brief."
                )
            if repo.workspace_completed(booking_id):
                fail(
                    409,
                    "workspace_completed",
                    "Completed sessions cannot update the pre-session brief.",
                )
            return repo.save_brief(booking_id, user["id"], body)

    def read_brief(self, booking_id, user):
        with self.transaction(user) as conn:
            repo = LearningRepository(conn)
            if not repo.booking(booking_id, user["id"]):
                fail(404, "booking_not_found", "Booking not found.")
            brief = repo.brief(booking_id)
            if not brief:
                fail(404, "brief_not_found", "No pre-session brief yet.")
            return brief

    @staticmethod
    def snapshot(repo, workspace):
        saved = repo.latest(workspace["id"], workspace["current_version"])
        return {
            **workspace,
            "notes": saved["notes"] if saved else "",
            "whiteboard": (
                saved["whiteboard"]
                if saved
                else {"version": 2, "background": "dots", "elements": []}
            ),
            "consents": repo.consents(workspace),
            "revisions": repo.assets(workspace["id"]),
            "synchronization": "versioned snapshots; refresh to receive saved changes",
        }

    def read(self, workspace_id, user):
        with self.transaction(user) as conn:
            repo = LearningRepository(conn)
            # A coherent snapshot also serializes against note saves and cancellation.
            workspace = self.authorized(repo, workspace_id, user["id"], lock=True)
            return self.snapshot(repo, workspace)

    def history(self, workspace_id, user):
        """Saved versions from newest to oldest, without note bodies."""
        with self.transaction(user) as conn:
            repo = LearningRepository(conn)
            workspace = self.authorized(repo, workspace_id, user["id"])
            current = workspace["current_version"]
            rows = repo.versions(workspace_id)
        items = [{**row, "is_current": row["version"] == current} for row in rows]
        return {"items": items, "current_version": current, "total": len(items)}

    def sync(self, workspace_id, user, since_version):
        """Answer 'did anything change?' without shipping notes or whiteboard."""
        with self.transaction(user) as conn:
            workspace = self.authorized(
                LearningRepository(conn), workspace_id, user["id"]
            )
        current = workspace["current_version"]
        return {
            "since_version": since_version,
            "current_version": current,
            "changed": current != since_version,
            # Completion does not create a version, so it is reported separately.
            "completed_at": workspace["completed_at"],
        }

    def save(self, workspace_id, user, body):
        with self.transaction(user) as conn:
            repo = LearningRepository(conn)
            workspace = self.authorized(repo, workspace_id, user["id"], lock=True)
            if workspace["completed_at"]:
                fail(409, "workspace_completed", "Completed notes are read-only.")
            if workspace["current_version"] != body.expected_version:
                fail(
                    409,
                    "stale_notes",
                    "Notes changed. Refresh and reconcile your draft before saving.",
                )
            version = workspace["current_version"] + 1
            repo.save_version(
                workspace_id,
                version,
                user["id"],
                body.notes,
                body.whiteboard.model_dump(),
            )
            workspace["current_version"] = version
            return self.snapshot(repo, workspace)

    def consent(self, workspace_id, user, allowed):
        with self.transaction(user) as conn:
            repo = LearningRepository(conn)
            workspace = self.authorized(repo, workspace_id, user["id"], lock=True)
            repo.consent(workspace_id, user["id"], allowed)
            return {
                "consents": repo.consents(workspace),
                "all_consented": all(repo.consents(workspace).values()),
            }

    def complete(self, workspace_id, user):
        with self.transaction(user) as conn:
            repo = LearningRepository(conn)
            workspace = self.authorized(repo, workspace_id, user["id"], lock=True)
            if workspace["current_version"] == 0:
                fail(
                    409,
                    "notes_required",
                    "Save a workspace snapshot before completing the session.",
                )
            conn.execute(
                "UPDATE workspaces SET completed_at=coalesce(completed_at,now()) WHERE id=%s",
                (workspace_id,),
            )
            return self.snapshot(repo, self.authorized(repo, workspace_id, user["id"]))
