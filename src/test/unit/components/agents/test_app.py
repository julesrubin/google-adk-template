"""Tests for the ``App`` wrapper exported next to the root workflow."""

import pytest
from google.adk.apps import App

from app.components.agents.template_agent import agent as agent_module
from app.components.plugins import (
    MaxTokensPlugin,
    MaxTurnsPlugin,
    ToolErrorRecoveryPlugin,
)
from app.config.settings import settings


class TestAppExport:
    def should_export_an_app_wrapping_the_root_workflow(self):
        assert isinstance(agent_module.app, App)
        assert agent_module.app.root_agent is agent_module.root_agent

    def should_be_named_after_the_agent_folder(self):
        # ADK warns when the App name differs from the folder it was loaded from.
        from pathlib import Path

        assert agent_module.app.name == Path(agent_module.__file__).parent.name

    def should_register_the_whole_app_plugins(self):
        kinds = {type(p) for p in agent_module.app.plugins}
        assert kinds == {ToolErrorRecoveryPlugin, MaxTurnsPlugin, MaxTokensPlugin}

    def should_wire_the_conversation_limits_from_settings(self):
        plugins = agent_module.build_plugins()
        turns = next(p for p in plugins if isinstance(p, MaxTurnsPlugin))
        tokens = next(p for p in plugins if isinstance(p, MaxTokensPlugin))
        assert turns.max_turns == settings.MAX_CONVERSATION_TURNS
        assert tokens.max_tokens == settings.MAX_CONVERSATION_TOKENS

    def should_skip_a_guardrail_set_to_zero(self, monkeypatch):
        monkeypatch.setattr(settings, "MAX_CONVERSATION_TURNS", 0)
        monkeypatch.setattr(settings, "MAX_CONVERSATION_TOKENS", 0)
        kinds = {type(p) for p in agent_module.build_plugins()}
        assert kinds == {ToolErrorRecoveryPlugin}

    def should_keep_optional_features_off_by_default(self):
        app = agent_module.app
        assert app.context_cache_config is None
        assert app.events_compaction_config is None
        assert app.resumability_config is None


class TestAppFeatureFlags:
    def should_enable_context_caching(self, monkeypatch):
        monkeypatch.setattr(settings, "CONTEXT_CACHE_ENABLED", True)
        config = agent_module.build_app().context_cache_config
        assert config.ttl_seconds == settings.CONTEXT_CACHE_TTL_SECONDS

    def should_enable_compaction(self, monkeypatch):
        monkeypatch.setattr(settings, "COMPACTION_ENABLED", True)
        config = agent_module.build_app().events_compaction_config
        assert config.compaction_interval == settings.COMPACTION_INTERVAL

    def should_enable_resumability(self, monkeypatch):
        monkeypatch.setattr(settings, "RESUMABLE", True)
        assert agent_module.build_app().resumability_config.is_resumable is True

    @pytest.mark.parametrize("flag", ["CONTEXT_CACHE_ENABLED", "COMPACTION_ENABLED"])
    def should_build_with_each_flag_alone(self, monkeypatch, flag):
        monkeypatch.setattr(settings, flag, True)
        assert isinstance(agent_module.build_app(), App)
