"""
Root Agent with Callbacks Example.

This demonstrates a complete agent setup with:
- Custom tools (calculate, get_current_time)
- Before-agent callback (logs start, initializes state)
- After-agent callback (logs completion, finalizes state)

Use this pattern when:
- You need to track agent execution lifecycle
- You want to initialize/finalize workflow state
- You need logging and monitoring

Examples:
- AI personal shopper (product search)
- Customer service chatbot
- Document Q&A assistant
"""

import logging

from google.adk.agents import LlmAgent

from app.components.callbacks.after_agent import log_agent_end
from app.components.callbacks.before_agent import log_agent_start
from app.components.callbacks.tool_callbacks import log_after_tool, log_before_tool
from app.components.tools.custom.example_tool import (
    calculate_tool,
    get_current_time_tool,
)
from app.config.constants import SINGLE_AGENT_DESCRIPTION, SINGLE_AGENT_INSTRUCTION
from app.config.settings import settings

logger = logging.getLogger(__name__)

# Create agent with tools and lifecycle callbacks
# CAUTION: this variable should always be called `root_agent` to be discovered by ADK
root_agent = LlmAgent(
    name=settings.AGENT_NAME,
    model=settings.MODEL,
    description=SINGLE_AGENT_DESCRIPTION,
    instruction=SINGLE_AGENT_INSTRUCTION,
    tools=[
        calculate_tool,
        get_current_time_tool,
    ],
    before_agent_callback=log_agent_start,  # Log when agent starts
    after_agent_callback=log_agent_end,  # Log when agent completes
    before_tool_callback=log_before_tool,  # Log before each tool call
    after_tool_callback=log_after_tool,  # Log after each tool call
)
