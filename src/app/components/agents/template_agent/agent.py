"""Root agent — an ADK 2.0 :class:`Workflow` wrapped in an :class:`App`.

CAUTION: ``adk web`` / ``api_server`` load ``components/agents/<folder>/agent.py``
and look for a module-level ``app`` (an :class:`App`) first, then ``root_agent``.
The folder name must equal the ``App`` name (``AGENT_NAME``), otherwise the
runner logs a warning.

Flow:

::

    START
      │
      ▼
    capture_request (function node → saves the user text in state)
      │
      ├── "empty"    → apology_node  (blank message: no LLM call)
      └── "has_text"
            │
            ▼
    classifier      (LlmAgent, mode=single_turn, output_schema=Classification)
      │
      ▼
    dispatcher      (function node → Event(route=category, output=SpecialistRequest))
      │
      ├── "math"          → calculator_agent (LlmAgent, mode=task + calculate tool)
      ├── "time"          → time_agent       (LlmAgent, mode=task + time tool + skill)
      └── DEFAULT_ROUTE   → apology_node     (function node)
      │
      ▼
    formatter       (function node → final user-facing message)
"""

import logging

from google.adk import Workflow
from google.adk.agents.context_cache_config import ContextCacheConfig
from google.adk.apps import App, ResumabilityConfig
from google.adk.apps.app import EventsCompactionConfig
from google.adk.plugins import BasePlugin
from google.adk.workflow import DEFAULT_ROUTE, START

from app.components.agents.template_agent.subagents import (
    calculator_agent,
    classifier,
    time_agent,
)
from app.components.nodes import (
    apology_node,
    capture_request,
    dispatcher,
    formatter,
)
from app.components.nodes.capture_request import ROUTE_EMPTY, ROUTE_HAS_TEXT
from app.components.plugins import (
    MaxTokensPlugin,
    MaxTurnsPlugin,
    ToolErrorRecoveryPlugin,
)
from app.config.constants import ROOT_WORKFLOW_DESCRIPTION
from app.config.settings import settings

logger = logging.getLogger(__name__)


root_agent = Workflow(
    name=settings.AGENT_NAME,
    description=ROOT_WORKFLOW_DESCRIPTION,
    edges=[
        # Remember the user's text; blank messages skip the LLM entirely.
        (
            START,
            capture_request,
            {ROUTE_HAS_TEXT: classifier, ROUTE_EMPTY: apology_node},
        ),
        (classifier, dispatcher),
        # Branch on the route emitted by the dispatcher (the category).
        (
            dispatcher,
            {
                "math": calculator_agent,
                "time": time_agent,
                DEFAULT_ROUTE: apology_node,
            },
        ),
        # Every branch converges on the formatter.
        (calculator_agent, formatter),
        (time_agent, formatter),
        (apology_node, formatter),
    ],
)


def build_plugins() -> list[BasePlugin]:
    """Whole-app plugins; a conversation guardrail set to ``0`` is skipped."""
    plugins: list[BasePlugin] = [ToolErrorRecoveryPlugin()]
    if settings.MAX_CONVERSATION_TURNS:
        plugins.append(MaxTurnsPlugin(max_turns=settings.MAX_CONVERSATION_TURNS))
    if settings.MAX_CONVERSATION_TOKENS:
        plugins.append(MaxTokensPlugin(max_tokens=settings.MAX_CONVERSATION_TOKENS))
    return plugins


def build_app() -> App:
    """Wrap the workflow in an ``App`` with the settings-driven features.

    Caching, compaction and resumability are off unless enabled in settings;
    they apply to the whole agent tree, which is why they live on the ``App``
    and not on individual agents.
    """
    return App(
        name=settings.AGENT_NAME,
        root_agent=root_agent,
        plugins=build_plugins(),
        context_cache_config=(
            ContextCacheConfig(
                cache_intervals=settings.CONTEXT_CACHE_INTERVALS,
                ttl_seconds=settings.CONTEXT_CACHE_TTL_SECONDS,
                min_tokens=settings.CONTEXT_CACHE_MIN_TOKENS,
            )
            if settings.CONTEXT_CACHE_ENABLED
            else None
        ),
        events_compaction_config=(
            EventsCompactionConfig(
                compaction_interval=settings.COMPACTION_INTERVAL,
                overlap_size=settings.COMPACTION_OVERLAP_SIZE,
            )
            if settings.COMPACTION_ENABLED
            else None
        ),
        resumability_config=(
            ResumabilityConfig(is_resumable=True) if settings.RESUMABLE else None
        ),
    )


app = build_app()
