"""Tests for the agent-specific callbacks (tagged ``[agent:<name>]``)."""

import json
import logging
from unittest.mock import MagicMock

from google.adk.models import LlmResponse
from google.genai import types

from app.components.callbacks.after_model import log_classification
from app.components.callbacks.before_agent import log_user_timezone


def _response(text: str) -> LlmResponse:
    return LlmResponse(content=types.Content(parts=[types.Part(text=text)]))


class TestLogUserTimezone:
    def should_log_the_users_timezone_and_return_none(self, caplog):
        ctx = MagicMock()
        ctx.agent_name = "time_agent"
        ctx.state = {"user:timezone": "Europe/Paris"}
        with caplog.at_level(logging.INFO):
            assert log_user_timezone(ctx) is None
        assert "[agent:time_agent]" in caplog.text
        assert "Europe/Paris" in caplog.text

    def should_fall_back_to_the_default_timezone(self, caplog):
        ctx = MagicMock()
        ctx.agent_name = "time_agent"
        ctx.state = {}
        with caplog.at_level(logging.INFO):
            log_user_timezone(ctx)
        assert "UTC" in caplog.text


class TestLogClassification:
    def should_log_the_category_and_not_alter_the_response(self, caplog):
        ctx = MagicMock()
        ctx.agent_name = "classifier"
        with caplog.at_level(logging.INFO):
            assert (
                log_classification(ctx, _response(json.dumps({"category": "math"})))
                is None
            )
        assert "[agent:classifier] classified as: math" in caplog.text

    def should_skip_partial_streaming_chunks(self, caplog):
        ctx = MagicMock()
        ctx.agent_name = "classifier"
        chunk = _response('{"categ')
        chunk.partial = True
        with caplog.at_level(logging.INFO):
            assert log_classification(ctx, chunk) is None
        assert "classified as" not in caplog.text

    def should_tolerate_unparseable_output(self, caplog):
        ctx = MagicMock()
        ctx.agent_name = "classifier"
        with caplog.at_level(logging.INFO):
            assert log_classification(ctx, _response("not json")) is None
        assert "classified as: None" in caplog.text
