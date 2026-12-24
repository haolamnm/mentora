"""Thin HTTP boundary for administrator credential and account decisions.

The session role is the only source of authority; no request field can grant it.
"""

from uuid import UUID

from fastapi import APIRouter, Depends, Query

from mentora.core.security import current_user
from mentora.features.admin.models import (
    AccountActionInput,
    Accounts,
    AccountStatus,
    Decision,
    DecisionInput,
    Queue,
)
from mentora.features.admin.service import AdminService


def admin_router(service: AdminService) -> APIRouter:
    router = APIRouter(prefix="/api/admin", tags=["Administration"])

    @router.get("/credentials", response_model=Queue)
    def queue(
        status: str = Query("pending", pattern="^(pending|approved|rejected|)$"),
        user=Depends(current_user),
    ):
        return service.queue(user, status)

    @router.post("/credentials/{credential_id}/decision", response_model=Decision)
    def decide(credential_id: UUID, body: DecisionInput, user=Depends(current_user)):
        return service.decide(user, credential_id, body.outcome, body.reason)

    @router.get("/accounts", response_model=Accounts)
    def accounts(
        q: str = Query("", max_length=100),
        status: str = Query("", pattern="^(active|suspended|)$"),
        user=Depends(current_user),
    ):
        return service.accounts(user, q.strip(), status)

    @router.post("/accounts/{account_id}/status", response_model=AccountStatus)
    def set_account_status(
        account_id: str, body: AccountActionInput, user=Depends(current_user)
    ):
        return service.set_account_status(user, account_id, body.action, body.reason)

    return router
