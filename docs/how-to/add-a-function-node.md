# How to add a function node

> **ADK 2 only (`main`).** ADK 1 has no equivalent: see [ADK 1 vs ADK 2](../explanation/adk1-vs-adk2.md).

Goal: add a deterministic (non-LLM) step to the graph.

1. **Create the node** in `components/nodes/<name>.py`:

   ```python
   from google.adk import Event

   def my_node(node_input: MyInput, user_request: str) -> Event:
       return Event(output=MyOutput(...))
   ```

   - Annotate `node_input`; ADK validates and coerces it.
   - Any other parameter is read **by name** from `ctx.state`; its name must match the state key.
   - Emit exactly one `Event(output=...)`. Add `route=` if a routing dict follows.
2. **Export it** from `components/nodes/__init__.py`.
3. **Wire it** into `edges` in `agent.py`.
4. **Test it** in `src/test/unit/components/nodes/` by calling it directly and asserting on the returned `Event` (`event.actions.route`, `.state_delta`, `.output`).
5. If it reads a state key written elsewhere, add a test that the parameter name equals the key constant (see `TestStateKeyCoupling` in `test_capture_request.py`).

See [Workflow rules](../reference/workflow-rules.md#function-node-parameters).
