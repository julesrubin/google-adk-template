"""Time specialist subagent (``mode="task"``)."""

from google.adk import Agent

from app.components.callbacks.after_agent import log_agent_end
from app.components.callbacks.before_agent import log_agent_start
from app.components.callbacks.tool_callbacks import log_after_tool, log_before_tool
from app.components.tools.custom.example_tool import get_current_time_tool
from app.config.constants import TIME_INSTRUCTION
from app.config.settings import settings

time_agent = Agent(
    name="time_agent",
    model=settings.MODEL,
    mode="task",
    instruction=TIME_INSTRUCTION,
    tools=[get_current_time_tool],
    before_agent_callback=log_agent_start,
    after_agent_callback=log_agent_end,
    before_tool_callback=log_before_tool,
    after_tool_callback=log_after_tool,
)
