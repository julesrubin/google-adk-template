# About the architecture

> **ADK 1 (`v1`)** · Same page for ADK 2: [`main`](https://github.com/julesrubin/google-adk-template/blob/main/docs/explanation/architecture.md) · What differs: [ADK 1 vs ADK 2](adk1-vs-adk2.md)

This template follows a hexagonal layering with ADK's framework conventions. This page explains the decisions behind it. The folder tree and import rules are in [Project structure](../reference/project-structure.md).

## Layers

```
┌─────────────────────────────────────────────────┐
│  Presentation (main.py, application.py,         │  FastAPI + ADK
│                routes/, middleware/, models/)    │
└─────────────────────────────────────────────────┘
             ↓
┌─────────────────────────────────────────────────┐
│  Application (services/)                         │  Pure Python business logic
└─────────────────────────────────────────────────┘
             ↓
┌─────────────────────────────────────────────────┐
│  Domain (components/agents, tools, callbacks)    │  ADK agent, tools, hooks
└─────────────────────────────────────────────────┘
             ↓
┌─────────────────────────────────────────────────┐
│  Infrastructure (config/, utils/, instructions/) │  Settings, logging, errors, prompts
└─────────────────────────────────────────────────┘
```

Dependencies point from the outer layers inward. The rule that matters most is that `services/` never imports `google.adk`: business logic then survives a framework change, can be tested without ADK, and can be reused from a CLI or a job. It is cheap to enforce with a grep in CI.

## One agent, two tools

The root is a single `LlmAgent` with two tools (`calculate`, `get_current_time`) and lifecycle callbacks. The model decides, inside its prompt, which tool to call. That keeps the template small and is the right shape for a simple assistant; the price is that the routing decision is a prompt, not code, so it is neither typed nor unit-testable. When the shape of the work is known, or routing must be deterministic, the ADK 2 template replaces this with a graph workflow (see [ADK 1 vs ADK 2](adk1-vs-adk2.md)).

## Discovery

`get_fast_api_app` loads `components/agents/<folder>/agent.py` for each folder and uses a module-level `app` (an `App`) if there is one, otherwise `root_agent`. This template exports `root_agent` from `components/agents/root/agent.py`. There is **no** rule tying the variable name to the folder name: the variable is always `root_agent`, whatever the folder is called (checked against the ADK 1.19 loader). The folder name is what ADK uses as the application name in the dev UI and in URLs (`/apps/root/...`), while the agent's own `name` is `AGENT_NAME`.

## Services and tools

Business logic lives in `services/`; tools are thin ADK adapters. See [Services and tools](services-and-tools.md).

## Callbacks

The agent has four generic logging callbacks: before and after the agent runs, and before and after each tool call. They are passed to the `LlmAgent` and so apply to this agent only. See [Plugins and callbacks](../reference/plugins-and-callbacks.md). This template ships no plugins.

## Prompts as templates

The prompt lives in a Jinja2 file with frontmatter, rendered once at import into `instruction=`. See [Prompts](prompts.md).

## Settings, errors, health

- **Settings** are environment-driven Pydantic `BaseSettings`, validated at import, so a bad configuration fails at startup and not mid-conversation ([Configuration](../reference/configuration.md)). The `.env` file is only loaded outside Docker, so it cannot conflict with a container orchestrator's variables.
- **Errors** form a small `AppError` hierarchy with HTTP statuses ([Errors](../reference/errors.md)). A tool wraps a service's `ValueError` as `ToolExecutionError`.
- **Tool errors abort the run.** ADK propagates an exception raised by a tool, so a failing tool call (for example a division by zero) ends the request with HTTP 500 instead of reaching the model. Nothing in this template handles it; the ADK 2 template adds a plugin that returns the error to the model.
- **`/health` is a custom endpoint** (`application.py`) because ADK 1.19 has none. Later 1.x releases (1.30 and 1.39 do) register their own `/health` and `/version`, and a route registered after ADK's is silently shadowed: if this branch is ever bumped past 1.19, remove the custom route.
- **Sessions are kept in memory** (ADK 1.19's default when no session service is configured), so they are lost when the server restarts.

## Testing philosophy

Unit tests cover each layer on its own: services without ADK, tools with a mocked `ToolContext`, the agent's wiring, settings, errors and the instruction loader. The agent itself is not run end to end in the tests, so nothing checks a real conversation; use the dev UI (`just api`) or an evaluation harness for that. Details: [Testing](../reference/testing.md).

## Design principles

1. Dependency direction: outer → inner.
2. Business logic has no ADK imports.
3. Type safety: enums in services, Pydantic for configuration.
4. One responsibility per layer.
