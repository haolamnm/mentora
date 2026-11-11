"""FastAPI application factory."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import Settings, get_settings
from app.csrf import OriginCheckMiddleware
from app.db import make_engine, make_session_factory
from app.deps import ApiError
from app.routers import auth, dashboards
from app.security import clear_session_cookie
from app.seed import bootstrap_sqlite


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    engine = make_engine(settings)
    session_factory = make_session_factory(engine)

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        yield
        engine.dispose()

    app = FastAPI(
        title="Mentora API",
        version="0.1.0",
        lifespan=lifespan,
        docs_url=None if settings.environment == "production" else "/api/docs",
        openapi_url=None if settings.environment == "production" else "/api/openapi.json",
    )
    app.state.settings = settings
    app.state.engine = engine
    app.state.session_factory = session_factory

    bootstrap_sqlite(engine, session_factory, settings)

    # Starlette runs the last-added middleware first: CORS (outermost) then CSRF.
    app.add_middleware(OriginCheckMiddleware, allowed_origin=settings.frontend_origin)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.frontend_origin],
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Content-Type"],
    )

    @app.exception_handler(ApiError)
    async def _api_error(_request: Request, exc: ApiError) -> JSONResponse:
        body = {"code": exc.code, "message": exc.message}
        if exc.dispute_url:
            body["dispute_url"] = exc.dispute_url
        resp = JSONResponse(body, status_code=exc.status_code)
        if exc.clear_session:
            clear_session_cookie(resp, settings)
        return resp

    @app.exception_handler(RequestValidationError)
    async def _validation_error(_request: Request, exc: RequestValidationError) -> JSONResponse:
        return JSONResponse(
            {
                "code": "validation_error",
                "message": "Some fields are invalid.",
                "errors": [
                    {"loc": list(e.get("loc", [])), "msg": e.get("msg", "")} for e in exc.errors()
                ],
            },
            status_code=422,
        )

    @app.get("/api/health", tags=["meta"])
    def health() -> dict:
        return {"status": "ok"}

    app.include_router(auth.router)
    app.include_router(dashboards.router)
    return app



