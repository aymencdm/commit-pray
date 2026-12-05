"""FastAPI application factory."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import DEMO_JWT_SECRET, get_settings
from .db import Base, create_engine_and_session
from .routers import admin, applications, auth, matches, projects, roles, skills, users

logger = logging.getLogger("teammate_matcher")


def create_app() -> FastAPI:
    settings = get_settings()
    engine, session_local = create_engine_and_session(settings.database_url)

    if settings.env != "development" and settings.jwt_secret == DEMO_JWT_SECRET:
        # Deliberate prototype trade-off: the demo secret is shared so the
        # one-command Docker setup works. Production must override it.
        logger.warning("Using the shared demo JWT secret outside development.")

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        Base.metadata.create_all(bind=engine)
        yield
        engine.dispose()

    app = FastAPI(
        title="Teammate Matcher API",
        version="0.1.0",
        description="Find the right team for your project.",
        docs_url="/api/docs",
        openapi_url="/api/openapi.json",
        redoc_url=None,
        lifespan=lifespan,
    )

    app.state.settings = settings
    app.state.engine = engine
    app.state.SessionLocal = session_local

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/api/health", tags=["system"])
    def health() -> dict[str, str]:
        return {"status": "ok"}

    app.include_router(auth.router, prefix="/api")
    app.include_router(users.router, prefix="/api")
    app.include_router(skills.router, prefix="/api")
    app.include_router(projects.router, prefix="/api")
    app.include_router(roles.router, prefix="/api")
    app.include_router(matches.router, prefix="/api")
    app.include_router(applications.router, prefix="/api")
    app.include_router(admin.router, prefix="/api")

    return app


app = create_app()
