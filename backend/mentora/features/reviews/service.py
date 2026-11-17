"""Eligible reviews and reputation aggregates (local-only S4-35 unblock)."""

from uuid import uuid4

from mentora.core.db import act_as
from mentora.core.errors import fail
from mentora.features.reviews.repository import ReviewRepository


class ReviewService:
    def __init__(self, db):
        self.db = db

    def create(self, user, booking_id, body):
        if user["role"] != "learner":
            fail(403, "learner_required", "Only learners can review a session.")
        with self.db() as conn:
            act_as(conn, user["id"])
            repo = ReviewRepository(conn)
            booking = repo.booking_for_review(booking_id)
            if not booking or booking["learner_id"] != user["id"]:
                fail(404, "booking_not_found", "Booking not found.")
            if booking["status"] != "confirmed":
                fail(
                    409, "session_cancelled", "A cancelled session cannot be reviewed."
                )
            if not booking["completed_at"]:
                fail(
                    409,
                    "session_not_completed",
                    "Complete the study session before leaving a review.",
                )
            if repo.existing(booking_id):
                fail(409, "review_exists", "This session already has a review.")
            return dict(repo.insert(str(uuid4()), booking, body))

    def eligible(self, user):
        if user["role"] != "learner":
            fail(403, "learner_required", "Only learners can review a session.")
        with self.db() as conn:
            act_as(conn, user["id"])
            return ReviewRepository(conn).eligible(user["id"])

    def reputation(self, user, mentor_id):
        with self.db() as conn:
            act_as(conn, user["id"])
            return {
                "mentor_id": mentor_id,
                **ReviewRepository(conn).reputation(mentor_id),
            }
