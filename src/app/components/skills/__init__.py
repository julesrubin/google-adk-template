"""Agent Skills (``SKILL.md`` folders) loaded into ``SkillToolset``.

A skill costs almost nothing until used: the model only sees each skill's
name and description, and loads the instructions and resources on demand.
"""

from pathlib import Path

from google.adk.skills import Skill, load_skill_from_dir

SKILLS_DIR = Path(__file__).parent


def load_skill(name: str) -> Skill:
    """Load ``components/skills/<name>/`` (the folder name is the skill name)."""
    return load_skill_from_dir(SKILLS_DIR / name)
