"""After-model callbacks: agent-specific hooks that run after the model answers.

Tagged ``[agent:<name>]``; whole-app logging lives in the plugin.
"""

import json
import logging

from google.adk.agents.callback_context import CallbackContext
from google.adk.models import LlmResponse

logger = logging.getLogger(__name__)


def log_classification(
    callback_context: CallbackContext, llm_response: LlmResponse
) -> LlmResponse | None:
    """``classifier``: log the category it picked. Never alters the response.

    In SSE streaming (the dev UI) this callback also sees partial chunks, which
    are not valid JSON yet, so they are skipped.
    """
    if llm_response.partial:
        return None
    try:
        text = llm_response.content.parts[0].text
        category = json.loads(text).get("category")
    except (AttributeError, IndexError, TypeError, ValueError):
        category = None
    logger.info(f"[agent:{callback_context.agent_name}] classified as: {category}")
    return None
