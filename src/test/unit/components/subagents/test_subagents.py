"""Tests for subagents that live inside the root workflow."""

from app.components.agents.template_agent.subagents import (
    calculator_agent,
    classifier,
    time_agent,
)
from app.components.schemas.request import (
    Classification,
    SpecialistRequest,
    SpecialistResponse,
)
from app.components.tools.custom.example_tool import (
    calculate_tool,
    get_current_time_tool,
)


class TestClassifier:
    def should_be_single_turn_mode(self):
        assert classifier.mode == "single_turn"

    def should_have_output_schema(self):
        assert classifier.output_schema is Classification

    def should_use_a_static_instruction_only(self):
        assert "classifier" in str(classifier.static_instruction)
        assert not classifier.instruction


class TestSpecialists:
    def should_be_task_mode(self):
        assert calculator_agent.mode == "task"
        assert time_agent.mode == "task"

    def should_declare_typed_input_and_output(self):
        for agent in (calculator_agent, time_agent):
            assert agent.input_schema is SpecialistRequest
            assert agent.output_schema is SpecialistResponse

    def should_split_static_and_dynamic_prompts(self):
        for agent in (calculator_agent, time_agent):
            assert isinstance(agent.static_instruction, str)
            assert callable(agent.instruction)

    def should_render_supported_operations_from_the_service(self):
        static = calculator_agent.static_instruction
        assert isinstance(static, str)
        assert "`divide`" in static

    def should_have_the_calculate_tool(self):
        # ADK auto-injects ``finish_task`` for task-mode agents, so only check
        # that ours is present.
        assert calculate_tool in calculator_agent.tools

    def should_have_the_time_tool_and_skill(self):
        from google.adk.tools.skill_toolset import SkillToolset

        assert get_current_time_tool in time_agent.tools
        assert any(isinstance(t, SkillToolset) for t in time_agent.tools)


class TestAgentSpecificCallbacks:
    def should_attach_the_classification_logger_to_the_classifier(self):
        from app.components.callbacks.after_model import log_classification

        assert classifier.after_model_callback is log_classification

    def should_attach_the_calculation_logger_to_the_calculator(self):
        from app.components.callbacks.tool_callbacks import log_calculation

        assert calculator_agent.before_tool_callback is log_calculation

    def should_attach_the_timezone_logger_to_the_time_agent(self):
        from app.components.callbacks.before_agent import log_user_timezone

        assert time_agent.before_agent_callback is log_user_timezone
