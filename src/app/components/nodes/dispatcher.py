"""Dispatcher node — turns a :class:`Classification` into a routing key.

The classifier produces a ``Classification(category=...)``. This node maps
that enum-ish value into an explicit route used by the workflow's dict
edge. Separating the classification from the routing keeps the router
testable without an LLM.

The parameter **must** be named ``node_input`` — that's the one name the
ADK 2.0 runtime binds to the upstream node's output when a ``FunctionNode``
runs in its default ``parameter_binding='state'`` mode. Any other name
would be looked up in ``ctx.state`` and fail at runtime.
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


def dispatcher(node_input: Classification) -> Event:
    """Emit ``Event(route=...)`` to drive the router edge in the workflow."""
    route = _ROUTE_MAP.get(node_input.category, "UNKNOWN")
    logger.info(
        f"Dispatching classification '{node_input.category}' -> route '{route}'"
    )
    return Event(route=route, output=node_input)
