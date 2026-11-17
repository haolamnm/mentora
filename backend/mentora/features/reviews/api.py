"""Thin HTTP boundary for reviews and reputation."""

from fastapi import APIRouter, Depends

from mentora.core.security import current_user
from mentora.features.reviews.models import (
    EligibleReview,
    Reputation,
    ReviewInput,
    ReviewRecord,
)
from mentora.features.reviews.service import ReviewService


def reviews_router(service: ReviewService) -> APIRouter:
    router = APIRouter(prefix="/api", tags=["Reviews"])

    @router.post(
        "/bookings/{booking_id}/reviews", response_model=ReviewRecord, status_code=201
    )
    def create_review(booking_id: str, body: ReviewInput, user=Depends(current_user)):
        return service.create(user, booking_id, body)

    @router.get("/reviews/eligible", response_model=list[EligibleReview])
    def eligible(user=Depends(current_user)):
        return service.eligible(user)

    @router.get("/mentors/{mentor_id}/reputation", response_model=Reputation)
    def reputation(mentor_id: str, user=Depends(current_user)):
        return service.reputation(user, mentor_id)

    return router
