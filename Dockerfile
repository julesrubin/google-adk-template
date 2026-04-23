# Multi-stage Docker build for ADK 2.0 agent template
# =============================================================================
# Stage 1: Base
# =============================================================================
FROM python:3.12-slim-bookworm AS base

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy

RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# =============================================================================
# Stage 2: Builder
# =============================================================================
FROM base AS builder

WORKDIR /app

COPY pyproject.toml uv.lock README.md ./

RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev

# =============================================================================
# Stage 3: Runtime
# =============================================================================
FROM base

WORKDIR /app

RUN apt-get update && apt-get install -y \
    vim \
    procps \
    htop \
    jq \
    && rm -rf /var/lib/apt/lists/*

RUN useradd -m -u 1000 app

COPY --from=builder --chown=app:app /app/.venv /app/.venv

COPY --chown=app:app src/ /app/src/
COPY --chown=app:app pyproject.toml uv.lock start_server.sh ./

RUN chmod +x start_server.sh

USER app

ENV PATH="/app/.venv/bin:$PATH" \
    DOCKER_ENV=1

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

ENTRYPOINT ["/app/start_server.sh"]
