"""Apology node — handles the default (unrecognised) branch of the router.

Deterministic, no LLM required. Handles unrecognised requests and blank
messages. Emits a short message explaining the agent
can only handle math or time questions, and emits the same
:class:`SpecialistResponse` as the specialists so the formatter has a single
input type.
"""

from typing import Any

from google.adk import Event

from app.components.schemas.request import SpecialistResponse


def apology_node(node_input: Any) -> Event:
    """Return a canned apology for requests that don't fit any specialist.

    ``node_input`` is whatever the upstream node emitted (a
    :class:`SpecialistRequest` from the dispatcher, or the blank text from
    ``capture_request``) — unused here,
    but the parameter **must** be named ``node_input`` for the ADK 2.0
    runtime to bind it. Any other name would be looked up in ``ctx.state``
    and raise a ``Missing value for parameter`` error at runtime.
    """
    del node_input  # intentionally unused; the name is what matters
    return Event(
        output=SpecialistResponse(
            answer=(
                "I can only help with math or current-time questions right now. "
                "Please rephrase your request."
            ),
        ),
    )
