"""Tests for the formatter function node.

The ``message`` convenience kwarg on :class:`Event` is stored as
``event.content`` (a ``UserContent`` with ``parts``). To check the
human-readable text we assert against ``event.output`` (a plain string
passed through by the formatter) or ``event.content.parts[0].text``.
"""

from app.components.nodes.apology import apology_node
from app.components.nodes.formatter import formatter


def _message_text(event) -> str:
    """Pull the user-visible text out of an Event's content parts."""
    return event.content.parts[0].text


class TestFormatter:
    def should_emit_string_output_and_content(self):
        event = formatter(node_input="The answer is 42")
        assert event.output == "The answer is 42"
        assert _message_text(event) == "The answer is 42"

    def should_stringify_non_string_input(self):
        event = formatter(node_input={"result": 42})
        assert "42" in event.output
        assert "42" in _message_text(event)

    def should_strip_surrounding_whitespace(self):
        event = formatter(node_input="  hello  ")
        assert event.output == "hello"
        assert _message_text(event) == "hello"


class TestApologyNode:
    def should_mention_the_supported_domains(self):
        event = apology_node(node_input=None)
        text = event.output.lower()
        assert "math" in text and "time" in text
