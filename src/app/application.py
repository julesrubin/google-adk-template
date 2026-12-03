"""FastAPI application factory with ADK 2.0 integration."""

import logging

from fastapi import FastAPI
from google.adk.cli.fast_api import get_fast_api_app

from app.config.settings import settings

logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    """Create and configure the FastAPI application instance.

    ``get_fast_api_app`` loads ``agents_dir/<folder>/agent.py`` for each folder
    and uses its module-level ``app`` (an :class:`App`), falling back to
    ``root_agent`` (an agent or a :class:`Workflow`). It also registers ADK's own
    ``/health`` and ``/version`` endpoints, so none are defined here.
    """

    app: FastAPI = get_fast_api_app(
        agents_dir=settings.AGENT_DIR,
        web=True,
    )

    app.title = settings.APP_NAME
    app.description = settings.APP_DESCRIPTION
    app.version = settings.APP_VERSION

    logger.info(
        f"FastAPI application created: {settings.APP_NAME} v{settings.APP_VERSION}"
    )
    logger.info(f"Agent directory: {settings.AGENT_DIR}")
    logger.info("Web UI enabled: True")

    return app
