"""Formatter node — final user-facing wrapping of whichever branch ran.

Every branch (calculator, time, apology) funnels into this node. It emits
the final :class:`Event.message` the end user sees.
"""

import logging

from google.adk import Event

logger = logging.getLogger(__name__)


def formatter(branch_output) -> Event:
    """Wrap whatever the selected branch produced into the final reply.

    ``branch_output`` may be a string (from subagents or ``apology_node``) or
    any other serialisable value. We normalise to a string and surface it as
    both the node's ``output`` (for tracing) and its ``message`` (for the
    end user).
    """
    text = str(branch_output).strip()
    logger.info(f"Formatter emitting final message ({len(text)} chars)")
    return Event(output=text, message=text)
