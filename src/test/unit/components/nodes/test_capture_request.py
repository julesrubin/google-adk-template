"""Tests for the capture_request function node."""

import inspect

from app.components.nodes.capture_request import (
    ROUTE_EMPTY,
    ROUTE_HAS_TEXT,
    capture_request,
)
from app.components.nodes.dispatcher import dispatcher
from app.config.constants import USER_REQUEST_STATE_KEY


class TestCaptureRequest:
    def should_pass_the_text_through(self):
        assert capture_request(node_input="  what is 2+2?  ").output == "what is 2+2?"

    def should_save_the_text_in_state(self):
        event = capture_request(node_input="hello")
        assert event.actions.state_delta == {USER_REQUEST_STATE_KEY: "hello"}

    def should_route_text_to_the_classifier(self):
        assert capture_request(node_input="hello").actions.route == ROUTE_HAS_TEXT

    def should_route_blank_messages_away_without_saving_state(self):
        for blank in ("", "   ", "\n\t"):
            event = capture_request(node_input=blank)
            assert event.actions.route == ROUTE_EMPTY
            assert not event.actions.state_delta


class TestStateKeyCoupling:
    def should_match_the_dispatcher_parameter_name(self):
        # ADK binds a function-node parameter to ctx.state *by name*, so the
        # dispatcher's parameter and the state key must stay identical.
        assert USER_REQUEST_STATE_KEY in inspect.signature(dispatcher).parameters
