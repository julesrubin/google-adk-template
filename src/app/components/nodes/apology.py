"""Apology node — handles the ``UNKNOWN`` branch of the router.

Deterministic, no LLM required. Emits a short message explaining the agent
can only handle math or time questions, and forwards a placeholder output
so downstream nodes (the formatter) receive a consistent string.
"""

from google.adk import Event


def apology_node(node_input) -> Event:
    """Return a canned apology for requests that don't fit any specialist.

    ``node_input`` is the upstream :class:`Classification` — unused here,
    but the parameter **must** be named ``node_input`` for the ADK 2.0
    runtime to bind it. Any other name would be looked up in ``ctx.state``
    and raise a ``Missing value for parameter`` error at runtime.
    """
    del node_input  # intentionally unused; the name is what matters
    return Event(
        output=(
            "I can only help with math or current-time questions right now. "
            "Please rephrase your request."
        ),
    )
