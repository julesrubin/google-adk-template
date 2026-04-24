"""Subagents composed by the root workflow.

Kept in ``subagents.py`` (not ``agent.py``) so ADK's filesystem-based agent
discovery — which scans ``components/agents/*/agent.py`` for ``{folder}_agent``
exports — does not re-register these as independent root agents.
"""

from google.adk.agents import LlmAgent

from app.components.callbacks.after_agent import log_agent_end
from app.components.callbacks.before_agent import log_agent_start
from app.components.callbacks.tool_callbacks import log_after_tool, log_before_tool
from app.components.schemas.request import Classification
from app.components.tools.custom.example_tool import (
    calculate_tool,
    get_current_time_tool,
)
from app.config.constants import (
    CALCULATOR_DESCRIPTION,
    CALCULATOR_INSTRUCTION,
    CLASSIFIER_DESCRIPTION,
    CLASSIFIER_INSTRUCTION,
    TIME_DESCRIPTION,
    TIME_INSTRUCTION,
)
from app.config.settings import settings

# mode="single_turn": one shot, no user interaction, parallelisable.
classifier = LlmAgent(
    name="classifier",
    model=settings.MODEL,
    mode="single_turn",
    description=CLASSIFIER_DESCRIPTION,
    instruction=CLASSIFIER_INSTRUCTION,
    output_schema=Classification,
    before_agent_callback=log_agent_start,
    after_agent_callback=log_agent_end,
)


# mode="task": may ask clarifying questions, auto-returns to the parent via
# complete_task. Task-mode agents must be leaves — no nested sub_agents.
calculator_agent = LlmAgent(
    name="calculator_agent",
    model=settings.MODEL,
    mode="task",
    description=CALCULATOR_DESCRIPTION,
    instruction=CALCULATOR_INSTRUCTION,
    tools=[calculate_tool],
    before_agent_callback=log_agent_start,
    after_agent_callback=log_agent_end,
    before_tool_callback=log_before_tool,
    after_tool_callback=log_after_tool,
)


time_agent = LlmAgent(
    name="time_agent",
    model=settings.MODEL,
    mode="task",
    description=TIME_DESCRIPTION,
    instruction=TIME_INSTRUCTION,
    tools=[get_current_time_tool],
    before_agent_callback=log_agent_start,
    after_agent_callback=log_agent_end,
    before_tool_callback=log_before_tool,
    after_tool_callback=log_after_tool,
)
