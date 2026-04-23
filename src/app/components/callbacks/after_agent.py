"""After-agent callback: log the end of a subagent execution."""

import logging

from google.adk.agents.callback_context import CallbackContext

logger = logging.getLogger(__name__)


def log_agent_end(callback_context: CallbackContext) -> None:
    """Emit an info log when a subagent finishes execution."""
    logger.info(f"Agent '{callback_context.agent_name}' execution completed")
