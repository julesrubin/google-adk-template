"""Tests for the example skill shipped with the template."""

from app.components.skills import SKILLS_DIR, load_skill


class TestSkills:
    def should_load_every_shipped_skill(self):
        # The loader enforces the SKILL.md format (name == folder, kebab-case...).
        for folder in SKILLS_DIR.iterdir():
            if (folder / "SKILL.md").is_file():
                assert load_skill(folder.name).name == folder.name

    def should_expose_the_time_formatting_reference(self):
        skill = load_skill("time-formatting")
        assert "formats.md" in skill.resources.list_references()
