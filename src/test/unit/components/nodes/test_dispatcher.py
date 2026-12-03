"""Tests for the dispatcher function node.

- ``Event(route=...)`` sets ``event.actions.route``; assertions go through it.
- ``node_input`` is the upstream output; ``user_request`` is bound by name from
  ``ctx.state`` at runtime, so tests simply pass both by keyword.
"""

from app.components.nodes.dispatcher import dispatcher
from app.components.schemas.request import Classification, SpecialistRequest


class TestDispatcher:
    def should_route_on_the_category(self):
        for category in ("math", "time", "unknown"):
            event = dispatcher(
                node_input=Classification(category=category), user_request="hi"
            )
            assert event.actions.route == category

    def should_forward_the_user_request_to_the_specialist(self):
        event = dispatcher(
            node_input=Classification(category="math"), user_request="2 + 2"
        )
        assert event.output == SpecialistRequest(request="2 + 2")
