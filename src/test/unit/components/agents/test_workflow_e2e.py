"""End-to-end run of the real ``App`` against a scripted model (no network).

Exercises the wiring unit tests can't: state binding into the dispatcher, the
specialists' typed input, the static/dynamic prompt split, the formatter, and
resuming a task agent after a clarifying question.
"""

import pytest
from google.adk.runners import InMemoryRunner
from google.genai import types

from app.components.agents.template_agent import agent as agent_module
from app.components.agents.template_agent.agent import app
from app.config.constants import CONVERSATION_LIMIT_MESSAGE
from app.config.settings import settings
from app.utils.error import ErrorCode
from test.unit.fake_llm import (
    CLARIFYING_QUESTION,
    FINAL_ANSWER,
    ScriptedLlm,
    agent_of,
    text_of,
)


class Conversation:
    """One session; ``say`` sends a user message and returns that turn's events."""

    def __init__(self, state: dict | None = None, app_=app):
        self.state = state or {}
        self.app = app_

    async def __aenter__(self):
        ScriptedLlm.requests = []
        self.runner = InMemoryRunner(app=self.app)
        self.session = await self.runner.session_service.create_session(
            app_name=self.app.name, user_id="u", state=self.state
        )
        return self

    async def __aexit__(self, *exc):
        return False

    async def say(self, message: str | types.Content):
        content = (
            message
            if isinstance(message, types.Content)
            else types.Content(role="user", parts=[types.Part(text=message)])
        )
        return [
            event
            async for event in self.runner.run_async(
                user_id="u", session_id=self.session.id, new_message=content
            )
        ]


def last_text(events) -> str:
    texts = [
        e.content.parts[0].text
        for e in events
        if e.content and e.content.parts and e.content.parts[0].text
    ]
    return texts[-1]


def called_agents() -> list[str]:
    return [agent_of(r) for r in ScriptedLlm.requests]


def system(request) -> str:
    return str(request.config.system_instruction)


@pytest.mark.parametrize(
    "message,route,agent",
    [("what is 2 plus 3", "math", "calculator"), ("what time is it", "time", "time")],
)
async def should_route_to_the_specialist_and_return_its_answer(message, route, agent):
    async with Conversation() as chat:
        events = await chat.say(message)

    assert last_text(events) == FINAL_ANSWER
    assert [e.actions.route for e in events if e.actions.route == route] == [route]
    assert called_agents()[0] == "classifier"
    assert agent in called_agents()


async def should_hand_the_original_user_text_to_the_specialist():
    async with Conversation() as chat:
        await chat.say("what is 2 plus 3")
    specialist = next(r for r in ScriptedLlm.requests if agent_of(r) == "calculator")
    assert "what is 2 plus 3" in text_of(specialist)


async def should_apologise_for_unknown_requests():
    async with Conversation() as chat:
        events = await chat.say("tell me a joke")
    assert "math or current-time" in last_text(events)
    assert called_agents() == ["classifier"]


async def should_inject_session_state_into_the_dynamic_prompt():
    async with Conversation({"user:name": "Ada"}) as chat:
        await chat.say("what is 2 plus 3")
    specialist = next(r for r in ScriptedLlm.requests if agent_of(r) == "calculator")
    assert "Ada" in text_of(specialist)
    assert "Ada" not in system(specialist)  # static part stays cache-friendly


async def should_fall_back_when_session_state_is_empty():
    async with Conversation() as chat:
        await chat.say("what is 2 plus 3")
    specialist = next(r for r in ScriptedLlm.requests if agent_of(r) == "calculator")
    assert "name is unknown" in text_of(specialist)


class TestBlankMessages:
    @pytest.mark.parametrize("message", ["", "   \n  "])
    async def should_apologise_without_calling_any_model(self, message):
        async with Conversation() as chat:
            events = await chat.say(message)
        assert "math or current-time" in last_text(events)
        assert ScriptedLlm.requests == []

    async def should_treat_a_message_without_text_as_blank(self):
        image_only = types.Content(
            role="user",
            parts=[types.Part.from_bytes(data=b"\x89PNG", mime_type="image/png")],
        )
        async with Conversation() as chat:
            events = await chat.say(image_only)
        assert "math or current-time" in last_text(events)
        assert ScriptedLlm.requests == []


class TestToolErrors:
    """A failing tool must not abort the conversation: the model gets the error."""

    @pytest.mark.parametrize(
        "message,fragment",
        [
            ("please divide by zero", "Division by zero"),
            ("what time is it, bad timezone", "Unknown timezone"),
        ],
    )
    async def should_return_the_error_to_the_model_and_still_answer(
        self, message, fragment, caplog
    ):
        async with Conversation() as chat:
            events = await chat.say(message)

        assert last_text(events) == FINAL_ANSWER
        responses = [
            part.function_response.response
            for event in events
            for part in (event.content.parts if event.content else [])
            if part.function_response
        ]
        assert any(fragment in str(r.get("error", "")) for r in responses)
        assert "failed" in caplog.text


class TestClarifyingQuestion:
    """A task agent may ask the user something, then resume on the next turn."""

    async def should_pause_on_the_question_without_running_the_formatter(self):
        async with Conversation() as chat:
            events = await chat.say("ambiguous math please")

        assert last_text(events) == CLARIFYING_QUESTION
        assert called_agents() == ["classifier", "calculator"]
        assert not [e for e in events if e.output == CLARIFYING_QUESTION]

    async def should_resume_the_same_agent_with_the_users_answer(self):
        async with Conversation() as chat:
            await chat.say("ambiguous math please")
            events = await chat.say("the numbers are 2 and 3")

        assert last_text(events) == FINAL_ANSWER
        # The classifier ran once (turn 1); turn 2 went straight back to the
        # calculator instead of restarting the workflow.
        assert called_agents().count("classifier") == 1
        assert "the numbers are 2 and 3" in text_of(ScriptedLlm.requests[-1])


class TestConversationGuardrails:
    """The limits stop the run in-band, before any model is called."""

    @staticmethod
    def _error_codes(events) -> list[str]:
        return [e.error_code for e in events if e.error_code]

    async def should_stop_after_the_turn_limit(self, monkeypatch):
        monkeypatch.setattr(settings, "MAX_CONVERSATION_TURNS", 1)
        async with Conversation(app_=agent_module.build_app()) as chat:
            first = await chat.say("what is 2 plus 3")
            calls_after_first = len(ScriptedLlm.requests)
            second = await chat.say("what is 2 plus 3")

        assert last_text(first) == FINAL_ANSWER
        assert last_text(second) == CONVERSATION_LIMIT_MESSAGE
        assert self._error_codes(second) == [
            ErrorCode.MAX_CONVERSATION_TURNS_EXCEEDED.name
        ]
        assert len(ScriptedLlm.requests) == calls_after_first  # no model call

    async def should_stop_after_the_token_budget(self, monkeypatch):
        # Each scripted model call reports TOKENS_PER_CALL tokens.
        monkeypatch.setattr(settings, "MAX_CONVERSATION_TOKENS", 1500)
        async with Conversation(app_=agent_module.build_app()) as chat:
            first = await chat.say("what is 2 plus 3")
            second = await chat.say("what is 2 plus 3")

        assert last_text(first) == FINAL_ANSWER
        assert last_text(second) == CONVERSATION_LIMIT_MESSAGE
        assert self._error_codes(second) == [
            ErrorCode.MAX_CONVERSATION_TOKENS_EXCEEDED.name
        ]

    async def should_not_flag_normal_answers(self):
        async with Conversation() as chat:
            events = await chat.say("what is 2 plus 3")
        assert self._error_codes(events) == []
