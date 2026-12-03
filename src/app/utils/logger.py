"""Logging configuration with module-qualified function names."""

import logging

from app.config.settings import settings


class AppLoggingFilter(logging.Filter):
    """Enhance log records with ``module.function`` and a colon-suffixed level."""

    def filter(self, record):
        record.expandedFuncName = f"{record.module}.{record.funcName}"
        record.levelname = f"{record.levelname}:"
        return True


def config_logger():
    """Configure a single stream handler with the custom filter and format."""
    handler = logging.StreamHandler()
    handler.addFilter(AppLoggingFilter())

    formatter = logging.Formatter("%(levelname)-9s %(expandedFuncName)s: %(message)s")
    handler.setFormatter(formatter)

    logging.basicConfig(
        level=settings.LOG_LEVEL,
        handlers=[handler],
        force=True,
    )

    logger = logging.getLogger(__name__)
    logger.info(
        f"Logging configured: level={settings.LOG_LEVEL}, app={settings.APP_NAME}"
    )
