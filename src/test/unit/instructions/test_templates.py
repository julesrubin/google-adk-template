"""Guard-rails over every shipped template, so new ones follow the conventions."""

from pathlib import Path

import pytest

from app.config.settings import settings
from app.instructions.instructions_manager import InstructionsManager

AGENTS = sorted(p.name for p in Path(settings.INSTRUCTIONS_DIR).iterdir() if p.is_dir())
WITH_DYNAMIC = [
    a for a in AGENTS if (Path(settings.INSTRUCTIONS_DIR) / a / "dynamic.j2").is_file()
]


def should_find_the_expected_agents():
    assert {"classifier", "calculator", "time"} <= set(AGENTS)


@pytest.mark.parametrize("agent", AGENTS)
def should_have_a_static_template_with_description(agent):
    assert InstructionsManager.get_description(agent)


@pytest.mark.parametrize("agent", WITH_DYNAMIC)
def should_declare_every_state_key_it_reads(agent):
    info = InstructionsManager.get_template_info(agent, "dynamic")
    source = (Path(settings.INSTRUCTIONS_DIR) / agent / "dynamic.j2").read_text()
    assert info["state_keys"]
    for key in info["state_keys"]:
        assert key in source


@pytest.mark.parametrize("agent", WITH_DYNAMIC)
async def should_never_render_empty(agent, readonly_context_factory):
    # ADK still sends its framing block around an empty instruction.
    provider = InstructionsManager.get_provider(agent)
    assert await provider(readonly_context_factory({}))
