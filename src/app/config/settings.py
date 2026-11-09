"""Application configuration using Pydantic BaseSettings."""

import os
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

from dotenv import find_dotenv, load_dotenv
from pydantic import Field, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.utils.error import ConfigurationError


def _package_version() -> str:
    """Version from ``pyproject.toml`` (single source of truth)."""
    try:
        return version("adk2-agent-template")
    except PackageNotFoundError:
        return "0.0.0"


class Settings(BaseSettings):
    """Application settings loaded from environment / .env / defaults."""

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True,
    )

    # Auto-load .env in non-Docker environments
    if not os.getenv("DOCKER_ENV"):
        load_dotenv(find_dotenv(".env"))

    # Application metadata
    APP_NAME: str = Field(
        default="ADK 2.0 Agent Template",
        description="Application name displayed in API documentation",
    )
    APP_DESCRIPTION: str = Field(
        default=(
            "Production-ready ADK 2.0 agent template with graph workflows "
            "and collaborative agents"
        ),
        description="Application description for API documentation",
    )
    APP_VERSION: str = Field(
        default=_package_version(),
        description="Application version",
    )
    PROJECT_NAME: str = Field(
        default="adk2-agent-template",
        description="Project identifier used in paths and naming",
    )

    # Server configuration
    HOST: str = Field(default="0.0.0.0")
    PORT: int = Field(default=8000)
    DEBUG: bool = Field(default=False)

    # Logging configuration
    LOG_LEVEL: str = Field(
        default="INFO",
        description="Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)",
    )

    # Agent configuration
    AGENT_NAME: str = Field(
        default="template_agent",
        description="Primary agent / workflow name",
    )
    MODEL: str = Field(
        default="gemini-3.5-flash",
        description="AI model used by LLM subagents",
    )

    @property
    def AGENT_DIR(self) -> str:  # noqa: N802
        """Absolute path to the agents directory scanned by ADK."""
        return str(Path(__file__).parent.parent / "components" / "agents")

    @property
    def INSTRUCTIONS_DIR(self) -> str:  # noqa: N802
        """Absolute path to the Jinja2 instruction templates directory."""
        return str(Path(__file__).parent.parent / "instructions" / "templates")

    # GCP / Gemini Enterprise Agent Platform (required)
    # Replaces the deprecated GOOGLE_GENAI_USE_VERTEXAI (ADK >= 2.3).
    GOOGLE_GENAI_USE_ENTERPRISE: bool = Field(
        description="Route Gemini calls through Google Cloud (required)",
    )
    GOOGLE_CLOUD_PROJECT: str = Field(
        description="GCP project ID (required)",
    )
    GOOGLE_CLOUD_LOCATION: str = Field(
        description="Vertex AI location (``global`` for gemini-3.5-flash)",
    )

    # Session management
    USER_ID: str = Field(default="api_user")

    # Conversation guardrails (plugins); 0 disables a guardrail
    MAX_CONVERSATION_TURNS: int = Field(
        default=50,
        ge=0,
        description="Max user messages per session before the run is stopped",
    )
    MAX_CONVERSATION_TOKENS: int = Field(
        default=200_000,
        ge=0,
        description="Max tokens (prompt + completion) per session before stopping",
    )

    # App-level features (all off by default, wired in the ``App``)
    RESUMABLE: bool = Field(
        default=False,
        description="Let an invocation pause on a long-running call and resume",
    )
    CONTEXT_CACHE_ENABLED: bool = Field(
        default=False,
        description="Enable Gemini context caching for every LLM agent",
    )
    CONTEXT_CACHE_INTERVALS: int = Field(default=10, gt=0)
    CONTEXT_CACHE_TTL_SECONDS: int = Field(default=1800, gt=0)
    CONTEXT_CACHE_MIN_TOKENS: int = Field(default=2048, ge=0)
    COMPACTION_ENABLED: bool = Field(
        default=False,
        description="Summarise older session events (sliding window)",
    )
    COMPACTION_INTERVAL: int = Field(default=5, gt=0)
    COMPACTION_OVERLAP_SIZE: int = Field(default=1, ge=0)


try:
    settings = Settings()
except ValidationError as e:
    raise ConfigurationError(
        message="Configuration validation failed",
        details={"pydantic_errors": e.errors()},
    ) from e
