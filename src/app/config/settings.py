"""Application configuration using Pydantic BaseSettings."""

import os
from pathlib import Path

from dotenv import find_dotenv, load_dotenv
from pydantic import Field, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.utils.error import ConfigurationError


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
        default="0.1.0",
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
        default="gemini-2.5-flash",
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

    # GCP / Vertex AI (required)
    GOOGLE_GENAI_USE_VERTEXAI: bool = Field(
        description="Enable Vertex AI for Google Generative AI (required)",
    )
    GOOGLE_CLOUD_PROJECT: str = Field(
        description="GCP project ID (required)",
    )
    GOOGLE_CLOUD_LOCATION: str = Field(
        description="GCP region (e.g., us-central1, europe-west1)",
    )

    # Session management
    USER_ID: str = Field(default="api_user")


try:
    settings = Settings()
except ValidationError as e:
    raise ConfigurationError(
        message="Configuration validation failed",
        details={"pydantic_errors": e.errors()},
    ) from e
