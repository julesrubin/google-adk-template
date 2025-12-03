<div align="center">
  <img src=".github/assets/logo.png" alt="ADK Agent Template Logo" width="200"/>
</div>

<h3 align="center">ADK Agent Template</h3>

<div align="center">

[![Tests](https://github.com/julesrubin/google-adk-template/actions/workflows/tests.yml/badge.svg)](https://github.com/julesrubin/google-adk-template/actions/workflows/tests.yml)
[![Lint](https://github.com/julesrubin/google-adk-template/actions/workflows/lint.yml/badge.svg)](https://github.com/julesrubin/google-adk-template/actions/workflows/lint.yml)
[![Docker](https://github.com/julesrubin/google-adk-template/actions/workflows/docker.yml/badge.svg)](https://github.com/julesrubin/google-adk-template/actions/workflows/docker.yml)
[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)

</div>

---

<p align="center">Production-ready template for building Google ADK agents with clean architecture and best practices.
    <br>
</p>

## 📝 Table of Contents

- [📝 Table of Contents](#-table-of-contents)
- [🧐 About ](#-about-)
- [🏁 Getting Started ](#-getting-started-)
  - [Prerequisites](#prerequisites)
  - [Installing](#installing)
  - [Running](#running)
- [🎈 Usage ](#-usage-)
  - [Basic Agent Structure](#basic-agent-structure)
  - [Services Layer Pattern](#services-layer-pattern)
- [🔧 Running Tests ](#-running-tests-)
- [🚀 Deployment ](#-deployment-)
  - [Docker](#docker)
- [⛏️ Built Using ](#️-built-using-)
- [📚 Documentation ](#-documentation-)
- [✍️ Authors ](#️-authors-)
- [Project Structure](#project-structure)

## 🧐 About <a name = "about"></a>

This template provides a well-architected foundation for building Google ADK (Agent Development Kit) agents. It demonstrates clean separation between business logic and framework adapters, comprehensive error handling, and production-ready patterns.

**Key Features:**
- Clean hexagonal architecture with services layer
- Type-safe operations using enums
- Comprehensive testing with 83% coverage
- Docker deployment support
- Environment-driven configuration

## 🏁 Getting Started <a name = "getting_started"></a>

### Prerequisites

- Python 3.12+
- [UV package manager](https://github.com/astral-sh/uv)
- Google Cloud Project with Vertex AI enabled

### Installing

```bash
# Install dependencies
uv sync

# Configure environment
cp .env.example .env
# Edit .env with your GCP project details
```

Required environment variables:
```bash
GOOGLE_GENAI_USE_VERTEXAI=true
GOOGLE_CLOUD_PROJECT=your-gcp-project
GOOGLE_CLOUD_LOCATION=us-central1
```

### Running

```bash
cd src
uv run uvicorn app.main:app --reload
```

Access the agent:
- Web UI: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Health: http://localhost:8000/health

## 🎈 Usage <a name="usage"></a>

### Basic Agent Structure

```python
# components/agents/root/agent.py
root_agent = LlmAgent(
    name=settings.AGENT_NAME,
    model=settings.MODEL,
    instruction=SINGLE_AGENT_INSTRUCTION,
    tools=[calculate_tool, get_current_time_tool],
    before_agent_callback=log_agent_start,
    after_agent_callback=log_agent_end,
)
```

### Services Layer Pattern

Separate business logic from ADK adapters:

```python
# services/calculator_service.py (Pure Python)
def calculate(operation: Operation, a: float, b: float) -> dict:
    return {"result": operations[operation](a, b)}

# tools/custom/example_tool.py (ADK Adapter)
def calculate(operation: Operation, a: float, b: float, tool_context: ToolContext):
    return calculator_client.calculate(operation, a, b)
```

## 🔧 Running Tests <a name = "tests"></a>

```bash
# Run all tests with coverage
just test

# Or using uv directly
uv run pytest --cov=app
```

All 159 tests pass with 83% coverage.

## 🚀 Deployment <a name = "deployment"></a>

### Docker

```bash
# Build image
docker build -t adk-agent-template .

# Run container
docker run -p 8000:8000 \
  -e GOOGLE_GENAI_USE_VERTEXAI=true \
  -e GOOGLE_CLOUD_PROJECT=your-project \
  -e GOOGLE_CLOUD_LOCATION=us-central1 \
  adk-agent-template
```

## ⛏️ Built Using <a name = "built_using"></a>

- [Google ADK](https://github.com/google/adk) - Agent Development Kit
- [FastAPI](https://fastapi.tiangolo.com/) - Web Framework
- [Pydantic](https://pydantic.dev/) - Data Validation
- [Uvicorn](https://www.uvicorn.org/) - ASGI Server
- [Pytest](https://pytest.org/) - Testing Framework

## 📚 Documentation <a name = "documentation"></a>

- **[ARCHITECTURE.md](docs/ARCHITECTURE.md)** - Architecture decisions and patterns
- **[SERVICES_VS_TOOLS.md](docs/SERVICES_VS_TOOLS.md)** - Hexagonal architecture pattern
- **[TOOL_GUIDELINES.md](docs/TOOL_GUIDELINES.md)** - MCP vs custom tools guide

## ✍️ Authors <a name = "authors"></a>

- Jules Rubin

## Project Structure

```
src/app/
├── components/
│   ├── agents/          # Agent definitions
│   ├── tools/           # Tool implementations
│   └── callbacks/       # Lifecycle hooks
├── services/            # Business logic (framework-independent)
├── config/              # Configuration and constants
├── instructions/        # Jinja2 templates
└── utils/              # Error handling and logging
```
