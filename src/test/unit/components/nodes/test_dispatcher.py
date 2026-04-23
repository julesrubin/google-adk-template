"""Tests for the dispatcher function node.

``Event(route=...)`` is a convenience kwarg that sets ``event.actions.route``
on the real ADK 2.0 ``Event`` — assertions go through ``.actions.route``.
"""

from app.components.nodes.dispatcher import dispatcher
from app.components.schemas.request import Classification


class TestDispatcher:
    def should_route_math_to_math(self):
        event = dispatcher(Classification(category="math"))
        assert event.actions.route == "MATH"

    def should_route_time_to_time(self):
        event = dispatcher(Classification(category="time"))
        assert event.actions.route == "TIME"

    def should_route_unknown_to_unknown(self):
        event = dispatcher(Classification(category="unknown"))
        assert event.actions.route == "UNKNOWN"

    def should_preserve_classification_as_output(self):
        classification = Classification(category="math")
        event = dispatcher(classification)
        assert event.output is classification
