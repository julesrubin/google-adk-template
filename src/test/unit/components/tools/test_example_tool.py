"""Tests for the ADK tool wrappers in ``components.tools.custom.example_tool``."""

import pytest

from app.components.tools.custom.example_tool import calculate, get_current_time
from app.utils.error import ToolExecutionError


class TestCalculateTool:
    def should_add(self, mock_tool_context):
        result = calculate("add", 5, 3, mock_tool_context)
        assert result["result"] == 8

    def should_subtract(self, mock_tool_context):
        result = calculate("subtract", 10, 3, mock_tool_context)
        assert result["result"] == 7

    def should_multiply(self, mock_tool_context):
        result = calculate("multiply", 5, 3, mock_tool_context)
        assert result["result"] == 15

    def should_divide(self, mock_tool_context):
        result = calculate("divide", 10, 2, mock_tool_context)
        assert result["result"] == 5

    def should_wrap_division_by_zero_as_tool_error(self, mock_tool_context):
        with pytest.raises(ToolExecutionError):
            calculate("divide", 10, 0, mock_tool_context)


class TestGetCurrentTimeTool:
    def should_return_utc_by_default(self, mock_tool_context):
        assert get_current_time(tool_context=mock_tool_context)["timezone"] == "UTC"

    def should_accept_timezone(self, mock_tool_context):
        result = get_current_time("Europe/Paris", mock_tool_context)
        assert result["timezone"] == "Europe/Paris"

    def should_wrap_unknown_timezone_as_tool_error(self, mock_tool_context):
        with pytest.raises(ToolExecutionError):
            get_current_time("Mars/Olympus", mock_tool_context)
