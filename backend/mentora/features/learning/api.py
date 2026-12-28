"""Thin HTTP boundary. Teammates can consume the generated /openapi.json contract."""

from fastapi import APIRouter, Depends, Header, Query

from mentora.core.security import current_user
from mentora.features.learning.models import (
    BriefInput,
    BriefRecord,
    ConsentInput,
    ConsentResult,
    CredentialInput,
    CredentialList,
    CredentialRecord,
    IntakeInput,
    IntakeReply,
    MentorProfile,
    MentorResults,
    NotesInput,
    PublicMentorProfile,
    RevisionInput,
    SavedProfile,
    SavedRevision,
    WorkspaceHistory,
    WorkspaceRecord,
    WorkspaceSnapshot,
    WorkspaceSync,
)
from mentora.features.learning.service import LearningService


def learning_router(service: LearningService) -> APIRouter:
    router = APIRouter(prefix="/api", tags=["Learning core"])

    @router.post("/intake/chat", response_model=IntakeReply)
    def intake(
        body: IntakeInput,
        user=Depends(current_user),
        x_demo_passcode: str = Header(default=""),
    ):
        return service.intake(user, body, passcode=x_demo_passcode)

    @router.get("/mentors", response_model=MentorResults)
    def discover(
        course: str = Query("", max_length=100),
        subject: str = Query("", max_length=100),
        level: str = Query("", max_length=80),
        goal: str = Query("", max_length=500),
        limit: int = Query(20, ge=1, le=50),
        offset: int = Query(0, ge=0, le=10000),
        user=Depends(current_user),
    ):
        return service.discover(user, course, subject, level, goal, limit, offset)

    @router.put("/mentors/me/profile", response_model=SavedProfile)
    def profile(body: MentorProfile, user=Depends(current_user)):
        return service.profile(user, body)

    @router.get("/mentors/me/profile", response_model=SavedProfile)
    def own_profile(user=Depends(current_user)):
        return service.my_profile(user)

    @router.post(
        "/mentors/me/credentials", response_model=CredentialRecord, status_code=201
    )
    def submit_credential(body: CredentialInput, user=Depends(current_user)):
        return service.submit_credential(user, body)

    @router.get("/mentors/me/credentials", response_model=CredentialList)
    def own_credentials(user=Depends(current_user)):
        return service.my_credentials(user)

    @router.get("/mentors/{mentor_id}", response_model=PublicMentorProfile)
    def public_profile(mentor_id: str, user=Depends(current_user)):
        return service.public_profile(mentor_id, user)

    @router.post("/bookings/{booking_id}/workspace", response_model=WorkspaceRecord)
    def open_workspace(booking_id: str, user=Depends(current_user)):
        return service.open_booking(booking_id, user)

    @router.put("/bookings/{booking_id}/brief", response_model=BriefRecord)
    def save_brief(booking_id: str, body: BriefInput, user=Depends(current_user)):
        return service.save_brief(booking_id, user, body)

    @router.get("/bookings/{booking_id}/brief", response_model=BriefRecord)
    def read_brief(booking_id: str, user=Depends(current_user)):
        return service.read_brief(booking_id, user)

    @router.get("/workspaces/{workspace_id}", response_model=WorkspaceSnapshot)
    def read_workspace(workspace_id: str, user=Depends(current_user)):
        return service.read(workspace_id, user)

    @router.get("/workspaces/{workspace_id}/versions", response_model=WorkspaceHistory)
    def workspace_history(workspace_id: str, user=Depends(current_user)):
        return service.history(workspace_id, user)

    @router.get("/workspaces/{workspace_id}/sync", response_model=WorkspaceSync)
    def workspace_sync(
        workspace_id: str,
        since_version: int = Query(0, ge=0, le=100000),
        user=Depends(current_user),
    ):
        return service.sync(workspace_id, user, since_version)

    @router.put("/workspaces/{workspace_id}/notes", response_model=WorkspaceSnapshot)
    def save_notes(workspace_id: str, body: NotesInput, user=Depends(current_user)):
        return service.save(workspace_id, user, body)

    @router.put("/workspaces/{workspace_id}/ai-consent", response_model=ConsentResult)
    def consent(workspace_id: str, body: ConsentInput, user=Depends(current_user)):
        return service.consent(workspace_id, user, body.allowed)

    @router.post(
        "/workspaces/{workspace_id}/complete", response_model=WorkspaceSnapshot
    )
    def complete(workspace_id: str, user=Depends(current_user)):
        return service.complete(workspace_id, user)

    @router.post("/workspaces/{workspace_id}/revisions", response_model=SavedRevision)
    def revision(
        workspace_id: str,
        body: RevisionInput,
        x_demo_passcode: str = Header(default=""),
        user=Depends(current_user),
    ):
        return service.generate(workspace_id, user, body, passcode=x_demo_passcode)

    return router
