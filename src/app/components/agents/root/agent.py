"""Root agent — an ADK 2.0 :class:`Workflow` composing subagents and function nodes.

CAUTION: the module-level variable name MUST be ``root_agent`` for ADK's
filesystem-based discovery to register this as the primary agent.

Flow:

::

    START
      │
      ▼
    classifier    (LlmAgent, mode=single_turn, output_schema=Classification)
      │
      ▼
    dispatcher    (function node → Event(route=...))
      │
      ├── "MATH"    → calculator_agent  (LlmAgent, mode=task + calculate tool)
      ├── "TIME"    → time_agent        (LlmAgent, mode=task + get_current_time tool)
      └── "UNKNOWN" → apology_node      (function node)
      │
      ▼
    formatter     (function node → final user-facing message)
"""

import logging

from google.adk import Workflow

from app.components.agents.root.subagents import (
    calculator_agent,
    classifier,
    time_agent,
)
from app.components.nodes import apology_node, dispatcher, formatter
from app.config.constants import ROOT_WORKFLOW_DESCRIPTION
from app.config.settings import settings

logger = logging.getLogger(__name__)


root_agent = Workflow(
    name=settings.AGENT_NAME,
    description=ROOT_WORKFLOW_DESCRIPTION,
    edges=[
        # Classify, then dispatch.
        ("START", classifier, dispatcher),
        # Branch on the dispatcher's route.
        (
            dispatcher,
            {
                "MATH": calculator_agent,
                "TIME": time_agent,
                "UNKNOWN": apology_node,
            },
        ),
        # Every branch converges on the formatter.
        (calculator_agent, formatter),
        (time_agent, formatter),
        (apology_node, formatter),
    ],
)
