"""Thin HTTP boundary for study progress."""

from fastapi import APIRouter, Depends

from mentora.core.security import current_user
from mentora.features.progress.models import ProgressSummary
from mentora.features.progress.service import ProgressService


def progress_router(service: ProgressService) -> APIRouter:
    router = APIRouter(prefix="/api", tags=["Progress"])

    @router.get("/progress", response_model=ProgressSummary)
    def progress(user=Depends(current_user)):
        return service.summary(user)

    return router
