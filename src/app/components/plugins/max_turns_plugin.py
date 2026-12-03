"""Guardrail: stop answering once a conversation exceeds its turn budget.

A turn is a user message: the session's ``user``-authored events, and the
message being answered is already among them when ``before_run_callback``
fires. Counting events rather than keeping a counter in session state means a
session that started before the limit existed is still bounded.

The early exit is flagged with an error code (``on_event_callback``) so the
caller can tell it apart from a normal answer.
"""

import logging

from google.adk.agents.invocation_context import InvocationContext
from google.adk.events import Event
from google.adk.plugins import BasePlugin
from google.genai import types

from app.config.constants import ADK_USER_AUTHOR, CONVERSATION_LIMIT_MESSAGE
from app.utils.error import ErrorCode

logger = logging.getLogger(__name__)


class MaxTurnsPlugin(BasePlugin):
    """Stop the run once the user's message count passes the cap."""

    def __init__(
        self, max_turns: int, blocked_message: str = CONVERSATION_LIMIT_MESSAGE
    ) -> None:
        super().__init__(name="max_turns")
        self.max_turns = max_turns
        self.blocked_message = blocked_message
        # Invocations this plugin cut short, so only their event gets flagged.
        self._blocked_invocations: set[str] = set()

    async def before_run_callback(
        self, *, invocation_context: InvocationContext
    ) -> types.Content | None:
        """Return the blocked message when there are more turns than allowed."""
        turns = sum(
            1
            for event in invocation_context.session.events
            if event.author == ADK_USER_AUTHOR
        )
        if turns <= self.max_turns:
            return None

        logger.warning(
            f"[app] max_turns: {turns} user messages exceed the cap of "
            f"{self.max_turns}, stopping the run"
        )
        self._blocked_invocations.add(invocation_context.invocation_id)
        return types.ModelContent(self.blocked_message)

    async def on_event_callback(
        self, *, invocation_context: InvocationContext, event: Event
    ) -> Event | None:
        """Flag the early-exit event with the turn-limit error code."""
        if invocation_context.invocation_id in self._blocked_invocations:
            self._blocked_invocations.discard(invocation_context.invocation_id)
            event.error_code = ErrorCode.MAX_CONVERSATION_TURNS_EXCEEDED.name
            return event
        return None
