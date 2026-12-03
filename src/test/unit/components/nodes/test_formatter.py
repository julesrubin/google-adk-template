"""Tests for the formatter and apology function nodes.

The ``message`` convenience kwarg on :class:`Event` is stored as
``event.content`` (a ``UserContent`` with ``parts``), so the user-visible text
is read from ``event.content.parts[0].text``.
"""

from app.components.nodes.apology import apology_node
from app.components.nodes.formatter import formatter
from app.components.schemas.request import SpecialistRequest, SpecialistResponse


def _message_text(event) -> str:
    """Pull the user-visible text out of an Event's content parts."""
    return event.content.parts[0].text


class TestFormatter:
    def should_emit_the_answer_as_output_and_message(self):
        event = formatter(node_input=SpecialistResponse(answer="The answer is 42"))
        assert event.output == "The answer is 42"
        assert _message_text(event) == "The answer is 42"

    def should_strip_surrounding_whitespace(self):
        event = formatter(node_input=SpecialistResponse(answer="  hello  "))
        assert event.output == "hello"
        assert _message_text(event) == "hello"


class TestApologyNode:
    def should_accept_any_upstream_output(self):
        for upstream in (SpecialistRequest(request="a joke"), ""):
            assert apology_node(node_input=upstream).output.answer

    def should_mention_the_supported_domains(self):
        event = apology_node(node_input=SpecialistRequest(request="a joke"))
        text = event.output.answer.lower()
        assert "math" in text and "time" in text
