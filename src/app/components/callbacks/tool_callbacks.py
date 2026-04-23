"""Tool-level callbacks — log around every tool call."""

import logging
from typing import Any, Dict, Optional

from google.adk.tools import BaseTool, ToolContext

logger = logging.getLogger(__name__)


def log_before_tool(
    tool: BaseTool, args: Dict[str, Any], tool_context: ToolContext
) -> Optional[Dict]:
    """Log a tool invocation; return ``None`` to proceed with execution."""
    logger.info(f"Tool '{tool.name}' called with args: {args}")
    return None


def log_after_tool(
    tool: BaseTool,
    args: Dict[str, Any],
    tool_context: ToolContext,
    tool_response: Dict,
) -> Optional[Dict]:
    """Log a tool completion; return ``None`` to pass through the response."""
    logger.info(f"Tool '{tool.name}' completed")
    return None
