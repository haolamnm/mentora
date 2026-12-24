"""Service Layer for course-resource lifecycle and authorization."""

from contextlib import contextmanager
from uuid import UUID

import psycopg
from fastapi import HTTPException

from mentora.core.db import act_as
from mentora.core.errors import fail
from mentora.features.resources.models import CourseInput, ResourceMetadata
from mentora.features.resources.repository import ResourceRepository
from mentora.features.resources.storage import (
    ResourceRejected,
    ResourceStorage,
)


class ResourceService:
    def __init__(self, db, storage: ResourceStorage):
        self.db = db
        self.storage = storage

    @contextmanager
    def transaction(self, user):
        with self.db() as conn:
            act_as(conn, user["id"])
            yield conn

    @staticmethod
    def require_mentor(user) -> None:
        if user["role"] != "mentor":
            fail(403, "mentor_required", "Only mentors can manage course resources.")

    def upload(
        self,
        user,
        metadata: ResourceMetadata,
        filename: str,
        content: bytes,
        content_type: str,
    ):
        self.require_mentor(user)
        try:
            stored = self.storage.save(filename, content, content_type)
        except ResourceRejected as exc:
            fail(422, "invalid_resource", str(exc))

        try:
            with self.transaction(user) as conn:
                repo = ResourceRepository(conn)
                if not repo.published_profile(user["id"]):
                    fail(
                        409,
                        "profile_required",
                        "Publish your mentor profile before uploading.",
                    )
                if not repo.course_exists(metadata.course_code):
                    fail(422, "course_not_found", "Select a course from the catalogue.")
                return repo.insert(user["id"], metadata, stored)
        except (HTTPException, psycopg.Error):
            self.storage.delete(stored.key)
            raise

    def list(self, user, course_code: str):
        with self.transaction(user) as conn:
            rows = ResourceRepository(conn).list(
                user["id"],
                course_code.casefold(),
                user["role"] == "mentor",
                user["role"] == "admin",
            )
        return {"items": rows, "total": len(rows)}

    def download(self, user, resource_id: UUID):
        with self.transaction(user) as conn:
            resource = ResourceRepository(conn).active(resource_id)
        if not resource:
            fail(404, "resource_not_found", "Resource not found.")
        try:
            content = self.storage.read(resource["storage_key"])
        except LookupError:
            fail(404, "resource_not_found", "Resource not found.")
        return resource, content

    def remove(self, user, resource_id: UUID):
        self.require_mentor(user)
        with self.transaction(user) as conn:
            repo = ResourceRepository(conn)
            resource = repo.owned(resource_id, user["id"])
            if not resource:
                fail(404, "resource_not_found", "Resource not found.")
            if resource["status"] != "removed":
                repo.remove(resource_id, user["id"])
        # Also on a repeated request: the first one may have failed here (SCRUM-108).
        self.storage.delete(resource["storage_key"])
        return {"id": resource_id, "status": "removed"}

    def report(self, user, resource_id: UUID, reason: str):
        with self.transaction(user) as conn:
            repo = ResourceRepository(conn)
            if not repo.active(resource_id):
                fail(404, "resource_not_found", "Resource not found.")
            try:
                return repo.report(resource_id, user["id"], reason)
            except psycopg.errors.UniqueViolation:
                fail(409, "report_exists", "You have already reported this resource.")

    @staticmethod
    def require_admin(user) -> None:
        if user["role"] != "admin":
            fail(403, "admin_required", "Only administrators can manage resources.")

    def report_queue(self, user, status: str):
        self.require_admin(user)
        with self.transaction(user) as conn:
            rows = ResourceRepository(conn).reports(status)
        return {"items": rows, "total": len(rows)}

    def moderate(self, user, resource_id: UUID, report_id, action: str, reason: str):
        self.require_admin(user)
        with self.transaction(user) as conn:
            repo = ResourceRepository(conn)
            if action == "dismiss" and not report_id:
                fail(422, "report_required", "Dismissal requires a report.")
            if report_id and not repo.report_belongs(resource_id, report_id):
                fail(404, "report_not_found", "Report not found for this resource.")
            result = repo.moderate(resource_id, report_id, user["id"], action, reason)
            if not result:
                if action == "dismiss":
                    fail(409, "report_resolved", "This report is no longer open.")
                fail(404, "resource_not_found", "Resource not found.")
            if result.get("_removed"):
                fail(
                    409,
                    "resource_removed",
                    "Removed resources cannot be hidden or restored.",
                )
            storage_key = result.pop("_storage_key", None)
        if storage_key:
            self.storage.delete(storage_key)
        return result

    def courses(self, user):
        with self.transaction(user) as conn:
            rows = ResourceRepository(conn).courses()
        return {"items": rows, "total": len(rows)}

    def create_course(self, user, course: CourseInput):
        self.require_admin(user)
        with self.transaction(user) as conn:
            try:
                return ResourceRepository(conn).create_course(course)
            except psycopg.errors.UniqueViolation as exc:
                fail(409, "course_exists", "That course code or name already exists.")
                raise exc

    def update_course(self, user, code: str, course: CourseInput):
        self.require_admin(user)
        if course.code != code.casefold():
            fail(422, "course_code_immutable", "Course code cannot be changed.")
        with self.transaction(user) as conn:
            try:
                updated = ResourceRepository(conn).update_course(
                    code.casefold(), course
                )
            except psycopg.errors.UniqueViolation:
                fail(409, "course_exists", "That course name already exists.")
        if not updated:
            fail(404, "course_not_found", "Course not found.")
        return updated
