# ADK 2.0 Agent Template

Production-ready template for building Google ADK 2.0 agents. Opinionated around **graph workflows**, **collaborative agents with modes**, and **typed schemas** — the primitives introduced in ADK 2.0 Beta.

It's the ADK 1.x template reworked for the new orchestration model, not a fresh take on project layout. If you used the v1 template, almost everything here will look familiar; the interesting changes are in `components/agents/root/agent.py` (the root is now a `Workflow`) and its sibling `subagents.py`, plus the new `components/nodes/` and `components/schemas/` directories.

> ⚠️ ADK 2.0 is in Beta. Import paths and signatures may shift before GA. This template pins `google-adk>=2.0.0b1` and uses only the APIs documented in the ADK 2.0 docs. Verify against <https://adk.dev/api-reference/python/> if something fails to import.

## What this template demonstrates

The sample agent routes an incoming user request through a small graph:

```
START
  │
  ▼
classifier  (LlmAgent, mode=single_turn)
  │  emits category ∈ {"math", "time", "unknown"}
  ▼
dispatcher  (function node → Event(route=...))
  │
  ├── "math"    → calculator_agent  (LlmAgent, mode=task, calculate tool)
  ├── "time"    → time_agent        (LlmAgent, mode=task, get_current_time tool)
  └── "unknown" → apology           (function node)
  │
  ▼
formatter   (function node → final user-facing message)
```

Primitives covered:

- `Workflow(edges=[...])` as the root agent
- Typed I/O with Pydantic `input_schema` / `output_schema`
- Conditional routing via `Event(route=...)` + dict edges
- Collaborative agents with `mode="task"` and `mode="single_turn"`
- Function nodes for deterministic (non-LLM) steps
- Tool-layer / service-layer separation preserved from v1
- Callbacks, error hierarchy, Jinja2 instructions, logging — unchanged from v1

## Getting started

### Prerequisites

- Python 3.12+
- [UV](https://github.com/astral-sh/uv)
- Google Cloud Project with Vertex AI enabled (or a Gemini API key for non-Vertex)

### Install

```bash
just install
cp .env.example .env
# Edit .env with your GCP project details
```

Required env vars:

```bash
GOOGLE_GENAI_USE_VERTEXAI=true
GOOGLE_CLOUD_PROJECT=your-gcp-project
GOOGLE_CLOUD_LOCATION=us-central1
```

### Run

```bash
just api     # FastAPI + ADK dev UI with hot reload
```

Endpoints:
- Web UI:      http://127.0.0.1:8000
- API docs:    http://127.0.0.1:8000/docs
- Health:      http://127.0.0.1:8000/health

### Test

```bash
just test
```

### Build & run in Docker

```bash
just build
just run
```

## Project structure

```
src/app/
├── components/
│   ├── agents/
│   │   └── root/
│   │       ├── agent.py      # root_agent = Workflow(...)   ← new in 2.0
│   │       └── subagents.py  # classifier + calculator + time LlmAgents, wired into the workflow
│   ├── nodes/                # deterministic (non-LLM) function nodes
│   │   ├── dispatcher.py     # emits Event(route=...)
│   │   └── formatter.py      # final user-facing wrapper
│   ├── schemas/              # Pydantic I/O between nodes
│   ├── tools/                # unchanged from v1
│   └── callbacks/            # unchanged from v1
├── services/                 # pure-Python business logic (framework-independent)
├── config/                   # Pydantic settings + constants
├── instructions/             # Jinja2 templates with frontmatter
├── utils/                    # error hierarchy, logging filter
├── models/                   # API-layer Pydantic DTOs (FastAPI request/response)
├── routes/                   # custom FastAPI endpoints (ADK auto-wires its own)
└── middleware/               # FastAPI middleware
```

`models/` / `routes/` / `middleware/` ship empty — they're the **API surface** scaffolding (FastAPI request/response DTOs, custom endpoints, HTTP middleware). Don't confuse them with `components/schemas/`, which holds the **ADK node I/O** Pydantic types used inside the workflow.

### Why not one big `LlmAgent`?

In ADK 1 the template used a single `LlmAgent` with two tools and relied on the model to pick the right one. That works, but:

- The routing decision was inside a prompt, not in code.
- There was no typed contract between "what the classifier decided" and "what the specialist received".
- Parallelism and explicit fan-out weren't first-class.

ADK 2.0's graph `Workflow` turns the orchestration into something you can draw on a whiteboard and unit-test. The specialists keep their prompts and tools; only the "who runs when and why" moves out of the prompt.

## Upgrading from the v1 template

See [`docs/ADK2_MIGRATION.md`](docs/ADK2_MIGRATION.md). The short version:

| v1 template idiom | v2 template idiom |
|---|---|
| `root_agent = LlmAgent(..., tools=[...])` | `root_agent = Workflow(edges=[...])` with subagents and function nodes |
| `SequentialAgent([...])` / `ParallelAgent([...])` | `Workflow(edges=[...])` / fan-out edges + `JoinNode` |
| Prompt-driven routing | Function node returning `Event(route=...)` |
| Implicit output schema in prompt | Pydantic `output_schema=...` on the agent |
| `SubAgent` + `transfer_to_agent` | `sub_agents=[...]` with `mode="task"` / `"single_turn"` |

Services, tools, callbacks, config, instructions, error handling, tests, and Docker layout are unchanged.

## Documentation

- **[ARCHITECTURE.md](docs/ARCHITECTURE.md)** — hexagonal layering with ADK 2.0 primitives mapped in
- **[WORKFLOW_PATTERNS.md](docs/WORKFLOW_PATTERNS.md)** — graph vs. dynamic vs. collaborative, with decision table
- **[ADK2_MIGRATION.md](docs/ADK2_MIGRATION.md)** — migration map from the v1 template
- **[SERVICES_VS_TOOLS.md](docs/SERVICES_VS_TOOLS.md)** — hexagonal separation pattern
- **[TOOL_GUIDELINES.md](docs/TOOL_GUIDELINES.md)** — MCP vs. custom tools

## Built on

- [Google ADK 2.0](https://adk.dev/2.0/) — Agent Development Kit (Beta)
- [FastAPI](https://fastapi.tiangolo.com/) — web framework
- [Pydantic](https://pydantic.dev/) — typed schemas
- [Uvicorn / Gunicorn](https://www.uvicorn.org/) — ASGI server
- [Pytest](https://pytest.org/) — testing
