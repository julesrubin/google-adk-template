"""Tests for the dispatcher function node.

Two things to remember:

- ``Event(route=...)`` is a convenience kwarg that sets
  ``event.actions.route`` — assertions go through ``.actions.route``.
- The node's first parameter is named ``node_input`` so the ADK 2.0
  runtime binds the upstream output to it. We pass it by keyword in
  tests for clarity (positional would work too).
"""

from app.components.nodes.dispatcher import dispatcher
from app.components.schemas.request import Classification


class TestDispatcher:
    def should_route_math_to_math(self):
        event = dispatcher(node_input=Classification(category="math"))
        assert event.actions.route == "MATH"

    def should_route_time_to_time(self):
        event = dispatcher(node_input=Classification(category="time"))
        assert event.actions.route == "TIME"

    def should_route_unknown_to_unknown(self):
        event = dispatcher(node_input=Classification(category="unknown"))
        assert event.actions.route == "UNKNOWN"

    def should_preserve_classification_as_output(self):
        classification = Classification(category="math")
        event = dispatcher(node_input=classification)
        assert event.output is classification
