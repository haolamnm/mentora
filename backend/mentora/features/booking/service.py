"""Service Layer: one public method per booking use-case step (UC-03).

Owns authorization, lock order and transactions. Lock order is always
slot, then booking, in both confirmation and cancellation.
"""

from datetime import datetime, timedelta, timezone
from uuid import uuid4

import psycopg
from fastapi import HTTPException

from mentora.core.db import act_as
from mentora.core.security import require_role
from mentora.features.booking.repository import BookingRepository
from mentora.features.connections.repository import ConnectionRepository
from mentora.features.learning.repository import LearningRepository


def _ics_time(value):
    return value.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


class BookingService:
    def __init__(self, db):
        self.db = db

    def list_slots(self, user):
        with self.db() as conn:
            return BookingRepository(conn).slots_for(user["id"], user["role"])

    def publish_slot(self, user, body):
        require_role(user, "mentor")
        slot_id = str(uuid4())
        try:
            with self.db() as conn:
                BookingRepository(conn).add_slot(
                    slot_id,
                    user["id"],
                    body.starts_at,
                    body.starts_at + timedelta(minutes=body.duration_minutes),
                )
        except psycopg.errors.ExclusionViolation:
            raise HTTPException(
                409, "This time overlaps your existing availability."
            ) from None
        return {"id": slot_id}

    @staticmethod
    def _refuse_overlap(repo, learner_id, slot):
        if repo.learner_is_busy(learner_id, slot["starts_at"], slot["ends_at"]):
            raise HTTPException(
                409, "You already have a session at this time. Choose another time."
            )

    def hold_slot(self, user, slot_id):
        require_role(user, "learner")
        with self.db() as conn:
            repo = BookingRepository(conn)
            slot = repo.lock_slot(slot_id)
            if (
                not slot
                or slot["starts_at"] <= slot["db_now"]
                or not ConnectionRepository(conn).is_accepted(
                    user["id"], slot["mentor_id"]
                )
            ):
                raise HTTPException(404, "This slot is unavailable.")
            if repo.is_booked(slot_id):
                raise HTTPException(
                    409, "This slot was just booked. Choose another time."
                )
            if (
                slot["held_until"]
                and slot["held_until"] > slot["db_now"]
                and slot["held_by"] != user["id"]
            ):
                raise HTTPException(
                    409, "Another learner is holding this slot. Choose another time."
                )
            self._refuse_overlap(repo, user["id"], slot)
            # A hold is private to its learner and expires using database time.
            return {"slot_id": slot_id, **repo.hold(slot_id, user["id"])}

    def confirm_booking(self, user, body):
        require_role(user, "learner")
        with self.db() as conn:
            repo = BookingRepository(conn)
            slot = repo.lock_slot(body.slot_id)
            if not slot or not ConnectionRepository(conn).is_accepted(
                user["id"], slot["mentor_id"]
            ):
                raise HTTPException(404, "Slot not found.")
            if (
                slot["starts_at"] <= slot["db_now"]
                or slot["held_by"] != user["id"]
                or not slot["held_until"]
                or slot["held_until"] <= slot["db_now"]
            ):
                raise HTTPException(
                    409, "Your hold expired or is not yours. Select the slot again."
                )
            if repo.is_booked(body.slot_id):
                raise HTTPException(409, "This slot was just booked.")
            repo.lock_learner(user["id"])
            self._refuse_overlap(repo, user["id"], slot)
            booking_id = str(uuid4())
            act_as(conn, user["id"])
            repo.insert_booking(
                booking_id,
                body.slot_id,
                user["id"],
                slot["mentor_id"],
                body.topic,
                body.notes,
            )
            conn.execute("RESET ROLE")
            repo.release_hold(body.slot_id)
            # Same transaction: a confirmed booking always has exactly one workspace.
            workspace = LearningRepository(conn).ensure_workspace(booking_id)
            return {
                "id": booking_id,
                "status": "confirmed",
                "workspace_id": workspace["id"],
            }

    def list_bookings(self, user):
        with self.db() as conn:
            act_as(conn, user["id"])
            return BookingRepository(conn).visible_bookings()

    def cancel_booking(self, user, booking_id):
        require_role(user, "learner")
        with self.db() as conn:
            act_as(conn, user["id"])
            item = BookingRepository(conn).booking(booking_id)
        if not item or item["learner_id"] != user["id"]:
            raise HTTPException(404, "Booking not found.")
        with self.db() as conn:
            repo = BookingRepository(conn)
            slot = repo.lock_slot(item["slot_id"])
            if slot["starts_at"] <= slot["db_now"]:
                raise HTTPException(409, "Past sessions cannot be cancelled.")
            repo.lock_booking(booking_id)
            if repo.workspace_completed(booking_id):
                raise HTTPException(409, "Completed sessions cannot be cancelled.")
            act_as(conn, user["id"])
            repo.cancel(booking_id, user["id"])
        return {"id": booking_id, "status": "cancelled"}

    def calendar_file(self, user, booking_id):
        with self.db() as conn:
            act_as(conn, user["id"])
            item = BookingRepository(conn).confirmed_schedule(booking_id)
        if not item:
            raise HTTPException(404, "Confirmed booking not found.")
        return "\r\n".join(
            [
                "BEGIN:VCALENDAR",
                "VERSION:2.0",
                "PRODID:-//Mentora//PA3//EN",
                "BEGIN:VEVENT",
                f"UID:{item['id']}@mentora.local",
                f"DTSTAMP:{_ics_time(datetime.now(timezone.utc))}",
                f"DTSTART:{_ics_time(item['starts_at'])}",
                f"DTEND:{_ics_time(item['ends_at'])}",
                "SUMMARY:Mentora peer mentoring session",
                "END:VEVENT",
                "END:VCALENDAR",
                "",
            ]
        )
