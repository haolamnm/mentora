"""Composition root: build the FastAPI app, wire services to routers, run migrations.

Client-Server boundary: the Next.js client calls ``/api/*``; this process owns
identity, authorization, validation, transactions and provider access.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
from psycopg import DataError
from psycopg.errors import UntranslatableCharacter

from mentora.core.config import settings
from mentora.core.db import db, migrate
from mentora.features.admin.api import admin_router
from mentora.features.admin.service import AdminService
from mentora.features.auth import demo
from mentora.features.auth.api import auth_router
from mentora.features.auth.service import AuthService
from mentora.features.booking.api import booking_router
from mentora.features.booking.service import BookingService
from mentora.features.connections.api import connections_router
from mentora.features.connections.service import ConnectionService
from mentora.features.feed.api import feed_router
from mentora.features.feed.service import FeedService
from mentora.features.learning.api import learning_router
from mentora.features.learning.service import LearningService
from mentora.features.progress.api import progress_router
from mentora.features.progress.service import ProgressService
from mentora.features.resources.api import resources_router
from mentora.features.resources.service import ResourceService
from mentora.features.resources.storage import build_storage
from mentora.features.reviews.api import reviews_router
from mentora.features.reviews.service import ReviewService


def initialize() -> None:
    """Apply migrations, then seed synthetic demo data when demo auth is on."""
    migrate()
    if settings.demo_auth:
        with db() as conn:
            demo.seed(conn)


@asynccontextmanager
async def lifespan(app):
    initialize()
    yield


app = FastAPI(title="Mentora API", version="0.3.0", lifespan=lifespan)


@app.exception_handler(DataError)
async def unstorable_text(request: Request, error: DataError):
    """PostgreSQL text cannot hold NUL characters; any other data error is a bug."""
    if type(error) is not DataError and not isinstance(error, UntranslatableCharacter):
        raise error
    message = "The text contains a character that cannot be saved."
    return JSONResponse({"detail": {"code": "invalid_text", "message": message}}, 422)


@app.middleware("http")
async def private_responses(request: Request, call_next):
    # JSON POST requests are not cross-origin simple requests; reject explicit foreign origins.
    if request.method in ("POST", "PUT", "PATCH", "DELETE"):
        origin = request.headers.get("origin")
        if origin and origin not in (settings.allowed_origin, "http://localhost:3039"):
            return Response("Origin not allowed", status_code=403)
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    return response


@app.get("/api/health", tags=["System"])
def health():
    with db() as conn:
        conn.execute("SELECT 1")
    return {"status": "ok", "database": "PostgreSQL", "demo_auth": settings.demo_auth}


# Services are module-level singletons so tests and scripts can swap collaborators,
# e.g. ``main.learning.provider_factory = FakeProvider``.
booking = BookingService(db)
connections = ConnectionService(db)
learning = LearningService(db)
feed = FeedService(db)
auth = AuthService(db)
admin = AdminService(db)
resources = ResourceService(db, build_storage(settings))
reviews = ReviewService(db)
progress = ProgressService(db)

app.include_router(auth_router(auth))
app.include_router(booking_router(booking))
app.include_router(connections_router(connections))
app.include_router(feed_router(feed))
app.include_router(learning_router(learning))
app.include_router(admin_router(admin))
app.include_router(resources_router(resources))
app.include_router(reviews_router(reviews))
app.include_router(progress_router(progress))
