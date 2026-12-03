"""Before-agent callbacks: agent-specific hooks that run before an agent starts.

Whole-app logging (every agent, every tool) lives in the plugin; callbacks only
log what a single agent knows, tagged ``[agent:<name>]``.
"""

import logging

from google.adk.agents.callback_context import CallbackContext

from app.config.constants import DEFAULT_TIMEZONE

logger = logging.getLogger(__name__)


def log_user_timezone(callback_context: CallbackContext) -> None:
    """``time_agent``: log which timezone the agent will default to."""
    timezone = callback_context.state.get("user:timezone") or DEFAULT_TIMEZONE
    logger.info(f"[agent:{callback_context.agent_name}] default timezone: {timezone}")
