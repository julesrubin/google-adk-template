"""Formatter node — final user-facing wrapping of whichever branch ran.

Every branch (calculator, time, apology) funnels into this node. It emits
the final :class:`Event.message` the end user sees.

The parameter is named ``node_input`` so the ADK 2.0 runtime binds the
upstream branch's output to it (see ``FunctionNode`` docstring for the
``'state'`` vs ``'node_input'`` binding modes).
"""

import logging

from google.adk import Event

from app.components.schemas.request import SpecialistResponse

logger = logging.getLogger(__name__)


def formatter(node_input: SpecialistResponse) -> Event:
    """Surface the selected branch's answer as the final reply.

    ``node_input`` is typed, so ADK validates it and turns the dict emitted by
    a specialist's ``finish_task`` into a :class:`SpecialistResponse`. The text
    goes out as both ``output`` (for tracing) and ``message`` (what the Web UI
    renders).
    """
    text = node_input.answer.strip()
    logger.info(f"Formatter emitting final message ({len(text)} chars)")
    return Event(output=text, message=text)
