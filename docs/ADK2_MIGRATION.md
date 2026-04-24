# Migrating from the ADK 1 template to this one

Side-by-side map for porting code between the two templates. Most of the project survives the jump; the interesting changes are concentrated in `components/agents/root/agent.py`, its sibling `subagents.py`, and the new `components/nodes/` and `components/schemas/` directories.

## What stays the same

| File / concept | Status |
|---|---|
| `src/app/main.py`, `application.py` | Unchanged — `get_fast_api_app` still discovers `root_agent` |
| `services/` | Unchanged — pure Python business logic |
| `components/tools/custom/*` | Unchanged — `FunctionTool` wrappers still work |
| `components/callbacks/*` | Unchanged — before/after agent + tool callbacks |
| `instructions/` (Jinja2 + frontmatter) | Unchanged mechanism |
| `utils/error.py`, `utils/logger.py` | Unchanged (added `WorkflowError`) |
| `config/settings.py` | Unchanged |
| Dockerfile, justfile, start_server.sh | Unchanged except image name |

## What changes

### 1. The root agent

```diff
- from google.adk.agents import LlmAgent
-
- root_agent = LlmAgent(
-     name=settings.AGENT_NAME,
-     model=settings.MODEL,
-     instruction=SINGLE_AGENT_INSTRUCTION,
-     tools=[calculate_tool, get_current_time_tool],
-     before_agent_callback=log_agent_start,
-     after_agent_callback=log_agent_end,
-     before_tool_callback=log_before_tool,
-     after_tool_callback=log_after_tool,
- )
+ from google.adk import Workflow
+
+ root_agent = Workflow(
+     name=settings.AGENT_NAME,
+     edges=[
+         ("START", classifier, dispatcher),
+         (dispatcher, {
+             "MATH":    calculator_agent,
+             "TIME":    time_agent,
+             "UNKNOWN": apology_node,
+         }),
+         (calculator_agent, formatter),
+         (time_agent, formatter),
+         (apology_node, formatter),
+     ],
+ )
```

The prompt-driven "decide which tool to call" is replaced by a function-node dispatcher that emits `Event(route=...)`.

### 2. Agents become subagents with explicit modes

```diff
- from google.adk.agents import LlmAgent
- agent = LlmAgent(name="calc", tools=[calculate_tool], instruction=...)
+ from google.adk.agents import LlmAgent
+ calculator_agent = LlmAgent(
+     name="calculator_agent",
+     mode="task",                  # auto-returns to parent
+     tools=[calculate_tool],
+     description=CALCULATOR_DESCRIPTION,
+     instruction=CALCULATOR_INSTRUCTION,
+ )
```

Every subagent gets an explicit `mode`. Pick `task` for workers, `single_turn` for parallelisable pure-function agents, `chat` only for user-facing.

### 3. New `subagents.py` file next to the root workflow

The v1 template put every agent under `components/agents/`. In v2, only *discoverable* root agents go there. ADK's discovery only reads `agent.py`, so subagents used inside the workflow are defined in the sibling `components/agents/root/subagents.py` — colocated with the workflow they belong to, but out of reach of auto-discovery.

### 4. Function nodes (new)

A dedicated place for non-LLM steps:

```python
# components/nodes/dispatcher.py
from google.adk import Event

def dispatcher(classification):
    mapping = {"math": "MATH", "time": "TIME"}
    return Event(route=mapping.get(classification.category, "UNKNOWN"))
```

Before v2, equivalent logic was either a tool or embedded in a prompt. Function nodes make the deterministic path first-class.

### 5. Pydantic schemas on nodes

Agents and nodes with structured I/O declare Pydantic models:

```python
class Classification(BaseModel):
    category: Literal["math", "time", "unknown"]

classifier = LlmAgent(
    ...,
    mode="single_turn",
    output_schema=Classification,   # NEW — runtime validates
)
```

Downstream nodes receive the parsed object, not a string.

## Porting checklist

When converting an existing v1 agent to v2:

1. **List every `SequentialAgent` / `ParallelAgent` / `LoopAgent`.** Each one becomes a `Workflow` (or a dynamic workflow if it's loop-shaped).
2. **Grep for `transfer_to_agent`.** Each call is either a `task` subagent (auto-return) or a `chat` subagent (explicit transfer back).
3. **Find every "decide which tool to call" prompt.** Replace with a classifier agent + dispatcher function node.
4. **Find every implicit JSON output contract in a prompt.** Formalise as a Pydantic `output_schema`.
5. **Find every "ask the user to confirm" tool.** Replace with `yield RequestInput(...)`.
6. **Move non-root agents out of `components/agents/`** into a sibling `subagents.py` next to the workflow's `agent.py` (e.g. `components/agents/root/subagents.py`) so they sit with the workflow that composes them but dodge auto-discovery.
7. **Add `mode=` to every subagent** — no default.
8. **Test the `Workflow` composition** (edge count, node presence) instead of an `LlmAgent`'s tool list.

## What's incompatible

- **Live streaming + graph workflows** — can't mix. If streaming is required, keep that agent as a plain `Agent` or use a dynamic workflow.
- **`task`-mode agents with subagents** — not supported. Use `chat` for that layer or promote to a nested `Workflow`.
- **Multiple `Event(output=...)` emissions per function node** — use dynamic workflows if you need multi-emit.

## What stays beta

ADK 2.0 is Beta. Before GA, expect:

- Some import paths may move (`google.adk.events.RequestInput`, `google.adk.workflow.JoinNode` are the most movable).
- Method signatures on `Context` (dynamic workflows) may tighten.
- Discovery rules for workflow-as-root-agent are stable in the docs but verify if behaviour changes.

Pin `google-adk>=2.0.0b1` and pay attention to release notes; don't loosen the pin until GA.
