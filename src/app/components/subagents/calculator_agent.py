"""Calculator specialist subagent.

Uses ``mode="task"``: can ask clarifying questions of the user if needed,
and auto-returns to the parent workflow via ``complete_task`` once done.
Task-mode agents must be leaves — they cannot have their own sub_agents.
"""

from google.adk import Agent

from app.components.callbacks.after_agent import log_agent_end
from app.components.callbacks.before_agent import log_agent_start
from app.components.callbacks.tool_callbacks import log_after_tool, log_before_tool
from app.components.tools.custom.example_tool import calculate_tool
from app.config.constants import CALCULATOR_INSTRUCTION
from app.config.settings import settings

calculator_agent = Agent(
    name="calculator_agent",
    model=settings.MODEL,
    mode="task",
    instruction=CALCULATOR_INSTRUCTION,
    tools=[calculate_tool],
    before_agent_callback=log_agent_start,
    after_agent_callback=log_agent_end,
    before_tool_callback=log_before_tool,
    after_tool_callback=log_after_tool,
)
