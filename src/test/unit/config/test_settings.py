"""Smoke tests for Pydantic settings."""

from pathlib import Path


class TestSettings:
    def should_load(self):
        from app.config.settings import settings

        assert settings.APP_NAME
        assert settings.AGENT_NAME

    def should_resolve_agent_dir(self):
        from app.config.settings import settings

        assert Path(settings.AGENT_DIR).name == "agents"

    def should_resolve_instructions_dir(self):
        from app.config.settings import settings

        assert Path(settings.INSTRUCTIONS_DIR).name == "templates"
