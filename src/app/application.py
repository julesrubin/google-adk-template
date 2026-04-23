"""FastAPI application factory with ADK 2.0 integration."""

import logging

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from google.adk.cli.fast_api import get_fast_api_app

from app.config.settings import settings

logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    """Create and configure the FastAPI application instance.

    ADK 2.0's ``get_fast_api_app`` scans ``agents_dir`` for folders containing
    ``agent.py`` and auto-registers their ``{folder}_agent`` exports. In 2.0
    that export may be an :class:`Agent` or a :class:`Workflow` — this template
    ships a ``Workflow`` as the root agent.
    """

    app: FastAPI = get_fast_api_app(
        agents_dir=settings.AGENT_DIR,
        web=True,
    )

    app.title = settings.APP_NAME
    app.description = settings.APP_DESCRIPTION
    app.version = settings.APP_VERSION

    @app.get("/health", tags=["Health"], summary="Health Check")
    async def health_check():
        """Simple health endpoint for readiness / liveness probes."""
        return JSONResponse(
            content={
                "status": "ok",
                "app": settings.APP_NAME,
                "version": settings.APP_VERSION,
            },
            status_code=200,
        )

    logger.info(
        f"FastAPI application created: {settings.APP_NAME} v{settings.APP_VERSION}"
    )
    logger.info(f"Agent directory: {settings.AGENT_DIR}")
    logger.info("Web UI enabled: True")

    return app
