# Workflow rules

> **ADK 2 only (`main`).** ADK 1 has no equivalent: see [ADK 1 vs ADK 2](../explanation/adk1-vs-adk2.md).

Lookup for the graph primitives used by the root `Workflow`. For why the demo graph looks the way it does, see [Choosing workflow patterns](../explanation/choosing-workflow-patterns.md).

## Imports

```python
from google.adk import Workflow, Event, Context
from google.adk.workflow import START, DEFAULT_ROUTE, JoinNode, node, FunctionNode, RetryConfig
```

`START` is **not** exported by `google.adk`. The string `"START"` is accepted as an alias.

## Node types

| Node type | Form | Notes |
|---|---|---|
| `LlmAgent` | `LlmAgent(..., mode="task"\|"single_turn"\|"chat")` | Reasoning, tool use |
| Function node | plain function returning `Event` (or a value) | Deterministic step; wrapped in `FunctionNode` automatically |
| `JoinNode` | `JoinNode(name=...)` | Merges parallel branches |
| Nested `Workflow` | `Workflow(...)` | Encapsulates a subgraph |

## Edge forms

```python
(START, a, b, c)                                           # sequential
(START, a, (b, c))                                         # parallel fan-out
(pivot, {"key_a": branch_a, "key_b": branch_b})            # router
(pivot, {"key_a": branch_a, DEFAULT_ROUTE: fallback})      # router with fallback
(a, join); (b, join); (join, final)                        # convergence
```

A routing-dict value may itself be a tuple (fan-out on that route).

## Function-node parameters

| Parameter | Receives |
|---|---|
| `node_input` | The predecessor's output |
| `ctx` (or any parameter annotated `Context`) | The workflow `Context` |
| any other name | `ctx.state[<name>]`; a missing key without a default raises `WorkflowDataError` before the body runs |

Annotated parameters are validated and coerced with Pydantic (raw `Content` → `str`, dict → model).

## `Event` fields

| Field | Effect |
|---|---|
| `output=` | Passed to the successor. **One per node execution.** |
| `route=` | Selects the matching key of a routing dict |
| `message=` | User-facing content (what the Web UI renders) |
| `state={...}` | State delta persisted with the event |

## Agent modes

| Mode | User chat | Auto-returns | Can have subagents | Parallelisable |
|---|---|---|---|---|
| `chat` | Yes | No | Yes | No |
| `task` | Clarifying questions only | Yes (`finish_task`) | **No** (leaf) | No |
| `single_turn` | No | Yes | Yes | **Yes** |

- A `task` agent ends by calling the built-in `finish_task` tool; its output is validated against `output_schema`. Default (no schema): `{"result": "<text>"}`.
- A `single_turn` agent does not see earlier turns (`include_contents="none"`).
- Declare `mode` explicitly on every subagent.

## Rules that bite

- One `Event(output=...)` per function node execution.
- Route keys are case-sensitive (`"math"` ≠ `"MATH"`).
- A route with no matching edge ends that branch silently unless the dict has `DEFAULT_ROUTE`. Always emit a route on a node that feeds a routing dict.
- A function-node parameter name and the state key it reads must stay identical (`test_capture_request.py` checks the template's pair).
- A task agent returns `{"result": ...}` unless it has an `output_schema`; typed downstream nodes need one.
- A failed node runs again on resume (ADK ≥ 2.9): keep side effects idempotent.
- `SequentialAgent` / `ParallelAgent` / `LoopAgent` are rejected inside a `Workflow` (ADK ≥ 2.5).
- A `JoinNode` stalls if an upstream branch doesn't emit.
- Several terminal nodes that each produce output fail the run; join parallel branches first.
- Graph workflows are incompatible with live streaming.
- A `task` agent cannot have subagents.

## Per-node options

| Option | Where | Effect |
|---|---|---|
| `rerun_on_resume=True` | `@node`, `FunctionNode` | Node reruns after an interrupt (mandatory with `require_confirmation`) |
| `retry_config=RetryConfig(max_attempts=n)` | `@node`, `FunctionNode` | Retry policy |
| `timeout=<seconds>` | `@node`, `FunctionNode` | Cancel and fail with `NodeTimeoutError` |
| `require_confirmation=bool \| callable` | `@node`, `FunctionNode` | Pause for user approval ([how-to](../how-to/require-human-approval.md)) |
| `max_concurrency=n` | `Workflow(...)` | Cap on graph-scheduled nodes running at once |

## Decision table

| Situation | Primitive |
|---|---|
| Fixed pipeline of 2+ steps | `Workflow(edges=[(START, a, b, c)])` |
| Conditional branching, few known branches | Router function node + dict edge |
| Parallel fan-out to known workers | Edges into a `JoinNode` |
| Parallel fan-out over a dynamic list | Dynamic `@node` + `asyncio.gather` |
| Retry / iterate-until-satisfied loop | Dynamic workflow with a Python `while` |
| LLM picks the specialist at runtime | Coordinator `LlmAgent` with `sub_agents=[...]` |
| Worker that answers once and returns | `mode="task"` |
| Parallelisable pure worker | `mode="single_turn"` |
| Long interactive sub-conversation | `mode="chat"` |
| Wait for human input | `yield RequestInput(...)` or `require_confirmation` |
