"""Apology node — handles the ``UNKNOWN`` branch of the router.

Deterministic, no LLM required. Emits a short message explaining the agent
can only handle math or time questions, and forwards a placeholder output
so downstream nodes (the formatter) receive a consistent string.
"""

from google.adk import Event


def apology_node(_classification) -> Event:
    """Return a canned apology for requests that don't fit any specialist."""
    return Event(
        output=(
            "I can only help with math or current-time questions right now. "
            "Please rephrase your request."
        ),
    )
