"""FG5 and FG6: AI revision from the saved notes of a completed session."""

import hashlib
import os
import secrets

from psycopg.types.json import Jsonb

from mentora.ai import adapter as ai_adapter
from mentora.core.errors import fail
from mentora.features.learning.base import LearningBase
from mentora.features.learning.models import RevisionContent
from mentora.features.learning.repository import LearningRepository


class RevisionService(LearningBase):
    def generate(self, workspace_id, user, body, *, passcode=""):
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
            expected = os.getenv("MENTORA_AI_DEMO_PASSCODE", "")
            if expected and not secrets.compare_digest(
                passcode.encode(), expected.encode()
            ):
                fail(
                    403,
                    "demo_passcode_required",
                    "Enter the team passcode to generate revision.",
                )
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
