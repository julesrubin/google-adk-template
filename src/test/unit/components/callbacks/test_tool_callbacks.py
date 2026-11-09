"""Tests for the agent-specific tool callbacks."""

import logging
from unittest.mock import MagicMock

from app.components.callbacks.tool_callbacks import log_calculation


def _tool(name: str) -> MagicMock:
    tool = MagicMock()
    tool.name = name
    return tool


class TestLogCalculation:
    def should_log_the_operation_and_let_the_tool_run(self, mock_tool_context, caplog):
        mock_tool_context.agent_name = "calculator_agent"
        with caplog.at_level(logging.INFO):
            result = log_calculation(
                _tool("calculate"),
                {"operation": "add", "a": 2, "b": 3},
                mock_tool_context,
            )
        assert result is None
        assert "[agent:calculator_agent] operation: add" in caplog.text

    def should_keep_operands_out_of_info_logs(self, mock_tool_context, caplog):
        mock_tool_context.agent_name = "calculator_agent"
        with caplog.at_level(logging.INFO):
            log_calculation(
                _tool("calculate"),
                {"operation": "add", "a": 4242, "b": 7},
                mock_tool_context,
            )
        assert "4242" not in caplog.text

    def should_log_operands_at_debug(self, mock_tool_context, caplog):
        mock_tool_context.agent_name = "calculator_agent"
        with caplog.at_level(logging.DEBUG):
            log_calculation(
                _tool("calculate"),
                {"operation": "add", "a": 4242, "b": 7},
                mock_tool_context,
            )
        assert "4242" in caplog.text

    def should_ignore_other_tools_such_as_finish_task(self, mock_tool_context, caplog):
        mock_tool_context.agent_name = "calculator_agent"
        with caplog.at_level(logging.DEBUG):
            assert (
                log_calculation(
                    _tool("finish_task"), {"answer": "5"}, mock_tool_context
                )
                is None
            )
        assert caplog.text == ""
