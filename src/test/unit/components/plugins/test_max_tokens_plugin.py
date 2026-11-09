"""Tests for MaxTokensPlugin."""

import logging
from types import SimpleNamespace

from google.adk.events import Event
from google.genai import types

from app.components.plugins import MaxTokensPlugin
from app.config.constants import CONVERSATION_LIMIT_MESSAGE
from app.utils.error import ErrorCode


def _event(tokens: int | None) -> Event:
    usage = (
        None
        if tokens is None
        else types.GenerateContentResponseUsageMetadata(total_token_count=tokens)
    )
    return Event(author="agent", message=types.ModelContent("a"), usage_metadata=usage)


def _context(*token_counts: int | None, invocation_id: str = "inv-1"):
    events = [_event(t) for t in token_counts]
    return SimpleNamespace(
        session=SimpleNamespace(events=events), invocation_id=invocation_id
    )


class TestBeforeRunCallback:
    async def should_let_the_run_proceed_below_the_cap(self):
        plugin = MaxTokensPlugin(max_tokens=1000)
        context = _context(400, 500)
        assert await plugin.before_run_callback(invocation_context=context) is None

    async def should_block_once_the_cap_is_reached(self, caplog):
        plugin = MaxTokensPlugin(max_tokens=1000)
        with caplog.at_level(logging.WARNING):
            result = await plugin.before_run_callback(
                invocation_context=_context(400, 600)
            )
        assert result.parts[0].text == CONVERSATION_LIMIT_MESSAGE
        assert "[app] max_tokens" in caplog.text

    async def should_ignore_events_without_usage(self):
        plugin = MaxTokensPlugin(max_tokens=1000)
        context = _context(None, 999, None)
        assert await plugin.before_run_callback(invocation_context=context) is None


class TestOnEventCallback:
    async def should_flag_the_early_exit_event_as_an_error(self):
        plugin = MaxTokensPlugin(max_tokens=10)
        context = _context(50)
        await plugin.before_run_callback(invocation_context=context)

        result = await plugin.on_event_callback(
            invocation_context=context, event=_event(None)
        )

        assert result.error_code == ErrorCode.MAX_CONVERSATION_TOKENS_EXCEEDED.name

    async def should_leave_unblocked_runs_untouched(self):
        plugin = MaxTokensPlugin(max_tokens=1000)
        context = _context(10)
        await plugin.before_run_callback(invocation_context=context)
        assert (
            await plugin.on_event_callback(
                invocation_context=context, event=_event(None)
            )
            is None
        )
