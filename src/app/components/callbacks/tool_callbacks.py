"""Tool-level callbacks: tool hooks specific to one agent's tools."""

import logging
from typing import Any

from google.adk.tools import BaseTool, ToolContext

logger = logging.getLogger(__name__)


def log_calculation(
    tool: BaseTool, args: dict[str, Any], tool_context: ToolContext
) -> dict | None:
    """``calculator_agent``: log the operation of each ``calculate`` call.

    A ``before_tool_callback`` fires for *every* tool of the agent, including
    the built-in ``finish_task``, so other tools are ignored.

    The operation is logged at INFO; the operands are user data, so they only
    appear at DEBUG. Returning ``None`` lets the tool run; returning a dict
    would short-circuit it (e.g. to reject a division by zero early).
    """
    if tool.name != "calculate":  # e.g. the built-in finish_task tool
        return None
    prefix = f"[agent:{tool_context.agent_name}]"
    logger.info(f"{prefix} operation: {args.get('operation')}")
    logger.debug(f"{prefix} operands: ({args.get('a')}, {args.get('b')})")
    return None
