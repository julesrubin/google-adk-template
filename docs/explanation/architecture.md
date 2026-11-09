# About the architecture

> **ADK 2 (`main`)** · Same page for ADK 1: [`v1`](https://github.com/julesrubin/google-adk-template/blob/v1/docs/explanation/architecture.md) · What differs: [ADK 1 vs ADK 2](adk1-vs-adk2.md)

This template follows a hexagonal layering, adapted to ADK 2's orchestration primitives. This page explains the decisions behind it. The folder tree and import rules are in [Project structure](../reference/project-structure.md).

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
│  Domain (components/agents, nodes, schemas,      │  ADK 2 primitives
│          plugins, callbacks, skills, tools)      │
└─────────────────────────────────────────────────┘
             ↓
┌─────────────────────────────────────────────────┐
│  Infrastructure (config/, utils/, instructions/) │  Settings, logging, errors, prompts
└─────────────────────────────────────────────────┘
```

Dependencies point strictly outward to inward. The rule that matters most is that `services/` never imports `google.adk`: business logic then survives a framework change, can be tested without ADK, and can be reused from a CLI or a job. It is cheap to enforce with a grep in CI. A second consequence is easy to miss: `config/` must not import from `services/` or `components/`, which is why prompt assembly (it needs the `Operation` enum) happens in `subagents.py` and not in `config/constants.py`.

## The root is a graph, not a prompt

The root agent is a `Workflow`: a graph of nodes and edges. The previous generation of this template used one `LlmAgent` with two tools and left the choice of tool to the model. That works, but the routing decision lived in a prompt, there was no typed contract between "what the classifier decided" and "what the specialist received", and nothing was easy to unit-test. In a graph, orchestration is code: legible, testable, and it does not drift with model behaviour. The price is that the flow is rigid; [Choosing workflow patterns](choosing-workflow-patterns.md) discusses when that is the wrong trade.

The same reasoning drives the rule of one responsibility per node: the classifier classifies, the dispatcher routes, the formatter formats. Merging them would put decisions back into prompts.

A cheap deterministic guard belongs in front of an expensive model call. `capture_request` rejects blank or text-less messages before the classifier ever runs, which saves a model call and cannot be fooled by a prompt.

## Discovery, and why the folder name matters

`get_fast_api_app` imports `components/agents/<folder>/agent.py` for each folder and takes the module-level `app` (an `App`), falling back to `root_agent`. Earlier versions of this template's docs described a `{folder}_agent` naming rule; ADK has no such rule. Three consequences follow:

- The folder name must equal the `App` name, otherwise the runner warns. That is why `AGENT_NAME` is not a free setting.
- Subagents live in a sibling `subagents.py`. Discovery only imports `agent.py`, so they are never mistaken for roots.
- Only folders directly under `components/agents/` are discovered; anything else placed there becomes an agent candidate.

`initial_state.json` next to `agent.py` is a development convenience: it seeds sessions created explicitly (the dev UI), not sessions the runner creates on its own.

## Why `App` carries the cross-cutting features

Plugins, context caching, event compaction and resumability apply to the whole agent tree, which is why they sit on the `App` (built by `build_app()` from settings) and not on individual agents. Everything beyond the plugins is off by default: each one changes runtime behaviour, and caching only pays off with large stable prompts.

## Plugins and callbacks

The template deliberately has both, with different jobs. See [Plugins vs. callbacks](plugins-vs-callbacks.md).

## Services and tools

Business logic in `services/`, thin ADK adapters in `components/tools/`. See [Services and tools](services-and-tools.md).

## Typed boundaries

Every node or agent boundary that carries structure is a Pydantic model in `components/schemas/`. The payoff is that bugs surface where they happen: ADK validates function-node parameters from their annotations and a task agent's `finish_task` output against its `output_schema`. The flip side is a trap worth knowing: without an `output_schema`, a task agent returns `{"result": ...}`, which a typed downstream node rejects. The template hit exactly this when its formatter received a raw dict.

## Prompts as templates

Prompts live in files, in two parts, so they are reviewable, testable and cache-friendly. See [Prompts](prompts.md).

## Settings, errors, health

- Settings are environment-driven Pydantic `BaseSettings`, validated at import, so a bad configuration fails at startup and not mid-conversation ([Configuration](../reference/configuration.md)).
- Errors form a small `AppError` hierarchy with HTTP statuses ([Errors](../reference/errors.md)).
- `/health` and `/version` come from ADK. Defining your own is a trap: ADK registers its route first, so a later one is silently shadowed. `test_application.py` fails if ADK ever drops `/health`.

## Testing philosophy

Unit tests cover each layer on its own, but the interesting bugs of an agent live between components: state binding into a node, a typed hand-off, a prompt reaching the model, a pause and resume. So the template runs the real `App` end to end against a scripted fake model. It identifies the calling agent from the request's tools rather than from prompt wording, so rewording a prompt cannot break the tests, and `pyproject.toml` forces it so that no test can reach a real model. What it cannot do is judge model quality; that needs the dev UI or an evaluation harness. Details: [Testing](../reference/testing.md).

## Design principles

1. Dependency direction: outer → inner.
2. Business logic has no ADK imports.
3. Type safety: enums in services, Pydantic on the graph.
4. Explicit over implicit: a `mode` on every subagent, route keys spelled out, prompts in templates.
5. One responsibility per node.
6. Cheap guards before model calls.
