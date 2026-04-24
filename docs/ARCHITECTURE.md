# Architecture

This template follows hexagonal architecture with clear layer separation, adapted for ADK 2.0's new orchestration primitives.

## Layer structure

```
┌─────────────────────────────────────────────────┐
│  Presentation (main.py, application.py)         │  FastAPI + ADK
└─────────────────────────────────────────────────┘
             ↓
┌─────────────────────────────────────────────────┐
│  Application (services/)                         │  Pure Python business logic
└─────────────────────────────────────────────────┘
             ↓
┌─────────────────────────────────────────────────┐
│  Domain (components/agents with its root         │  ADK 2.0 primitives
│          workflow + subagents.py sibling,        │
│          components/nodes, components/schemas)   │
└─────────────────────────────────────────────────┘
             ↓
┌─────────────────────────────────────────────────┐
│  Infrastructure (config/, utils/)                │  Configuration, logging, errors
└─────────────────────────────────────────────────┘
```

**Dependency direction is strictly outer → inner.** `services/` has no ADK imports; that's enforceable by lint or by a simple grep in CI.

## Key decisions

### 1. `Workflow` as the root agent

The top-level export `root_agent` is an ADK 2.0 `Workflow`, not an `LlmAgent`. The `Workflow` explicitly defines the flow of the agent as a graph of nodes and edges.

**Why:** orchestration logic is code, not a prompt. It's unit-testable, legible, and doesn't drift with model behaviour.

### 2. Component-based organisation with subagents colocated next to the workflow

```
components/
├── agents/
│   └── root/
│       ├── agent.py        # root_agent = Workflow(...)   (auto-discovered)
│       └── subagents.py    # LlmAgents wired into the workflow (NOT auto-discovered)
├── nodes/          # deterministic function nodes
├── schemas/        # Pydantic I/O between nodes
├── tools/          # custom + MCP
└── callbacks/      # lifecycle hooks
```

**Why:** ADK's filesystem-based discovery only reads `agent.py` files in each `components/agents/*/` folder and looks for a `{folder}_agent` export. Putting subagents in a sibling `subagents.py` keeps them colocated with the workflow that uses them without triggering re-registration.

### 3. Services layer separation

Business logic lives in `services/`, ADK adapters in `tools/`. Unchanged from the v1 template — graph workflows don't change this seam.

**Benefits:**
- Framework-independent business logic
- Testable without ADK overhead
- Reusable across contexts (CLI, background jobs)

### 4. Pydantic schemas on every structured boundary

Any node output consumed by a downstream LLM agent defines a `BaseModel`. The classifier's `output_schema=Classification` is validated by the runtime before `dispatcher` ever sees the value.

**Why:** turns string-passing between nodes into typed-passing. Fewer parse bugs. Clearer tests.

### 5. Pydantic settings

Environment-driven configuration with type safety and validation. Unchanged from v1.

### 6. Jinja2 instructions

One template per specialist prompt (`classifier_instruction.j2`, `calculator_instruction.j2`, `time_instruction.j2`). Frontmatter for metadata. Unchanged from v1 in mechanism, just split by specialist.

### 7. Error hierarchy

`AppError` base with auto HTTP mapping. Added `WorkflowError` (code `2001`) for orchestration failures that aren't tool or input errors.

## File organisation

### Root workflow

```
components/agents/root/
├── __init__.py
├── agent.py        # root_agent = Workflow(...)
└── subagents.py    # classifier, calculator_agent, time_agent (LlmAgents)
```

**Critical:** the module-level variable MUST be named `root_agent` (matches the parent folder) for ADK auto-discovery. Discovery only reads `agent.py`, so `subagents.py` is loaded transitively when `agent.py` imports from it — the LlmAgents defined there are never treated as independent root agents.

### Function nodes (not auto-discovered)

```
components/nodes/
├── __init__.py
├── dispatcher.py   # Event(route=...)
├── apology.py      # canned UNKNOWN branch
└── formatter.py    # final Event(message=...)
```

### Schemas

```
components/schemas/
├── __init__.py
└── request.py      # Classification, FinalResponse
```

## Configuration flow

1. Environment variables (highest priority)
2. `.env` file (auto-loaded when `DOCKER_ENV` is not set)
3. Defaults in `settings.py`

## Testing strategy

| Layer | Test style | Speed | Notes |
|---|---|---|---|
| `services/` | Pure unit | Fast | No ADK imports |
| `components/nodes/` | Pure unit | Fast | Direct `Event` assertions |
| `components/tools/` | Integration | Fast | Mock `ToolContext` via fixture |
| `components/agents/root/subagents.py` | Instance/type | Fast | Assert mode, schema, tools |
| `components/agents/root/` | Composition | Fast | Assert workflow shape, edges, nodes |

End-to-end "actually run the agent" tests are intentionally out of scope for unit tests — use ADK's dev UI (`just api`) or an eval harness.

## Design principles

1. **Dependency direction:** outer → inner.
2. **Framework independence:** business logic has no ADK imports.
3. **Type safety:** enums in services, Pydantic everywhere on the graph.
4. **Explicit over implicit:** mode on every subagent, route keys spelled out in dict edges, no "the prompt will figure it out".
5. **One responsibility per node:** classifier classifies, dispatcher routes, formatter formats. Don't merge them.
