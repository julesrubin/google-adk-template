"""Guardrail: stop answering once a conversation has spent its token budget.

The budget is the sum of ``usage_metadata.total_token_count`` (prompt +
completion) over every model call already stored in the session, so it measures
what the conversation has cost, not the size of the current context. Gemini
reports that usage itself: no tokenizer and no extra API call.

The early exit is flagged with an error code (``on_event_callback``) so the
caller can tell it apart from a normal answer.
"""

import logging

from google.adk.agents.invocation_context import InvocationContext
from google.adk.events import Event
from google.adk.plugins import BasePlugin
from google.genai import types

from app.config.constants import CONVERSATION_LIMIT_MESSAGE
from app.utils.error import ErrorCode

logger = logging.getLogger(__name__)


class MaxTokensPlugin(BasePlugin):
    """Stop the run once the conversation's token usage reaches the cap."""

    def __init__(
        self, max_tokens: int, blocked_message: str = CONVERSATION_LIMIT_MESSAGE
    ) -> None:
        super().__init__(name="max_tokens")
        self.max_tokens = max_tokens
        self.blocked_message = blocked_message
        # Invocations this plugin cut short, so only their event gets flagged.
        self._blocked_invocations: set[str] = set()

    async def before_run_callback(
        self, *, invocation_context: InvocationContext
    ) -> types.Content | None:
        """Return the blocked message when the tokens already spent hit the cap."""
        used = sum(
            event.usage_metadata.total_token_count or 0
            for event in invocation_context.session.events
            if event.usage_metadata is not None
        )
        if used < self.max_tokens:
            return None

        logger.warning(
            f"[app] max_tokens: {used} tokens used reach the cap of "
            f"{self.max_tokens}, stopping the run"
        )
        self._blocked_invocations.add(invocation_context.invocation_id)
        return types.ModelContent(self.blocked_message)

    async def on_event_callback(
        self, *, invocation_context: InvocationContext, event: Event
    ) -> Event | None:
        """Flag the early-exit event with the token-limit error code."""
        if invocation_context.invocation_id in self._blocked_invocations:
            self._blocked_invocations.discard(invocation_context.invocation_id)
            event.error_code = ErrorCode.MAX_CONVERSATION_TOKENS_EXCEEDED.name
            return event
        return None
