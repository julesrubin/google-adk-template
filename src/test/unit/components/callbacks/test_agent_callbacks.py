"""Smoke tests for agent-level lifecycle callbacks."""

from unittest.mock import MagicMock

from app.components.callbacks.after_agent import log_agent_end
from app.components.callbacks.before_agent import log_agent_start


class TestBeforeAgentCallback:
    def should_return_none(self):
        ctx = MagicMock()
        ctx.agent_name = "classifier"
        assert log_agent_start(ctx) is None


class TestAfterAgentCallback:
    def should_return_none(self):
        ctx = MagicMock()
        ctx.agent_name = "calculator_agent"
        assert log_agent_end(ctx) is None
