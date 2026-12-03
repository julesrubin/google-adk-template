"""Dispatcher node — turns a :class:`Classification` into a route.

The route is the category itself, so the workflow's dict edge keys are the
``Category`` literals; anything without a dedicated edge falls through to
``DEFAULT_ROUTE``. Separating classification from routing keeps the router
testable without an LLM.

Parameter binding (default ``'state'`` mode): ``node_input`` receives the
upstream output, and every other parameter is looked up **by name** in
``ctx.state``. ``user_request`` is therefore the text saved by
``capture_request``. A missing key raises ``WorkflowDataError`` before the body
runs.
"""

import logging

from google.adk import Event

from app.components.schemas.request import Classification, SpecialistRequest

logger = logging.getLogger(__name__)


def dispatcher(node_input: Classification, user_request: str) -> Event:
    """Emit ``Event(route=...)`` and hand the user's request to the specialist."""
    logger.info(f"Dispatching category '{node_input.category}'")
    return Event(
        route=node_input.category,
        output=SpecialistRequest(request=user_request),
    )
