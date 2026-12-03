"""Scripted fake model so the whole workflow can run without network access.

Register it once (see ``conftest.py``); any agent whose model name starts with
``fake-`` then resolves to it. Which agent is calling is detected from the
request's structure (response schema / available tools), never from prompt
wording, so editing a prompt cannot break the tests.

Magic words in the user's text drive the script:

- ``"ambiguous"``: the math specialist first asks a clarifying question
  (``CLARIFYING_QUESTION``) instead of calling its tool.
- ``"divide by zero"``: the math specialist calls ``calculate`` with a zero
  divisor (the tool raises).
- ``"bad timezone"``: the time specialist calls ``get_current_time`` with an
  unknown timezone (the tool raises).
"""

import json
from typing import ClassVar

from google.adk.models.base_llm import BaseLlm
from google.adk.models.llm_response import LlmResponse
from google.genai import types

FINAL_ANSWER = "scripted answer"
# Reported as ``usage_metadata`` on every model call (token-budget tests).
TOKENS_PER_CALL = 1000
CLARIFYING_QUESTION = "Which numbers should I add?"


def agent_of(llm_request) -> str:
    """Return ``"classifier"``, ``"calculator"`` or ``"time"`` for a request."""
    tools = set(llm_request.tools_dict or {})
    if "calculate" in tools:
        return "calculator"
    if "get_current_time" in tools:
        return "time"
    return "classifier"


def text_of(llm_request) -> str:
    """All plain text in the request's contents."""
    return " ".join(
        part.text or "" for content in llm_request.contents for part in content.parts
    )


class ScriptedLlm(BaseLlm):
    """Deterministic stand-in for Gemini; records every request it receives."""

    requests: ClassVar[list] = []

    @classmethod
    def supported_models(cls) -> list[str]:
        return [r"fake-.*"]

    async def generate_content_async(self, llm_request, stream: bool = False):
        ScriptedLlm.requests.append(llm_request)
        agent = agent_of(llm_request)
        history = text_of(llm_request)
        answered = [
            part.function_response.name
            for content in llm_request.contents
            for part in content.parts
            if part.function_response
        ]
        asked_already = any(
            part.text == CLARIFYING_QUESTION
            for content in llm_request.contents
            for part in content.parts
        )

        if agent == "classifier":
            category = (
                "math"
                if "2" in history or "ambiguous" in history or "divide" in history
                else "time"
                if "time" in history
                else "unknown"
            )
            parts = [types.Part(text=json.dumps({"category": category}))]
        elif "finish_task" in answered:
            parts = [types.Part(text="done")]
        elif "calculate" in answered or "get_current_time" in answered:
            parts = [
                types.Part.from_function_call(
                    name="finish_task", args={"answer": FINAL_ANSWER}
                )
            ]
        elif agent == "calculator" and "ambiguous" in history and not asked_already:
            parts = [types.Part(text=CLARIFYING_QUESTION)]
        elif agent == "calculator":
            args = (
                {"operation": "divide", "a": 10, "b": 0}
                if "divide by zero" in history
                else {"operation": "add", "a": 2, "b": 3}
            )
            parts = [types.Part.from_function_call(name="calculate", args=args)]
        else:
            args = {"timezone": "Mars/Olympus"} if "bad timezone" in history else {}
            parts = [types.Part.from_function_call(name="get_current_time", args=args)]
        yield LlmResponse(
            content=types.Content(role="model", parts=parts),
            usage_metadata=types.GenerateContentResponseUsageMetadata(
                total_token_count=TOKENS_PER_CALL
            ),
        )
