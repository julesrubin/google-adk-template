# Multi-stage Docker build for ADK 2.0 agent template
# =============================================================================
# Stage 1: Base
# =============================================================================
FROM python:3.12-slim-bookworm AS base

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install UV package manager
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# =============================================================================
# Stage 2: Builder
# =============================================================================
FROM base AS builder

WORKDIR /app

# Copy dependency files
COPY pyproject.toml uv.lock README.md ./

# Install dependencies
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev

# =============================================================================
# Stage 3: Runtime
# =============================================================================
FROM base

WORKDIR /app

# Install runtime utilities
RUN apt-get update && apt-get install -y \
    vim \
    procps \
    htop \
    jq \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user first (before copying files)
RUN useradd -m -u 1000 app

# Copy dependencies from builder with correct ownership
COPY --from=builder --chown=app:app /app/.venv /app/.venv

# Copy application code with correct ownership
COPY --chown=app:app src/ /app/src/
COPY --chown=app:app pyproject.toml uv.lock start_server.sh ./

# Make start script executable
RUN chmod +x start_server.sh

USER app

# Add virtualenv to PATH and mark runtime as containerised (skips .env loading)
ENV PATH="/app/.venv/bin:$PATH" \
    DOCKER_ENV=1

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Start server
ENTRYPOINT ["/app/start_server.sh"]
