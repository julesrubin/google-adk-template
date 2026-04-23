"""Classifier subagent — picks which specialist should handle a request.

Uses ``mode="single_turn"``: one shot, no user interaction, returns
immediately. This is the right mode for pure classifier / formatter
agents that never need to talk back to the user.
"""

from google.adk import Agent

from app.components.callbacks.after_agent import log_agent_end
from app.components.callbacks.before_agent import log_agent_start
from app.components.schemas.request import Classification
from app.config.constants import CLASSIFIER_INSTRUCTION
from app.config.settings import settings

classifier = Agent(
    name="classifier",
    model=settings.MODEL,
    mode="single_turn",
    output_schema=Classification,
    instruction=CLASSIFIER_INSTRUCTION,
    before_agent_callback=log_agent_start,
    after_agent_callback=log_agent_end,
)
