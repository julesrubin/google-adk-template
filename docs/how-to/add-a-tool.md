# How to add a tool

> **ADK 1 (`v1`)** · Same page for ADK 2: [`main`](https://github.com/julesrubin/google-adk-template/blob/main/docs/how-to/add-a-tool.md) · What differs: [ADK 1 vs ADK 2](../explanation/adk1-vs-adk2.md)

Goal: give the agent a new capability, with the logic outside ADK.

1. **Write the business logic** in `src/app/services/<name>_service.py`: pure Python, no ADK imports, enums for closed sets of values. Raise `ValueError` for invalid input.
2. **Write the ADK adapter** in `components/tools/custom/`:

   ```python
   from google.adk.tools import ToolContext
   from google.adk.tools.function_tool import FunctionTool

   from app.services.my_service import MyKind, my_client
   from app.utils.error import ToolExecutionError

   def my_tool(kind: MyKind, value: str, tool_context: ToolContext) -> dict:
       """Description the model reads."""
       try:
           return my_client.do(MyKind(kind), value)   # ADK passes the string
       except ValueError as e:
           raise ToolExecutionError(message=str(e), details={"kind": kind}) from e

   my_tool_instance = FunctionTool(func=my_tool)
   ```

   - Annotate a closed set of values with the enum: ADK puts the allowed values in the tool schema. ADK 1.19 passes a plain string, so convert it with `MyKind(kind)`.
   - The docstring is what the model reads to decide when to call the tool.
3. **Know what a failure does.** On this branch a `ToolExecutionError` is not handled: ADK propagates it and the request ends with HTTP 500. If the model should recover from a bad value, validate it in the schema (an enum) rather than relying on an error.
4. **Register the tool** on the agent, in `components/agents/root/agent.py`:

   ```python
   root_agent = LlmAgent(..., tools=[calculate_tool, get_current_time_tool, my_tool_instance])
   ```

   Need a hook for tool calls? Use `before_tool_callback` / `after_tool_callback` ([How to add a callback](add-a-callback.md)).
5. **Test both layers:**

   ```python
   # services: no ADK
   def should_reject_bad_input():
       with pytest.raises(ValueError):
           my_client.do(MyKind.A, "bad")

   # tool: mock the context
   def should_wrap_errors(mock_tool_context):
       with pytest.raises(ToolExecutionError):
           my_tool("a", "bad", mock_tool_context)
   ```

   The `mock_tool_context` fixture lives in `src/test/unit/conftest.py`.

MCP or a custom tool? See [About services and tools](../explanation/services-and-tools.md#mcp-or-a-custom-tool).
