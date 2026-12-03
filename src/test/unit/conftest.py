"""Pytest configuration and shared fixtures for unit tests."""

from unittest.mock import MagicMock

import pytest
from google.adk.models.registry import LLMRegistry
from google.adk.tools import ToolContext

from test.unit.fake_llm import ScriptedLlm

# Agents are built with ``MODEL=fake-model`` (see ``pyproject.toml``), which
# resolves to the scripted model below instead of Gemini.
LLMRegistry.register(ScriptedLlm)


@pytest.fixture
def mock_tool_context():
    """Mock ``ToolContext`` for testing ADK tool wrappers."""
    context = MagicMock(spec=ToolContext)
    context.state = {}
    return context


@pytest.fixture
def readonly_context_factory():
    """Build a fake ``ReadonlyContext`` exposing the given session state.

    Enough for ``inject_session_state(..., use_jinja2=True)``, which reads
    ``session.state`` and the read-only ``state`` mapping.
    """

    def make(state: dict | None = None) -> MagicMock:
        state = dict(state or {})
        context = MagicMock()
        context.state = state
        context._invocation_context.session.state = state
        return context

    return make
