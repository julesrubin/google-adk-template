# CLAUDE.md

Guidance for Claude Code working on this ADK 2.0 agent template.

## Project overview

Production-ready template for **Google ADK 2.0** agents. Reworked from the ADK 1.x template to use the new orchestration primitives:

- `Workflow` (graph of nodes and edges) as the root agent
- Subagent **modes**: `task`, `single_turn`, `chat`
- Function nodes emitting typed `Event`s
- Pydantic `input_schema` / `output_schema` on every structured boundary

The demo domain is intentionally simple (calculator + time service) so the structural patterns stay in focus.

> ADK 2.0 is Beta. When imports or signatures don't match, check <https://adk.dev/api-reference/python/> rather than patching around the error.

## Claude execution policy

### Autonomous (no approval needed)

**Just commands:**
```bash
just install      # uv sync
just api          # dev API server
just format       # ruff format
just lint         # ruff check
just test         # pytest + coverage
just pre-commit   # format + lint + test
just build        # docker build
just run          # docker run
```

**Git:** only when the user explicitly requests it.
**File ops:** edit/create freely. Never delete without approval.

### Requires approval
Direct `uv`, `pytest`, `docker` invocations, any system change, file deletions.

Rationale: `just` is the sanctioned interface for consistency and safety.

## Architecture

### Hexagonal layers

```
Presentation      main.py, application.py         FastAPI + ADK
Application       services/                       pure Python business logic
Domain            components/agents, subagents,   ADK 2.0 primitives
                  nodes, schemas, workflows
Infrastructure    config/, utils/                 settings, logging, errors
```

Dependency direction: outer → inner only. Services must have **no** ADK imports.

### Directory structure

```
src/app/
├── components/
│   ├── agents/
│   │   └── root/
│   │       └── agent.py          # root_agent = Workflow(...)
│   ├── subagents/                # LlmAgents used inside the workflow
│   │   ├── classifier.py         # mode=single_turn
│   │   ├── calculator_agent.py   # mode=task with tool
│   │   └── time_agent.py         # mode=task with tool
│   ├── nodes/                    # function nodes (Python, no LLM)
│   │   ├── dispatcher.py         # Event(route=...)
│   │   └── formatter.py          # final response wrapper
│   ├── schemas/                  # Pydantic I/O
│   │   └── request.py
│   ├── tools/
│   │   ├── custom/               # Python tools
│   │   └── mcp/                  # MCP toolset loaders
│   └── callbacks/
│       ├── before_agent.py
│       ├── after_agent.py
│       └── tool_callbacks.py
├── services/                     # pure Python — no ADK imports
│   ├── calculator_service.py
│   └── time_service.py
├── instructions/                 # Jinja2 + frontmatter
│   ├── templates/
│   └── instructions_manager.py
├── config/
│   ├── settings.py               # Pydantic BaseSettings
│   └── constants.py
├── utils/
│   ├── error.py                  # AppError hierarchy
│   └── logger.py
├── main.py
└── application.py
```

## ADK 2.0 primitives cheat sheet

### `Workflow`

```python
from google.adk import Workflow

root_agent = Workflow(
    name="root_agent",
    edges=[
        ("START", classifier, dispatcher),
        (dispatcher, {
            "MATH":    calculator_agent,
            "TIME":    time_agent,
            "UNKNOWN": apology_node,
        }),
        (calculator_agent, formatter),
        (time_agent, formatter),
        (apology_node, formatter),
    ],
)
```

### Function node

```python
from google.adk import Event

def dispatcher(classification: str) -> Event:
    mapping = {"math": "MATH", "time": "TIME"}
    return Event(route=mapping.get(classification.lower(), "UNKNOWN"))
```

- Emit **exactly one** `Event(output=...)` per execution.
- Use `Event(route=...)` for routing, `Event(message=...)` for user-facing text, `Event(state={...})` for small persistent facts.

### Collaborative subagent

```python
from google.adk import Agent
from pydantic import BaseModel

class MathRequest(BaseModel):
    expression: str

calculator_agent = Agent(
    name="calculator_agent",
    model=settings.MODEL,
    mode="task",                 # auto-returns to parent via complete_task
    input_schema=MathRequest,
    tools=[calculate_tool],
    instruction=CALCULATOR_INSTRUCTION,
)
```

**Mode rules:**

| Mode | User chat | Auto-returns | Can have subagents | Parallelisable |
|---|---|---|---|---|
| `chat` | Yes | No | Yes | No |
| `task` | Clarifying only | Yes | **No** (leaf) | No |
| `single_turn` | No | Yes | Yes | **Yes** |

Pick `task` for workers, `single_turn` for parallel classifiers/formatters, `chat` only for genuinely user-facing or multi-level hierarchy.

### Human-in-the-loop

```python
from google.adk.events import RequestInput

def approval_gate(plan):
    yield RequestInput(
        message="Approve this plan? (yes/no)",
        payload=plan,
        response_schema=str,
    )
```

The workflow pauses; the next edge receives the response.

## Agent discovery

ADK's FastAPI integration scans `components/agents/` for folders containing `agent.py` that export `{folder}_agent`. In 2.0 this variable can be either an `Agent` or a `Workflow`.

**Rules:**
1. Only folders under `components/agents/` are auto-discovered.
2. Each auto-discovered folder must have `agent.py` exporting `{folder}_agent`.
3. Subagents used *inside* a workflow must live **outside** `components/agents/` (this template puts them in `components/subagents/`) so ADK doesn't double-register them.

## Services vs. tools pattern

Same pattern as v1:

**Service** (`services/calculator_service.py`) — pure Python, no ADK imports:

```python
class Operation(str, Enum):
    ADD = "add"
    # ...

def calculate(operation: Operation, a: float, b: float) -> dict:
    return {"result": ..., "operation": operation.value, "a": a, "b": b}
```

**Tool wrapper** (`components/tools/custom/example_tool.py`) — thin ADK adapter:

```python
from google.adk.tools import ToolContext
from app.services.calculator_service import Operation, calculator_client

def calculate(operation: str, a: float, b: float, tool_context: ToolContext) -> dict:
    return calculator_client.calculate(Operation(operation), a, b)
```

Service tests need no ADK. Tool tests mock `ToolContext`.

## Adding components

### A new subagent (used inside the workflow)

1. Create `components/subagents/my_agent.py`:
    ```python
    from google.adk import Agent
    from app.config.settings import settings

    my_agent = Agent(
        name="my_agent",
        model=settings.MODEL,
        mode="task",
        instruction="...",
    )
    ```
2. Import it in the root workflow and wire it into `edges`.

### A new function node

1. Create `components/nodes/my_node.py`:
    ```python
    from google.adk import Event

    def my_node(payload) -> Event:
        return Event(output=transform(payload))
    ```
2. Wire it into `edges`.

### A new tool

1. Add business logic to `services/my_service.py` (pure Python).
2. Add ADK wrapper in `components/tools/custom/my_tool.py` delegating to the service.
3. Give it to whichever subagent needs it.

### A new *top-level* agent (discovered by ADK)

Only if you want a second, independently addressable root:

1. `components/agents/my_agent/__init__.py`
2. `components/agents/my_agent/agent.py` exporting `my_agent = ...`

ADK will register it alongside `root_agent`.

## Config

Pydantic `BaseSettings`. Priority: env > `.env` > defaults. Docker skips `.env` via `DOCKER_ENV`.

Required:
```bash
GOOGLE_GENAI_USE_VERTEXAI=true
GOOGLE_CLOUD_PROJECT=...
GOOGLE_CLOUD_LOCATION=...
```

Defaults you may want to override: `MODEL`, `AGENT_NAME`, `LOG_LEVEL`, `DEBUG`.

## Instructions

Jinja2 + frontmatter via `InstructionsManager.get_instructions("template_name", var=...)`. Separate template per specialist:

- `agent_instruction.j2` — root-ish description (preserved for v1 parity)
- `classifier_instruction.j2` — categorisation agent
- `calculator_instruction.j2` — math specialist
- `time_instruction.j2` — time specialist

## Errors

`AppError` base with enum-mapped HTTP status. Subclasses: `InvalidInputError`, `ConfigurationError`, `InstructionError`, `ToolExecutionError`, `WorkflowError` (new in 2.0 template).

## Testing

- `services/` — fast unit tests, no ADK
- `components/tools/` — mock `ToolContext`
- `components/nodes/` — pure `Event` assertions
- `components/subagents/` — instance/type/mode/schema assertions
- `components/agents/root/` — workflow composition assertions (edge count, node presence)

Test function names use `should_*` style; see `src/test/unit/**`.

## Common pitfalls

1. **Wrong subagent mode** — `task` cannot have subagents. Parallel fan-out needs `single_turn`.
2. **Multiple `Event(output=...)` per node execution** — not allowed. Use dynamic workflows (Chapter 6 in the learning chapters) if you need multi-emit.
3. **`JoinNode` silent stall** — every branch must emit. Always.
4. **Router case sensitivity** — `Event(route="math")` does not match dict key `"MATH"`.
5. **Agent discovery collisions** — keep non-root agents out of `components/agents/`.
6. **Live streaming + graph workflows don't mix.** If you need streaming, use a plain `Agent` or a dynamic workflow.

## MCP usage

Context7 for ADK docs lookup — always verify 2.0 specifics since training data may predate 2.0.
