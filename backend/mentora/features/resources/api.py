"""Thin HTTP boundary for course resources."""

import re
from typing import Literal
from urllib.parse import quote
from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, Query, UploadFile
from fastapi.responses import Response

from mentora.core.security import current_user
from mentora.features.resources.models import (
    CourseInput,
    CourseList,
    CourseRecord,
    ModerationInput,
    ModerationResult,
    ReportInput,
    ReportQueue,
    ReportRecord,
    ResourceList,
    ResourceMetadata,
    ResourceRecord,
)
from mentora.features.resources.service import ResourceService


def _disposition(kind: str, name: str) -> str:
    """RFC 6266 header. Header values are Latin-1, so the real (client-supplied)
    name is percent-encoded and ``filename`` carries an ASCII fallback."""
    ascii_name = re.sub(r'[^ -~]|["\\\\]', "_", name)
    return f"{kind}; filename=\"{ascii_name}\"; filename*=UTF-8''{quote(name, safe='')}"


def resources_router(service: ResourceService) -> APIRouter:
    router = APIRouter(prefix="/api/resources", tags=["Resources"])

    @router.post("", response_model=ResourceRecord, status_code=201)
    def upload(
        course_code: str = Form(..., min_length=2, max_length=20),
        title: str = Form(..., min_length=1, max_length=200),
        topic: str = Form("", max_length=200),
        week: int | None = Form(None, ge=1, le=52),
        file: UploadFile = File(...),  # noqa: B008
        user=Depends(current_user),
    ):
        metadata = ResourceMetadata(
            course_code=course_code, title=title, topic=topic, week=week
        )
        return service.upload(
            user,
            metadata,
            file.filename or "",
            file.file.read(),
            file.content_type or "",
        )

    @router.get("", response_model=ResourceList)
    def list_resources(
        course_code: str = Query("", max_length=20),
        user=Depends(current_user),
    ):
        return service.list(user, course_code)

    @router.get("/{resource_id}/download")
    def download(
        resource_id: UUID,
        disposition: Literal["attachment", "inline"] = Query("attachment"),
        user=Depends(current_user),
    ):
        resource, content = service.download(user, resource_id)
        return Response(
            content,
            media_type=resource["content_type"],
            headers={
                "Content-Disposition": _disposition(disposition, resource["filename"]),
                "X-Content-Type-Options": "nosniff",
            },
        )

    @router.delete("/{resource_id}", status_code=204)
    def remove(resource_id: UUID, user=Depends(current_user)):
        service.remove(user, resource_id)
        return None

    @router.post("/{resource_id}/reports", response_model=ReportRecord, status_code=201)
    def report(resource_id: UUID, body: ReportInput, user=Depends(current_user)):
        return service.report(user, resource_id, body.reason)

    @router.get("/admin/reports", response_model=ReportQueue)
    def report_queue(
        status: str = Query("open", pattern="^(open|dismissed|actioned|)$"),
        user=Depends(current_user),
    ):
        return service.report_queue(user, status)

    @router.post("/{resource_id}/moderation", response_model=ModerationResult)
    def moderate(
        resource_id: UUID,
        body: ModerationInput,
        report_id: UUID | None = Query(None),
        user=Depends(current_user),
    ):
        return service.moderate(user, resource_id, report_id, body.action, body.reason)

    @router.get("/catalogue", response_model=CourseList)
    def courses(user=Depends(current_user)):
        return service.courses(user)

    @router.post("/catalogue", response_model=CourseRecord, status_code=201)
    def create_course(body: CourseInput, user=Depends(current_user)):
        return service.create_course(user, body)

    @router.put("/catalogue/{code}", response_model=CourseRecord)
    def update_course(code: str, body: CourseInput, user=Depends(current_user)):
        return service.update_course(user, code, body)

    return router
