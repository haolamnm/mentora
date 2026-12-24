"""Service Layer: authorization, lifecycle, transactions and provider orchestration."""

import hashlib
from contextlib import contextmanager

from psycopg.types.json import Jsonb

from mentora.ai import adapter as ai_adapter
from mentora.core.db import act_as
from mentora.core.errors import fail
from mentora.features.learning.matching import StoredProfileStrategy
from mentora.features.learning.models import RevisionContent
from mentora.features.learning.repository import LearningRepository


class LearningService:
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

    def discover(self, user, course, subject, level, goal, limit, offset):
        with self.transaction(user) as conn:
            repo = LearningRepository(conn)
            rows = repo.mentors(course.casefold(), subject.casefold(), level)
            ranked = [self.strategy.rank(row, course, goal) for row in rows]
            ranked.sort(key=lambda row: (-row["match"]["score"], row["user_id"]))
            page = [row["user_id"] for row in ranked[offset : offset + limit]]
            cards = repo.mentor_cards(page)
        return {
            "items": [
                self.strategy.rank(cards[mentor_id], course, goal)
                for mentor_id in page
                if mentor_id in cards
            ],
            "total": len(ranked),
            "limit": limit,
            "offset": offset,
            "strategy": self.strategy.name,
        }

    def profile(self, user, body):
        if user["role"] != "mentor":
            fail(403, "mentor_required", "Only mentors can publish a teaching profile.")
        with self.transaction(user) as conn:
            repo = LearningRepository(conn)
            saved = repo.save_profile(user["id"], body)
            return {**saved, "credential_status": repo.credential_status(user["id"])}

    def my_profile(self, user):
        """Owner read: unpublished fields included, because this is the editor."""
        if user["role"] != "mentor":
            fail(403, "mentor_required", "Only mentors have a teaching profile.")
        with self.transaction(user) as conn:
            repo = LearningRepository(conn)
            saved = repo.owner_profile(user["id"]) or {
                "user_id": user["id"],
                "bio": "",
                "courses": [],
                "subjects": [],
                "school_level": "",
                "published": False,
                "teaching_scope": [],
                "out_of_scope": [],
                "headline": "",
                "experience": "",
                "languages": [],
            }
            return {**saved, "credential_status": repo.credential_status(user["id"])}

    def submit_credential(self, user, body):
        """A mentor submits evidence; the decision stays with an administrator."""
        if user["role"] != "mentor":
            fail(403, "mentor_required", "Only mentors can submit credentials.")
        with self.transaction(user) as conn:
            saved = LearningRepository(conn).submit_credential(user["id"], body)
        if not saved:
            fail(
                409,
                "credential_pending",
                "That credential type is already awaiting review.",
            )
        return saved

    def my_credentials(self, user):
        if user["role"] != "mentor":
            fail(403, "mentor_required", "Only mentors have submitted credentials.")
        with self.transaction(user) as conn:
            repo = LearningRepository(conn)
            items = repo.credentials(user["id"])
            status = repo.credential_status(user["id"])
        return {"items": items, "credential_status": status}

    def public_profile(self, mentor_id, user):
        """Public-safe read: published only, and only the declared public fields."""
        with self.transaction(user) as conn:
            profile = LearningRepository(conn).public_profile(mentor_id)
        if not profile:
            fail(404, "mentor_not_found", "Mentor profile not found.")
        # A profile read has no search query; ranking still supplies the neutral
        # match envelope and the strategy's real maximum points.
        return self.strategy.rank(profile, "", "")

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

    def generate(self, workspace_id, user, body):
        request_id = body.request_id
        with self.transaction(user) as conn:
            repo = LearningRepository(conn)
            workspace = self.authorized(repo, workspace_id, user["id"], lock=True)
            if not workspace["completed_at"]:
                fail(
                    409,
                    "complete_first",
                    "Complete the session before generating revision assets.",
                )
            if not all(repo.consents(workspace).values()):
                fail(
                    403,
                    "consent_required",
                    "Both participants must consent before notes are sent to AI.",
                )
            if workspace["current_version"] != body.source_version:
                fail(409, "stale_source", "Select the current saved note version.")
            prior = conn.execute(
                "SELECT * FROM revision_requests WHERE id=%s", (request_id,)
            ).fetchone()
            if prior:
                if (
                    prior["workspace_id"] != workspace_id
                    or prior["requested_by"] != user["id"]
                    or prior["source_version"] != body.source_version
                ):
                    fail(
                        409,
                        "request_key_conflict",
                        "Use a new request ID for different input.",
                    )
                if prior["status"] == "succeeded":
                    return next(
                        a
                        for a in repo.assets(workspace_id)
                        if a["request_id"] == request_id
                    )
                fail(
                    409,
                    "request_already_attempted",
                    "This request was already attempted. Refresh; use a new request ID to retry.",
                )
            source = repo.latest(workspace_id, body.source_version)
            try:
                ai_adapter.check_source(source["notes"])
                provider = self.provider_factory()
            except ai_adapter.ProviderError as ex:
                fail(
                    ex.status,
                    ex.code,
                    "Revision is unavailable. Saved notes and completion are unchanged.",
                )
            # Recover an abandoned request after a worker exit. Configured provider socket timeout is at most 45s.
            conn.execute(
                "UPDATE revision_requests SET status='failed',error_code='abandoned',updated_at=now() WHERE workspace_id=%s AND status='pending' AND created_at<now()-interval '60 seconds'",
                (workspace_id,),
            )
            if conn.execute(
                "SELECT 1 FROM revision_requests WHERE workspace_id=%s AND status='pending'",
                (workspace_id,),
            ).fetchone():
                fail(
                    409,
                    "generation_in_progress",
                    "Revision generation is already running for this workspace.",
                )
            count = conn.execute(
                "SELECT count(*) AS n FROM revision_requests WHERE workspace_id=%s AND created_at>now()-interval '60 seconds'",
                (workspace_id,),
            ).fetchone()["n"]
            if count >= 3:
                fail(
                    429,
                    "revision_rate_limit",
                    "Wait a minute before requesting more revision attempts.",
                )
            epoch = repo.consent_epoch(workspace_id)
            conn.execute(
                """INSERT INTO revision_requests(id,workspace_id,requested_by,source_version,status)
                VALUES (%s,%s,%s,%s,'pending')""",
                (request_id, workspace_id, user["id"], body.source_version),
            )
        # No open DB transaction while waiting on a provider. Only selected saved notes leave the server.
        try:
            content = RevisionContent.model_validate(provider.generate(source["notes"]))
        except Exception as ex:
            error = (
                ex
                if isinstance(ex, ai_adapter.ProviderError)
                else ai_adapter.ProviderError("invalid_provider_output", 502)
            )
            with self.transaction(user) as conn:
                conn.execute(
                    "UPDATE revision_requests SET status='failed',error_code=%s,updated_at=now() WHERE id=%s AND status='pending'",
                    (error.code, request_id),
                )
            fail(
                error.status,
                error.code,
                "Generation failed. Your saved notes and completed session are safe; you can retry.",
            )
        # Recheck cancellation, version, consent and consent changes after the network call.
        rejected = None
        with self.transaction(user) as conn:
            repo = LearningRepository(conn)
            workspace = repo.workspace(workspace_id, user["id"], lock=True)
            job = conn.execute(
                "SELECT status FROM revision_requests WHERE id=%s FOR UPDATE",
                (request_id,),
            ).fetchone()
            if (
                not workspace
                or workspace["booking_status"] != "confirmed"
                or workspace["current_version"] != body.source_version
                or not all(repo.consents(workspace).values())
                or repo.consent_epoch(workspace_id) != epoch
                or job["status"] != "pending"
            ):
                conn.execute(
                    "UPDATE revision_requests SET status='failed',error_code='source_or_consent_changed',updated_at=now() WHERE id=%s",
                    (request_id,),
                )
                rejected = True
            else:
                conn.execute(
                    """INSERT INTO revision_assets(request_id,workspace_id,source_version,source_sha256,provider,model,prompt_version,content)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s)""",
                    (
                        request_id,
                        workspace_id,
                        body.source_version,
                        hashlib.sha256(source["notes"].encode()).hexdigest(),
                        provider.name,
                        provider.model,
                        ai_adapter.PROMPT_VERSION,
                        Jsonb(content.model_dump()),
                    ),
                )
                conn.execute(
                    "UPDATE revision_requests SET status='succeeded',updated_at=now() WHERE id=%s",
                    (request_id,),
                )
                result = next(
                    a
                    for a in repo.assets(workspace_id)
                    if a["request_id"] == request_id
                )
        if rejected:
            fail(
                409,
                "source_or_consent_changed",
                "Source or consent changed during generation. Output was discarded.",
            )
        return result
