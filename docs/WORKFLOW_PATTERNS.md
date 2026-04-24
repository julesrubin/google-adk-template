# Workflow patterns

A practical guide to the ADK 2.0 orchestration primitives and when to reach for each.

## TL;DR decision table

| Situation | Primitive |
|---|---|
| Fixed pipeline of 2+ steps | `Workflow(edges=[("START", a, b, c)])` |
| Conditional branching (few known branches) | Router function node + dict edge |
| Parallel fan-out to a known set of workers | Workflow edges into a `JoinNode` |
| Parallel fan-out over a dynamic list | Dynamic `@node` workflow + `asyncio.gather` |
| Retry/iterate-until-satisfied loop | Dynamic workflow with a Python `while` |
| LLM picks the specialist at runtime | Coordinator agent with `sub_agents=[...]` |
| Worker that answers once and returns | Subagent with `mode="task"` |
| Parallelisable worker (pure fn) | Subagent with `mode="single_turn"` |
| Long interactive sub-conversation | Subagent with `mode="chat"` |
| Wait for human input | `yield RequestInput(...)` |

## Graph workflows

The template's root agent is a graph workflow:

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

### Node types

| Node type | Form | When to use |
|---|---|---|
| `LlmAgent` | `LlmAgent(..., mode="task"|"single_turn"|"chat")` | Reasoning, tool use |
| Function node | plain Python fn returning `Event` | Deterministic steps |
| `JoinNode` | `JoinNode(name=...)` | Merging parallel branches |
| Nested `Workflow` | another `Workflow(...)` | Encapsulating a subgraph |

### Edge forms

```python
# Sequential
("START", a, b, c)

# Router (pivot → dict of branches)
(pivot, {"KEY_A": branch_a, "KEY_B": branch_b})

# Convergence
(a, join)
(b, join)
(c, join)
(join, final)
```

### Rules that bite

- **One `Event(output=...)` per function node execution.** Yielding two will fail.
- **Router keys are case-sensitive.** `Event(route="math")` ≠ dict key `"MATH"`.
- **`JoinNode` stalls if any upstream branch doesn't emit.** Defensive emissions required.
- **Graph workflows are incompatible with live streaming.** Noted in the ADK 2.0 docs.

## Collaborative agents (coordinator + subagents)

When the "which specialist should handle this?" decision is genuinely LLM-driven, prefer a coordinator:

```python
coordinator = LlmAgent(
    name="coordinator",
    model=settings.MODEL,
    sub_agents=[flint, rook, sparrow],
    instruction="Dispatch to the right detective; summarise findings.",
)
```

Registering `sub_agents=[...]` makes ADK auto-inject `request_task_<name>` tools on the coordinator. Each call runs in an isolated branch session and auto-returns when the subagent calls `complete_task` (if `mode="task"`) or returns immediately (if `mode="single_turn"`).

### Mode cheat sheet

| Mode | User chat? | Auto-returns? | Can have subagents? | Parallelisable? |
|---|---|---|---|---|
| `chat` | Yes | No | Yes | No |
| `task` | Clarifying only | Yes | **No** (leaf) | No |
| `single_turn` | No | Yes | Yes | **Yes** |

**Mistakes to avoid:**

- Giving a `task`-mode agent its own `sub_agents` — not supported.
- Expecting parallel fan-out from `task`-mode subagents — only `single_turn` parallelises cleanly.
- Forgetting `mode=` on a subagent — the default (`chat`) is often wrong.

## Dynamic workflows

For loop-shaped or data-driven-parallel orchestration, use the dynamic API:

```python
from google.adk import Context, node

@node(rerun_on_resume=True)
async def editorial(ctx: Context, request: str) -> str:
    draft = await ctx.run_node(drafter, request)
    review = await ctx.run_node(reviewer, draft)
    while review.findings:
        draft = await ctx.run_node(revise, {"draft": draft, "findings": review.findings})
        review = await ctx.run_node(reviewer, draft)
    return draft
```

Key rules:

- Every orchestrator node must have `rerun_on_resume=True`.
- Only `await ctx.run_node(...)` calls are checkpointed — direct function calls aren't tracked.
- Always cap loops with a max-iterations guard.
- Parallel fan-out uses vanilla `asyncio.gather(*[ctx.run_node(...) for ...])`.

The template ships a graph workflow as `root_agent`; if your use case is loop-shaped, swap the root for a dynamic workflow instead.

## Composing patterns

You can — and usually should — compose primitives:

- A graph workflow can include a dynamic workflow as a node.
- A coordinator can live inside a graph workflow.
- A dynamic workflow can call `ctx.run_node(graph_workflow, ...)`.

Pick the primitive per section of your agent, not per project.

## Human-in-the-loop

Both graph and dynamic workflows pause cleanly with:

```python
from google.adk.events import RequestInput

def ask_for_approval(plan):
    yield RequestInput(
        message="Approve? (yes/no)",
        payload=plan,
        response_schema=str,
    )
```

The next edge (or the `await ctx.run_node(...)` caller, in dynamic workflows) receives the human reply as its input. `response_schema` is a hint — it does **not** coerce the reply. Parse it yourself.

## When NOT to use a graph workflow

- The agent is genuinely conversational, driven turn-by-turn by the user.
- The flow is trivial (one LLM + two tools). Just use an `Agent`.
- You need Live Streaming — graph workflows aren't supported there.
