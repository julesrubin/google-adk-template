"""Descriptions and instructions for the root workflow and its subagents."""

from app.instructions.instructions_manager import InstructionsManager

instructions_manager = InstructionsManager()

ROOT_WORKFLOW_DESCRIPTION = """
ADK 2.0 graph workflow that classifies a user request, dispatches to a
specialist subagent (math or time), and formats a concluding response.
"""

CLASSIFIER_DESCRIPTION = instructions_manager.get_description("classifier_instruction")
CALCULATOR_DESCRIPTION = instructions_manager.get_description("calculator_instruction")
TIME_DESCRIPTION = instructions_manager.get_description("time_instruction")

CLASSIFIER_INSTRUCTION = instructions_manager.get_instructions("classifier_instruction")
CALCULATOR_INSTRUCTION = instructions_manager.get_instructions("calculator_instruction")
TIME_INSTRUCTION = instructions_manager.get_instructions("time_instruction")
