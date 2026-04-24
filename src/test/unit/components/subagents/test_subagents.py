"""Tests for subagents that live inside the root workflow."""


class TestClassifier:
    def should_be_importable(self):
        from app.components.agents.root.subagents import classifier

        assert classifier is not None

    def should_be_single_turn_mode(self):
        from app.components.agents.root.subagents import classifier

        assert getattr(classifier, "mode", None) == "single_turn"

    def should_have_output_schema(self):
        from app.components.agents.root.subagents import classifier
        from app.components.schemas.request import Classification

        assert classifier.output_schema is Classification


class TestCalculatorAgent:
    def should_be_task_mode(self):
        from app.components.agents.root.subagents import calculator_agent

        assert getattr(calculator_agent, "mode", None) == "task"

    def should_have_calculate_tool(self):
        from app.components.agents.root.subagents import calculator_agent
        from app.components.tools.custom.example_tool import calculate_tool

        # ADK 2.0 auto-injects a FinishTaskTool for mode="task" agents, so the
        # exact tool count isn't 1. We just assert our tool is present.
        assert calculate_tool in calculator_agent.tools


class TestTimeAgent:
    def should_be_task_mode(self):
        from app.components.agents.root.subagents import time_agent

        assert getattr(time_agent, "mode", None) == "task"

    def should_have_get_current_time_tool(self):
        from app.components.agents.root.subagents import time_agent
        from app.components.tools.custom.example_tool import get_current_time_tool

        assert get_current_time_tool in time_agent.tools
