"""Dispatcher node — turns a :class:`Classification` into a routing key.

The classifier produces a ``Classification(category=...)``. This node maps
that enum-ish value into an explicit route used by the workflow's dict
edge. Separating the classification from the routing keeps the router
testable without an LLM.
"""

import logging

from google.adk import Event

from app.components.schemas.request import Classification

logger = logging.getLogger(__name__)


_ROUTE_MAP = {
    "math": "MATH",
    "time": "TIME",
    "unknown": "UNKNOWN",
}


def dispatcher(classification: Classification) -> Event:
    """Emit ``Event(route=...)`` to drive the router edge in the workflow."""
    route = _ROUTE_MAP.get(classification.category, "UNKNOWN")
    logger.info(
        f"Dispatching classification '{classification.category}' -> route '{route}'"
    )
    return Event(route=route, output=classification)
