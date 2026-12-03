# About workflow patterns

> **ADK 2 only (`main`).** ADK 1 has no equivalent: see [ADK 1 vs ADK 2](adk1-vs-adk2.md).

ADK 2 offers several orchestration primitives. This page discusses when to reach for each and what the demo graph chooses. The lookup tables (node types, edge forms, modes, pitfalls) are in [Workflow rules](../reference/workflow-rules.md).

## The demo graph

The root is a graph workflow:

```python
root_agent = Workflow(
    name="template_agent",
    edges=[
        # blank messages skip the LLM entirely
        (START, capture_request, {"has_text": classifier, "empty": apology_node}),
        (classifier, dispatcher),
        (dispatcher, {
            "math":        calculator_agent,
            "time":        time_agent,
            DEFAULT_ROUTE: apology_node,
        }),
        (calculator_agent, formatter),
        (time_agent, formatter),
        (apology_node, formatter),
    ],
)
```

The README has the diagram. The routing decision is code (a function node reading a typed classification), the specialists keep their prompts and tools, and every branch converges on one formatter. The routing dict keys are the classifier's category values, with `DEFAULT_ROUTE` catching anything unrecognised; a route that matches no edge would otherwise end its branch silently.

## Graph, coordinator or dynamic workflow?

**A graph** fits when the shape of the work is known: a fixed pipeline, a few known branches, parallel fan-out to known workers. Everything is declared in the edge list, so it can be drawn, validated at construction and unit-tested. Parallelism falls out of the structure.

**A coordinator** (an `LlmAgent` with `sub_agents=[...]`) fits when "which specialist should handle this?" is genuinely a judgement the model should make at runtime. ADK injects a `request_task_<name>` tool per subagent; each call runs in an isolated branch and returns when the subagent calls `finish_task` (`task` mode) or immediately (`single_turn`). You trade predictability for flexibility: the routing is back in a prompt.

**A dynamic workflow** fits loop-shaped or data-driven work: iterate until a reviewer is satisfied, or fan out over a list whose length is only known at runtime.

```python
@node(rerun_on_resume=True)
async def editorial(ctx: Context, request: str) -> str:
    draft = await ctx.run_node(drafter, request)
    review = await ctx.run_node(reviewer, draft)
    while review.findings:
        draft = await ctx.run_node(revise, {"draft": draft, "findings": review.findings})
        review = await ctx.run_node(reviewer, draft)
    return draft
```

Orchestrator nodes need `rerun_on_resume=True`; only `await ctx.run_node(...)` calls are checkpointed; always cap loops with a maximum; parallel fan-out is plain `asyncio.gather` over `ctx.run_node(...)`.

You can, and usually should, compose them: a graph can include a dynamic workflow as a node, a coordinator can live inside a graph, a dynamic workflow can call `ctx.run_node(graph_workflow, ...)`. Pick the primitive per section of the agent, not per project.

## Choosing a mode

- `task` for a worker that answers once and returns, possibly after a clarifying question.
- `single_turn` for a pure, parallelisable step such as a classifier.
- `chat` only for something genuinely user-facing or a multi-level hierarchy.

Leaving the mode unset defaults to something that is often wrong, hence the rule to declare it everywhere.

## Human in the loop

Graph and dynamic workflows both pause cleanly, either with a `RequestInput` or with `require_confirmation` on a node. A paused run resumes from the session history, which is why nodes must be safe to run again. Steps: [How to require human approval](../how-to/require-human-approval.md).

## Known limitations of the demo graph

- **Follow-ups are classified in isolation.** The classifier is `single_turn` and does not see earlier turns, so after "what is 2+3?", a message like "and times 4?" is classified on its own and ends in the apology. To support follow-ups, give the classifier recent history (a mode that includes contents, or the last turns passed through state).
- **A paused task agent captures the next message.** When the calculator asks a clarifying question, the run pauses on it and the user's next message resumes the same agent (the classifier and `capture_request` do not run again), even if it is unrelated ("actually, what time is it?"). That is how task mode works in ADK. If it matters, have the task agent detect off-topic replies and finish with an explanation. `test_workflow_e2e.py::TestClarifyingQuestion` covers the normal case.

## When not to use a graph

- The agent is genuinely conversational, driven turn by turn by the user.
- The flow is trivial (one model and two tools): a plain `Agent` is simpler.
- You need live streaming: graph workflows do not support it.
