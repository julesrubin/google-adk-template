"""Tool-error recovery: hand a failing tool's error back to the model.

Without this, ADK propagates the exception and the whole conversation aborts
(a division by zero, a timezone the model got wrong). With it, the model sees
``{"error": ...}`` and can explain or retry.

Plugins apply to the whole app. Logging is deliberately *not* done here: what
one agent wants to log belongs in a callback (``components/callbacks``).
"""

import logging
from typing import Any

from google.adk.plugins import BasePlugin
from google.adk.tools import BaseTool, ToolContext

from app.utils.error import ToolExecutionError

logger = logging.getLogger(__name__)


class ToolErrorRecoveryPlugin(BasePlugin):
    """Return a :class:`ToolExecutionError` to the model instead of aborting."""

    def __init__(self, name: str = "tool_error_recovery") -> None:
        super().__init__(name=name)

    async def on_tool_error_callback(
        self,
        *,
        tool: BaseTool,
        tool_args: dict[str, Any],
        tool_context: ToolContext,
        error: Exception,
    ) -> dict[str, Any] | None:
        """Answer the failed tool call with ``{"error": message}``.

        Only the message is returned (not ``details``). Any other exception is
        a real bug and still propagates (``None``), as does a cancelled call.
        """
        if not isinstance(error, ToolExecutionError):
            return None
        logger.warning(f"[app] Tool '{tool.name}' failed: {error.message}")
        return {"error": error.message}
