"""
Main application factory and entry point for CampusAI backend.
Configures CORS, routes, lifecycle management, and error envelopes.
"""

from contextlib import asynccontextmanager
from typing import AsyncGenerator
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.logging import setup_logging, get_logger
from app.api.errors import register_exception_handlers
from app.api.routes import health, users, requests, campus, ai_services

logger = get_logger("campusai.main")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Purpose : Manage startup and shutdown events for CampusAI.
    Inputs  : app (FastAPI): The application instance.
    Returns : AsyncGenerator.
    Raises  : None.
    """
    setup_logging()
    logger.info("Initializing %s in %s environment", settings.APP_NAME, settings.APP_ENV)
    yield
    logger.info("Shutting down %s", settings.APP_NAME)


def create_app() -> FastAPI:
    """
    Purpose : Construct and configure the FastAPI application.
    Inputs  : None.
    Returns : Configured FastAPI instance.
    Raises  : None.
    """
    app = FastAPI(
        title=settings.APP_NAME,
        description="Smart Campus AI Decision Support and Automation System backend API",
        version="1.0.0",
        lifespan=lifespan,
    )

    # Configure CORS middleware
    origins = settings.cors_origin_list
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins if origins else ["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Register error handlers
    register_exception_handlers(app)

    # Mount API routers under prefix
    app.include_router(health.router, prefix=settings.API_V1_PREFIX)
    app.include_router(users.router, prefix=settings.API_V1_PREFIX)
    app.include_router(requests.router, prefix=settings.API_V1_PREFIX)
    app.include_router(campus.router, prefix=settings.API_V1_PREFIX)
    app.include_router(ai_services.router, prefix=settings.API_V1_PREFIX)

    return app


app = create_app()

