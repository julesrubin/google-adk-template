"""Subagents composed by the root workflow.

Kept in ``subagents.py`` (not ``agent.py``) so they stay colocated with the
workflow that uses them and are never mistaken for a root agent.

Prompts
-------
Each agent's prompt comes from ``instructions/templates/<agent>/``:

- ``static.j2`` → ``static_instruction``: rendered once here, sent as the system
  instruction, cache-friendly, no placeholder substitution.
- ``dynamic.j2`` → ``instruction``: an ``InstructionProvider`` that renders
  against session state on every request. With ``static_instruction`` set, ADK
  sends it after the static part as ordinary content, so changing values never
  invalidate the context cache.
"""

from google.adk.agents import LlmAgent
from google.adk.tools.skill_toolset import SkillToolset

from app.components.callbacks.after_model import log_classification
from app.components.callbacks.before_agent import log_user_timezone
from app.components.callbacks.tool_callbacks import log_calculation
from app.components.schemas.request import (
    Classification,
    SpecialistRequest,
    SpecialistResponse,
)
from app.components.skills import load_skill
from app.components.tools.custom.example_tool import (
    calculate_tool,
    get_current_time_tool,
)
from app.config.constants import CLASSIFIER_CATEGORIES, DEFAULT_TIMEZONE
from app.config.settings import settings
from app.instructions.instructions_manager import InstructionsManager
from app.services.calculator_service import Operation

# mode="single_turn": one shot, no user interaction, parallelisable.
classifier = LlmAgent(
    name="classifier",
    model=settings.MODEL,
    mode="single_turn",
    description=InstructionsManager.get_description("classifier"),
    static_instruction=InstructionsManager.get_static(
        "classifier", categories=CLASSIFIER_CATEGORIES
    ),
    output_schema=Classification,
    after_model_callback=log_classification,
)


# mode="task": may ask clarifying questions and ends by calling the built-in
# ``finish_task`` tool, which returns the result to the workflow. Task-mode
# agents must be leaves — no nested sub_agents.
calculator_agent = LlmAgent(
    name="calculator_agent",
    model=settings.MODEL,
    mode="task",
    description=InstructionsManager.get_description("calculator"),
    static_instruction=InstructionsManager.get_static(
        "calculator", operations=[op.value for op in Operation]
    ),
    instruction=InstructionsManager.get_provider("calculator"),
    input_schema=SpecialistRequest,
    output_schema=SpecialistResponse,
    tools=[calculate_tool],
    before_tool_callback=log_calculation,
)


time_agent = LlmAgent(
    name="time_agent",
    model=settings.MODEL,
    mode="task",
    description=InstructionsManager.get_description("time"),
    static_instruction=InstructionsManager.get_static(
        "time", default_timezone=DEFAULT_TIMEZONE
    ),
    instruction=InstructionsManager.get_provider("time"),
    input_schema=SpecialistRequest,
    output_schema=SpecialistResponse,
    tools=[
        get_current_time_tool,
        SkillToolset(skills=[load_skill("time-formatting")]),
    ],
    before_agent_callback=log_user_timezone,
)
