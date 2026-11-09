"""Tests for MaxTurnsPlugin."""

import logging
from types import SimpleNamespace

from google.adk.events import Event
from google.genai import types

from app.components.plugins import MaxTurnsPlugin
from app.config.constants import CONVERSATION_LIMIT_MESSAGE
from app.utils.error import ErrorCode


def _context(user_turns: int, agent_turns: int = 0, invocation_id: str = "inv-1"):
    events = [Event(author="user", message=types.UserContent("q"))] * user_turns
    events += [Event(author="agent", message=types.ModelContent("a"))] * agent_turns
    return SimpleNamespace(
        session=SimpleNamespace(events=events), invocation_id=invocation_id
    )


class TestBeforeRunCallback:
    async def should_let_the_run_proceed_at_the_cap(self):
        plugin = MaxTurnsPlugin(max_turns=3)
        assert await plugin.before_run_callback(invocation_context=_context(3)) is None

    async def should_block_once_the_cap_is_exceeded(self, caplog):
        plugin = MaxTurnsPlugin(max_turns=3)
        with caplog.at_level(logging.WARNING):
            result = await plugin.before_run_callback(invocation_context=_context(4))
        assert result.parts[0].text == CONVERSATION_LIMIT_MESSAGE
        assert "[app] max_turns" in caplog.text

    async def should_count_user_messages_only(self):
        plugin = MaxTurnsPlugin(max_turns=3)
        context = _context(3, agent_turns=10)
        assert await plugin.before_run_callback(invocation_context=context) is None

    async def should_use_a_custom_message(self):
        plugin = MaxTurnsPlugin(max_turns=0, blocked_message="stop")
        result = await plugin.before_run_callback(invocation_context=_context(1))
        assert result.parts[0].text == "stop"


class TestOnEventCallback:
    async def should_flag_the_early_exit_event_as_an_error(self):
        plugin = MaxTurnsPlugin(max_turns=1)
        context = _context(2)
        await plugin.before_run_callback(invocation_context=context)
        event = Event(author="model", message=types.ModelContent("x"))

        result = await plugin.on_event_callback(invocation_context=context, event=event)

        assert result.error_code == ErrorCode.MAX_CONVERSATION_TURNS_EXCEEDED.name

    async def should_flag_only_the_blocked_invocation_once(self):
        plugin = MaxTurnsPlugin(max_turns=1)
        context = _context(2)
        await plugin.before_run_callback(invocation_context=context)
        event = Event(author="model", message=types.ModelContent("x"))
        assert await plugin.on_event_callback(invocation_context=context, event=event)
        assert (
            await plugin.on_event_callback(invocation_context=context, event=event)
            is None
        )

    async def should_leave_unblocked_runs_untouched(self):
        plugin = MaxTurnsPlugin(max_turns=5)
        context = _context(2)
        await plugin.before_run_callback(invocation_context=context)
        event = Event(author="model", message=types.ModelContent("x"))
        assert (
            await plugin.on_event_callback(invocation_context=context, event=event)
            is None
        )
