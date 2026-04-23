"""LlmAgents used as nodes inside the root workflow.

These agents live OUTSIDE ``components/agents/`` so ADK's filesystem-based
agent discovery does not register them as independent root agents. They are
imported and wired into the root :class:`Workflow` explicitly.
"""

from app.components.subagents.calculator_agent import calculator_agent
from app.components.subagents.classifier import classifier
from app.components.subagents.time_agent import time_agent

__all__ = ["classifier", "calculator_agent", "time_agent"]
