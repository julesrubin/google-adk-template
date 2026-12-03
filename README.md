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

# ADK 1 Agent Template

> **This is the ADK 1 template** (the `v1` branch), frozen on `google-adk>=1.19.0` and maintained for fixes only. New projects should start from [`main`](https://github.com/julesrubin/google-adk-template/tree/main), the ADK 2 template. See [ADK 1 vs ADK 2](docs/explanation/adk1-vs-adk2.md).

Production-ready template for building Google ADK agents with clean architecture and best practices: a single `LlmAgent` with tools, a services layer, typed settings, lifecycle callbacks, and Docker deployment.

## Versions

This repository keeps two versions of the template, the way ADK keeps 1.x and 2.x side by side:

| Branch | ADK | Status |
|---|---|---|
| [`main`](https://github.com/julesrubin/google-adk-template/tree/main) | 2.x (`google-adk>=2.14,<3`) | Default; all new work |
| **`v1`** (this branch) | 1.x, frozen on `google-adk>=1.19.0` | Maintenance only |

To start from ADK 1, use "Use this template" with *Include all branches*, or `git checkout v1`.

## What this template demonstrates

One agent that picks its own tools:

```
user message
   │
   ▼
root_agent   (LlmAgent, instruction rendered from agent_instruction.j2)
   │   callbacks: before/after agent, before/after tool
   ├── calculate(operation, a, b)     → services/calculator_service
   └── get_current_time(timezone)     → services/time_service
   │
   ▼
answer
```

| Capability | Where | Read more |
|---|---|---|
| A single `LlmAgent` with tools and lifecycle callbacks | `components/agents/root/`, `components/callbacks/` | [About the architecture](docs/explanation/architecture.md) |
| Services / tools separation, enums at the boundary | `services/`, `components/tools/` | [About services and tools](docs/explanation/services-and-tools.md) |
| Jinja2 prompt with frontmatter | `instructions/` | [About prompts](docs/explanation/prompts.md) |
| Environment-driven Pydantic settings, `AppError` hierarchy | `config/`, `utils/` | [Configuration](docs/reference/configuration.md), [Errors](docs/reference/errors.md) |
| 159 unit tests at 83% coverage, no network | `src/test/unit/` | [Testing](docs/reference/testing.md) |

## Quick start

```bash
just install
cp .env.example .env      # set GOOGLE_CLOUD_PROJECT and GOOGLE_CLOUD_LOCATION
just api                  # FastAPI + ADK dev UI at http://127.0.0.1:8000
just test                 # no network
just build && just run    # Docker
```

New here? Follow the [getting-started tutorial](docs/tutorials/getting-started.md). Every environment variable is in [Configuration](docs/reference/configuration.md).

## Documentation

The docs follow the [Diátaxis](https://diataxis.fr/) method; see the [documentation index](docs/README.md).

| You want to… | Read |
|---|---|
| Learn by doing | [Tutorial: getting started](docs/tutorials/getting-started.md) |
| Do a task (add a tool, a prompt, a callback…) | [How-to guides](docs/README.md#how-to-guides) |
| Look something up (settings, structure, errors, tests) | [Reference](docs/README.md#reference) |
| Understand the design | [Explanation](docs/README.md#explanation) |
| Compare ADK 1 and ADK 2 | [ADK 1 vs ADK 2](docs/explanation/adk1-vs-adk2.md) |
| Contribute | [CONTRIBUTING](CONTRIBUTING.md) |

## Known limitations of the demo

- **A failing tool aborts the request.** ADK propagates an exception raised by a tool, so for example a division by zero ends the run with HTTP 500 instead of reaching the model ([About services and tools](docs/explanation/services-and-tools.md#tool-errors)). The ADK 2 template recovers from tool errors.
- **The time tool returns UTC time** labelled with whatever timezone was requested, and accepts any name. It is a documented simplification.
- **Sessions are kept in memory** (ADK 1.19's default) and are lost when the server restarts; the dev web UI is always enabled (`web=True` in `application.py`).
- **`/health` is a custom endpoint** because ADK 1.19 has none. Later 1.x releases register their own, which would shadow it: remove the custom route if this branch is bumped ([About the architecture](docs/explanation/architecture.md#settings-errors-health)).
- **The prompt is read once**, at startup: restart the server after editing it.
- **Tests never run the agent**, so a real conversation is not covered; try it in the dev UI.

## Authors

- Jules Rubin: original template (ADK 1)
- Valentin Cordonnier: ADK 2 template

## Built on

[Google ADK](https://github.com/google/adk-python) · [FastAPI](https://fastapi.tiangolo.com/) · [Pydantic](https://pydantic.dev/) · [Uvicorn/Gunicorn](https://www.uvicorn.org/) · [Pytest](https://pytest.org/)
