"""Thin HTTP boundary for booking: parse, authenticate, delegate to the service."""

from fastapi import APIRouter, Depends
from fastapi.responses import PlainTextResponse

from mentora.core.security import current_user
from mentora.features.booking.models import BookingInput, SlotInput
from mentora.features.booking.service import BookingService


def booking_router(service: BookingService) -> APIRouter:
    router = APIRouter(prefix="/api", tags=["Booking"])

    @router.get("/slots")
    def slots(user=Depends(current_user)):
        return service.list_slots(user)

    @router.post("/slots", status_code=201)
    def add_slot(body: SlotInput, user=Depends(current_user)):
        return service.publish_slot(user, body)

    @router.post("/slots/{slot_id}/hold")
    def hold(slot_id: str, user=Depends(current_user)):
        return service.hold_slot(user, slot_id)

    @router.post("/bookings", status_code=201)
    def confirm(body: BookingInput, user=Depends(current_user)):
        return service.confirm_booking(user, body)

    @router.get("/bookings")
    def bookings(user=Depends(current_user)):
        return service.list_bookings(user)

    @router.post("/bookings/{booking_id}/cancel")
    def cancel(booking_id: str, user=Depends(current_user)):
        return service.cancel_booking(user, booking_id)

    @router.get("/bookings/{booking_id}/calendar")
    def calendar(booking_id: str, user=Depends(current_user)):
        return PlainTextResponse(
            service.calendar_file(user, booking_id),
            media_type="text/calendar",
            headers={
                "Content-Disposition": 'attachment; filename="mentora-session.ics"'
            },
        )

    return router
