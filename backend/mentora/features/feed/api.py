"""Thin HTTP boundary for the study feed: parse, authenticate, delegate."""

from datetime import datetime

from fastapi import APIRouter, Depends, Query

from mentora.core.security import current_user
from mentora.features.feed.models import (
    FeedPage,
    HelpfulInput,
    HelpfulState,
    PostInput,
    PostRecord,
    Removed,
    ReplyInput,
    ReplyRecord,
)
from mentora.features.feed.service import FeedService


def feed_router(service: FeedService) -> APIRouter:
    router = APIRouter(prefix="/api", tags=["Feed"])

    @router.get("/feed", response_model=FeedPage)
    def list_feed(
        before: datetime | None = None,
        limit: int = Query(20, ge=1, le=50),
        author: str = Query("", max_length=128),
        user=Depends(current_user),
    ):
        return service.list_feed(user, before, limit, author)

    @router.post("/posts", response_model=PostRecord, status_code=201)
    def create_post(body: PostInput, user=Depends(current_user)):
        return service.create_post(user, body)

    @router.delete("/posts/{post_id}", response_model=Removed)
    def delete_post(post_id: str, user=Depends(current_user)):
        return service.delete_post(user, post_id)

    @router.put("/posts/{post_id}/helpful", response_model=HelpfulState)
    def set_helpful(post_id: str, body: HelpfulInput, user=Depends(current_user)):
        return service.set_helpful(user, post_id, body)

    @router.get("/posts/{post_id}/replies", response_model=list[ReplyRecord])
    def list_replies(post_id: str, user=Depends(current_user)):
        return service.list_replies(user, post_id)

    @router.post(
        "/posts/{post_id}/replies",
        response_model=list[ReplyRecord],
        status_code=201,
    )
    def add_reply(post_id: str, body: ReplyInput, user=Depends(current_user)):
        return service.add_reply(user, post_id, body)

    @router.delete("/replies/{reply_id}", response_model=Removed)
    def delete_reply(reply_id: str, user=Depends(current_user)):
        return service.delete_reply(user, reply_id)

    return router
