"""ADK tool wrappers around the pure-Python services."""

import logging
from typing import Optional

from google.adk.tools import ToolContext
from google.adk.tools.function_tool import FunctionTool

from app.services.calculator_service import Operation, calculator_client
from app.services.time_service import time_client
from app.utils.error import ToolExecutionError

logger = logging.getLogger(__name__)


def calculate(
    operation: str,
    a: float,
    b: float,
    tool_context: ToolContext,
) -> dict:
    """Thin ADK adapter around :func:`calculator_client.calculate`.

    Converts the incoming string to an :class:`Operation` enum, delegates to
    the service, and wraps service errors as :class:`ToolExecutionError`.
    """
    logger.info(f"Calculate tool called: {operation}({a}, {b})")
    try:
        return calculator_client.calculate(Operation(operation), a, b)
    except ValueError as e:
        raise ToolExecutionError(
            message=str(e),
            details={"operation": operation, "a": a, "b": b},
        ) from e


def get_current_time(
    timezone: Optional[str] = None,
    tool_context: ToolContext | None = None,
) -> dict:
    """Thin ADK adapter around :func:`time_client.get_current_time_info`."""
    logger.info(f"Get current time tool called: {timezone or 'UTC'}")
    try:
        return time_client.get_current_time_info(timezone)
    except ValueError as e:
        raise ToolExecutionError(
            message=str(e),
            details={"timezone": timezone},
        ) from e


calculate_tool = FunctionTool(func=calculate)
get_current_time_tool = FunctionTool(func=get_current_time)
