"""Tests for the per-agent static/dynamic instruction loader."""

import pytest

from app.instructions.instructions_manager import InstructionsManager
from app.utils.error import InstructionError


class TestStatic:
    def should_render_classifier_categories(self):
        text = InstructionsManager.get_static(
            "classifier", categories={"math": "numbers", "other": "anything"}
        )
        assert "`math` — numbers" in text
        assert "`other` — anything" in text

    def should_render_calculator_operations(self):
        text = InstructionsManager.get_static(
            "calculator", operations=["add", "divide"]
        )
        assert "`add`, `divide`" in text

    def should_fail_on_missing_variable(self):
        # StrictUndefined: a forgotten variable must not render as empty text.
        with pytest.raises(InstructionError):
            InstructionsManager.get_static("classifier")

    def should_raise_on_missing_template(self):
        with pytest.raises(InstructionError):
            InstructionsManager.get_static("nonexistent")


class TestDescription:
    @pytest.mark.parametrize("agent", ["classifier", "calculator", "time"])
    def should_come_from_static_frontmatter(self, agent):
        assert InstructionsManager.get_description(agent)


class TestProvider:
    async def should_render_against_session_state(self, readonly_context_factory):
        provider = InstructionsManager.get_provider("calculator")
        text = await provider(readonly_context_factory({"user:name": "Ada"}))
        assert "Ada" in text

    async def should_fall_back_when_state_is_missing(self, readonly_context_factory):
        provider = InstructionsManager.get_provider("calculator")
        text = await provider(readonly_context_factory({}))
        assert "unknown" in text

    def should_raise_when_no_dynamic_template(self):
        with pytest.raises(InstructionError):
            InstructionsManager.get_provider("classifier")


class TestTemplateInfo:
    def should_return_metadata(self):
        info = InstructionsManager.get_template_info("time", "dynamic")
        assert info["kind"] == "dynamic"
        assert info["state_keys"] == ["user:timezone"]
