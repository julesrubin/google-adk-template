"""Tests for the tool-error recovery plugin."""

import asyncio
import logging
from unittest.mock import MagicMock

from app.components.plugins import ToolErrorRecoveryPlugin
from app.utils.error import ToolExecutionError


async def _on_error(error: Exception):
    tool = MagicMock()
    tool.name = "calculate"
    return await ToolErrorRecoveryPlugin().on_tool_error_callback(
        tool=tool, tool_args={}, tool_context=MagicMock(), error=error
    )


class TestToolErrorRecoveryPlugin:
    async def should_return_tool_execution_errors_to_the_model(self, caplog):
        error = ToolExecutionError(message="Division by zero", details={"a": 1})
        with caplog.at_level(logging.WARNING):
            result = await _on_error(error)
        assert result == {"error": "Division by zero"}  # details are not leaked
        assert "[app] Tool 'calculate' failed" in caplog.text

    async def should_let_unexpected_errors_propagate(self):
        assert await _on_error(RuntimeError("bug")) is None

    async def should_let_cancellations_propagate(self):
        assert await _on_error(asyncio.CancelledError()) is None  # ty: ignore[invalid-argument-type]
