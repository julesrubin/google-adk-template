"""Instructions manager — load prompts from ``templates/<agent>/*.j2``.

Each agent owns a folder with up to two Jinja2 files (YAML frontmatter + body):

``static.j2``
    Rendered **once at import time** by this module with the variables you pass
    in (settings, enums from services...). The result goes to
    ``LlmAgent(static_instruction=...)``: it is sent as the system instruction,
    never goes through ADK's ``{placeholder}`` substitution, and keeps the
    context cache valid. Its frontmatter carries the agent ``description``.

``dynamic.j2``
    Rendered **at request time** by ADK itself, via
    ``inject_session_state(..., use_jinja2=True)``, so it can read session
    state (``state.get('user:name')``) and artifacts (``artifact('file')``).
    The result goes to ``LlmAgent(instruction=provider)``. ADK sandboxes this
    engine and makes undefined variables raise, hence ``state.get(...)``.
"""

import logging
from collections.abc import Awaitable, Callable
from pathlib import Path
from typing import Any, Literal, cast

import frontmatter
from google.adk.agents.readonly_context import ReadonlyContext
from google.adk.utils.instructions_utils import inject_session_state
from jinja2 import Environment, FileSystemLoader, StrictUndefined, TemplateError

from app.utils.error import InstructionError

logger = logging.getLogger(__name__)

TemplateKind = Literal["static", "dynamic"]
InstructionProvider = Callable[[ReadonlyContext], Awaitable[str]]


class InstructionsManager:
    """Load and render the per-agent instruction templates."""

    _env: Environment | None = None

    @staticmethod
    def _templates_dir() -> Path:
        from app.config.settings import settings

        return Path(settings.INSTRUCTIONS_DIR)

    @classmethod
    def _get_env(cls) -> Environment:
        """Return (and lazily create) the Jinja environment for static prompts."""
        if cls._env is None:
            cls._env = Environment(
                loader=FileSystemLoader(cls._templates_dir()),
                undefined=StrictUndefined,
            )
        return cls._env

    @classmethod
    def _load(cls, agent: str, kind: TemplateKind) -> tuple[frontmatter.Post, str]:
        """Parse ``<agent>/<kind>.j2`` and return ``(post, template_path)``."""
        template_path = f"{agent}/{kind}.j2"
        path = cls._templates_dir() / template_path
        try:
            return frontmatter.load(str(path)), template_path
        except FileNotFoundError as e:
            msg = f"Template file not found: {template_path}"
            logger.error(msg)
            raise InstructionError(
                message=msg, details={"agent": agent, "template_path": template_path}
            ) from e
        except Exception as e:
            msg = f"Failed to load template: {template_path}"
            logger.error(f"{msg}: {e}")
            raise InstructionError(
                message=msg,
                details={
                    "agent": agent,
                    "template_path": template_path,
                    "error": str(e),
                },
            ) from e

    @classmethod
    def get_description(cls, agent: str) -> str:
        """Return the ``description`` frontmatter field of ``<agent>/static.j2``."""
        post, template_path = cls._load(agent, "static")
        description = post.metadata.get("description")
        if not description:
            raise InstructionError(
                message=f"Missing 'description' frontmatter field in: {template_path}",
                details={"agent": agent, "template_path": template_path},
            )
        return str(description).strip()

    @classmethod
    def get_static(cls, agent: str, **variables: Any) -> str:
        """Render ``<agent>/static.j2`` once; use it as ``static_instruction``."""
        post, template_path = cls._load(agent, "static")
        logger.info(f"Rendering static instructions: {template_path}")
        try:
            return cls._get_env().from_string(post.content).render(**variables).strip()
        except TemplateError as e:
            msg = f"Error rendering template '{template_path}'"
            logger.error(f"{msg}: {e}")
            raise InstructionError(
                message=msg,
                details={
                    "agent": agent,
                    "template_path": template_path,
                    "variables": list(variables),
                    "error": str(e),
                },
            ) from e

    @classmethod
    def get_provider(cls, agent: str) -> InstructionProvider:
        """Return an ADK ``InstructionProvider`` for ``<agent>/dynamic.j2``.

        ADK skips ``{placeholder}`` substitution when ``instruction`` is a
        callable, so the provider renders the template itself through
        ``inject_session_state(use_jinja2=True)``.
        """
        post, _ = cls._load(agent, "dynamic")
        source = post.content

        async def provider(readonly_context: ReadonlyContext) -> str:
            return (
                await inject_session_state(source, readonly_context, use_jinja2=True)
            ).strip()

        provider.__name__ = f"{agent}_dynamic_instruction"
        return provider

    @classmethod
    def get_template_info(cls, agent: str, kind: TemplateKind = "static") -> dict:
        """Return the frontmatter metadata of one template."""
        post, _ = cls._load(agent, kind)
        return {
            "name": agent,
            "kind": kind,
            "description": post.metadata.get("description", "No description provided"),
            "author": post.metadata.get("author", "Unknown"),
            "state_keys": list(cast("list[str]", post.metadata.get("state_keys", []))),
            "frontmatter": post.metadata,
        }
