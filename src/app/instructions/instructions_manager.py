"""Instructions Manager — load and render Jinja2 templates with frontmatter."""

import logging

import frontmatter
from jinja2 import Environment, FileSystemLoader, StrictUndefined, TemplateError, meta

from app.utils.error import InstructionError

logger = logging.getLogger(__name__)


class InstructionsManager:
    """Manager for loading and rendering Jinja2 instruction templates."""

    _env = None

    @classmethod
    def _get_env(cls, templates_dir: str = None):
        """Return (and lazily create) the module-level Jinja environment."""
        if templates_dir is None:
            from app.config.settings import settings

            templates_dir = settings.INSTRUCTIONS_DIR

        if cls._env is None:
            loader = FileSystemLoader(templates_dir)
            cls._env = Environment(
                loader=loader,
                undefined=StrictUndefined,
            )
        return cls._env

    @staticmethod
    def _load_frontmatter(template: str):
        """Load and parse a template file, returning the frontmatter Post object."""
        env = InstructionsManager._get_env()
        template_path = f"{template}.j2"

        try:
            with open(env.loader.get_source(env, template_path)[1]) as file:
                return frontmatter.load(file), template_path
        except FileNotFoundError as e:
            error_msg = f"Template file not found: {template_path}"
            logger.error(error_msg)
            raise InstructionError(
                message=error_msg,
                details={"template": template, "template_path": template_path},
            ) from e
        except Exception as e:
            error_msg = f"Failed to load template: {template_path}"
            logger.error(f"{error_msg}: {str(e)}")
            raise InstructionError(
                message=error_msg,
                details={
                    "template": template,
                    "template_path": template_path,
                    "error": str(e),
                },
            ) from e

    @staticmethod
    def get_instructions(template, **kwargs):
        """Render a ``.j2`` template, raising :class:`InstructionError` on failure."""
        env = InstructionsManager._get_env()
        template_path = f"{template}.j2"
        logger.info(f"Loading instructions template: {template_path}")

        try:
            with open(env.loader.get_source(env, template_path)[1]) as file:
                post = frontmatter.load(file)
        except FileNotFoundError as e:
            error_msg = f"Template file not found: {template_path}"
            logger.error(error_msg)
            raise InstructionError(
                message=error_msg,
                details={"template": template, "template_path": template_path},
            ) from e
        except Exception as e:
            error_msg = f"Failed to load template: {template_path}"
            logger.error(f"{error_msg}: {str(e)}")
            raise InstructionError(
                message=error_msg,
                details={
                    "template": template,
                    "template_path": template_path,
                    "error": str(e),
                },
            ) from e

        template_obj = env.from_string(post.content)
        try:
            rendered = template_obj.render(**kwargs)
            logger.debug(
                f"Successfully rendered '{template_path}' with {len(kwargs)} variables"
            )
            return rendered
        except TemplateError as e:
            error_msg = f"Error rendering template '{template_path}'"
            logger.error(f"{error_msg}: {str(e)}")
            raise InstructionError(
                message=error_msg,
                details={
                    "template": template,
                    "template_path": template_path,
                    "variables": list(kwargs.keys()),
                    "error": str(e),
                },
            ) from e

    @staticmethod
    def get_description(template):
        """
        Load the agent_description field from a template's frontmatter.

        Args:
            template: Template name (without .j2 extension)

        Returns:
            str: Agent description from the 'agent_description' frontmatter field

        Raises:
            InstructionError: If template loading fails or the field is missing
        """
        logger.info(f"Loading agent_description from template: {template}.j2")
        post, template_path = InstructionsManager._load_frontmatter(template)

        description = post.metadata.get("description")
        if not description:
            error_msg = f"Missing 'description' frontmatter field in: {template_path}"
            logger.error(error_msg)
            raise InstructionError(
                message=error_msg,
                details={"template": template, "template_path": template_path},
            )

        return description.strip()

    @staticmethod
    def get_template_info(template):
        """Return template metadata and the set of undeclared Jinja variables."""
        env = InstructionsManager._get_env()
        template_path = f"{template}.j2"
        logger.info(f"Getting template info for: {template_path}")

        try:
            with open(env.loader.get_source(env, template_path)[1]) as file:
                post = frontmatter.load(file)
        except FileNotFoundError as e:
            raise InstructionError(
                message=f"Template file not found: {template_path}",
                details={"template": template, "template_path": template_path},
            ) from e
        except Exception as e:
            raise InstructionError(
                message=f"Failed to load template: {template_path}",
                details={
                    "template": template,
                    "template_path": template_path,
                    "error": str(e),
                },
            ) from e

        try:
            ast = env.parse(post.content)
            variables = meta.find_undeclared_variables(ast)
        except Exception as e:
            raise InstructionError(
                message=f"Failed to parse template: {template_path}",
                details={
                    "template": template,
                    "template_path": template_path,
                    "error": str(e),
                },
            ) from e

        return {
            "name": template,
            "description": post.metadata.get("description", "No description provided"),
            "author": post.metadata.get("author", "Unknown"),
            "variables": list(variables),
            "frontmatter": post.metadata,
        }
