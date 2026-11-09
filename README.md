# ADK 2.0 Agent Template

Production-ready template for building Google ADK 2.x agents. Opinionated around **graph workflows**, **collaborative agents with modes**, **typed schemas**, **two-part prompts** (static + dynamic) and **conversation guardrails**.

> Targets **google-adk 2.13** (`>=2.13,<3`). `EventsCompactionConfig` and `ResumabilityConfig` are still experimental upstream and are off by default. If something fails to import, check <https://adk.dev/api-reference/python/> or the installed package.

## What this template demonstrates

The sample agent routes a user request through a small graph:

```
START
  │
  ▼
capture_request  (function node → saves the user text in state)
  │
  ├── "empty"     → apology        (blank message: no LLM call)
  └── "has_text"
        │
        ▼
      classifier   (LlmAgent, mode=single_turn → category)
        │
        ▼
      dispatcher   (function node → Event(route=category))
        │
        ├── "math"        → calculator_agent  (LlmAgent, mode=task, calculate tool)
        ├── "time"        → time_agent        (LlmAgent, mode=task, time tool + skill)
        └── DEFAULT_ROUTE → apology           (function node)
        │
        ▼
      formatter    (function node → final user-facing message)
```

Around the graph, the `App` carries whole-app plugins (tool-error recovery, turn and token limits) and opt-in context caching, compaction and resumability; each agent has its own callbacks.

## Quick start

```bash
just install
cp .env.example .env      # set GOOGLE_CLOUD_PROJECT and GOOGLE_CLOUD_LOCATION=global
just api                  # FastAPI + ADK dev UI at http://127.0.0.1:8000
just test                 # no network: scripted fake model
just build && just run    # Docker
```

New here? Follow the [getting-started tutorial](docs/tutorials/getting-started.md). Every environment variable is in [Configuration](docs/reference/configuration.md); `/health` and `/version` are provided by ADK.

## Documentation

The docs follow the [Diátaxis](https://diataxis.fr/) method; see the [documentation index](docs/README.md).

| You want to… | Read |
|---|---|
| Learn by doing | [Tutorial: getting started](docs/tutorials/getting-started.md) |
| Do a task (add an agent, a tool, a prompt, a plugin…) | [How-to guides](docs/README.md#how-to-guides) |
| Look something up (settings, structure, rules, errors, tests) | [Reference](docs/README.md#reference) |
| Understand the design | [Explanation](docs/README.md#explanation) |
| See what changed | [Changelog](docs/CHANGELOG.md) |
| Contribute | [CONTRIBUTING](CONTRIBUTING.md) |

## Known limitations of the demo

- **Sessions live in a local SQLite file** (`components/agents/<agent>/.adk/session.db`, git-ignored): fine for development, ephemeral in containers and not shared between replicas. Configure ADK's session/artifact service URIs before deploying for real.
- **The dev web UI is always enabled** (`web=True` in `application.py`).
- **Follow-up messages are classified in isolation**: see [About workflow patterns](docs/explanation/choosing-workflow-patterns.md#known-limitations-of-the-demo-graph).

## Built on

[Google ADK 2.x](https://adk.dev/) · [FastAPI](https://fastapi.tiangolo.com/) · [Pydantic](https://pydantic.dev/) · [Uvicorn/Gunicorn](https://www.uvicorn.org/) · [Pytest](https://pytest.org/)
