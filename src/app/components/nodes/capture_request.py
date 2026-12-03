"""Capture node — keep the user's original message available to later nodes.

Nodes only see their predecessor's output, so by the time the dispatcher runs
the user's text is gone (it only has the classifier's label). This node copies
it into workflow state; any later function node can then request it simply by
declaring a parameter with the state key's name (see ``dispatcher``).

It also guards the graph's entry: a blank message (or one with no text part,
e.g. an image only) is routed straight to the apology instead of paying for a
classification call.

The key is a plain state key, not ``temp:``: ``temp:`` values are never
persisted, so they cannot be relied on across a pause/resume (a task agent may
pause to ask a clarifying question). It is overwritten on every new message.
"""

from google.adk import Event

from app.config.constants import USER_REQUEST_STATE_KEY

ROUTE_HAS_TEXT = "has_text"
ROUTE_EMPTY = "empty"


def capture_request(node_input: str) -> Event:
    """Save the user message in state, and route blank messages away.

    ``node_input`` is annotated ``str``: ADK coerces the raw ``types.Content``
    arriving from ``START`` to its concatenated text (non-text parts dropped).
    """
    text = node_input.strip()
    if not text:
        return Event(route=ROUTE_EMPTY, output=text)
    return Event(
        route=ROUTE_HAS_TEXT,
        output=text,
        state={USER_REQUEST_STATE_KEY: text},
    )
