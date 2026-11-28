"""Thin HTTP boundary for mentor connections (specs/008-mentor-connections)."""

from fastapi import APIRouter, Depends, Response

from mentora.core.security import current_user
from mentora.features.connections.models import ConnectionInput, ConnectionRecord
from mentora.features.connections.service import ConnectionService


def connections_router(service: ConnectionService) -> APIRouter:
    router = APIRouter(prefix="/api", tags=["Connections"])

    @router.get("/connections", response_model=list[ConnectionRecord])
    def list_connections(user=Depends(current_user)):
        return service.list(user)

    @router.post("/connections", response_model=ConnectionRecord)
    def create_connection(
        body: ConnectionInput, response: Response, user=Depends(current_user)
    ):
        record, created = service.request(user, body)
        response.status_code = 201 if created else 200
        return record

    @router.post("/connections/{connection_id}/accept", response_model=ConnectionRecord)
    def accept(connection_id: str, user=Depends(current_user)):
        return service.respond(user, connection_id, accept=True)

    @router.post(
        "/connections/{connection_id}/decline", response_model=ConnectionRecord
    )
    def decline(connection_id: str, user=Depends(current_user)):
        return service.respond(user, connection_id, accept=False)

    @router.delete("/connections/{connection_id}", status_code=204)
    def remove(connection_id: str, user=Depends(current_user)):
        service.remove(user, connection_id)
        return Response(status_code=204)

    return router
