"""Whole-app plugins, registered once on the ``App`` (see ``agent.py``).

A plugin applies to every run, agent, model call and tool call. Behaviour that
only one agent needs belongs in ``components/callbacks`` instead.
"""

from app.components.plugins.max_tokens_plugin import MaxTokensPlugin
from app.components.plugins.max_turns_plugin import MaxTurnsPlugin
from app.components.plugins.tool_error_recovery_plugin import ToolErrorRecoveryPlugin

__all__ = ["MaxTokensPlugin", "MaxTurnsPlugin", "ToolErrorRecoveryPlugin"]
