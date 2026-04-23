"""Tests for tool-level lifecycle callbacks."""

from unittest.mock import MagicMock

from app.components.callbacks.tool_callbacks import log_after_tool, log_before_tool


class TestBeforeToolCallback:
    def should_return_none_to_proceed(self, mock_tool_context):
        tool = MagicMock()
        tool.name = "calculate"
        assert log_before_tool(tool, {"a": 1, "b": 2}, mock_tool_context) is None


class TestAfterToolCallback:
    def should_return_none_to_pass_through(self, mock_tool_context):
        tool = MagicMock()
        tool.name = "calculate"
        assert (
            log_after_tool(tool, {"a": 1, "b": 2}, mock_tool_context, {"result": 3})
            is None
        )
