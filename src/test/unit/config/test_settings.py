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


class TestAppFeatureFlags:
    def should_default_every_optional_feature_to_off(self):
        from app.config.settings import settings

        assert settings.RESUMABLE is False
        assert settings.CONTEXT_CACHE_ENABLED is False
        assert settings.COMPACTION_ENABLED is False


class TestConversationGuardrails:
    def should_default_to_50_turns_and_200k_tokens(self):
        from app.config.settings import settings

        assert settings.MAX_CONVERSATION_TURNS == 50
        assert settings.MAX_CONVERSATION_TOKENS == 200_000
