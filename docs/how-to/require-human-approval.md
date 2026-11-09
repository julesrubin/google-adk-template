# How to require human approval

> **ADK 2 only (`main`).** ADK 1 has no equivalent: see [ADK 1 vs ADK 2](../explanation/adk1-vs-adk2.md).

Goal: pause the workflow until a person approves a step.

## Approve / reject a function node

1. Decorate the node. `rerun_on_resume=True` is mandatory with `require_confirmation`:

   ```python
   from google.adk.workflow import node

   @node(rerun_on_resume=True, require_confirmation=lambda amount: amount > 1000)
   def transfer_funds(amount: int) -> str: ...
   ```

   Pass `require_confirmation=True` to always ask, or a (sync or async) predicate over the node's arguments.
2. The workflow pauses before the body runs. Resume with `{"confirmed": true}` to run it; with `{"confirmed": false}` the body is skipped and the node outputs `{"error": "This tool call is rejected."}`.
3. Keep the body idempotent: a node runs again on resume.

## Ask a free-form question

1. Yield a `RequestInput` from a function node:

   ```python
   from google.adk.events import RequestInput

   def ask_for_approval(plan):
       yield RequestInput(message="Approve? (yes/no)", payload=plan, response_schema=str)
   ```

2. The next edge (or the `await ctx.run_node(...)` caller in a dynamic workflow) receives the human reply as its input. `response_schema` is only a hint: it does not coerce the reply, so parse it yourself.

## Test it

Drive two turns of one session in `test_workflow_e2e.py` (see `TestClarifyingQuestion`): the first pauses, the second resumes.
