"""Tests for the Jinja2 instruction loader."""

import pytest

from app.instructions.instructions_manager import InstructionsManager
from app.utils.error import InstructionError


class TestInstructionsManager:
    def should_load_classifier_template(self):
        text = InstructionsManager.get_instructions("classifier_instruction")
        assert "classifier" in text.lower() or "category" in text.lower()

    def should_load_calculator_template(self):
        text = InstructionsManager.get_instructions("calculator_instruction")
        assert "calculate" in text.lower()

    def should_load_time_template(self):
        text = InstructionsManager.get_instructions("time_instruction")
        assert "time" in text.lower()

    def should_raise_on_missing_template(self):
        with pytest.raises(InstructionError):
            InstructionsManager.get_instructions("nonexistent_template")

    def should_return_template_info(self):
        info = InstructionsManager.get_template_info("classifier_instruction")
        assert info["name"] == "classifier_instruction"
        assert "description" in info
        assert "author" in info
