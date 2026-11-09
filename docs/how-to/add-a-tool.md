# How to add a tool

> **ADK 2 (`main`)** · Same page for ADK 1: [`v1`](https://github.com/julesrubin/google-adk-template/blob/v1/docs/how-to/add-a-tool.md) · What differs: [ADK 1 vs ADK 2](../explanation/adk1-vs-adk2.md)

Goal: give an agent a new capability, with the logic outside ADK.

1. **Write the business logic** in `src/app/services/<name>_service.py`: pure Python, no ADK imports, enums for closed sets of values. Raise `ValueError` for invalid input.
2. **Write the ADK adapter** in `components/tools/custom/`:

   ```python
   from google.adk.tools import ToolContext
   from google.adk.tools.function_tool import FunctionTool

   from app.services.my_service import my_client
   from app.utils.error import ToolExecutionError

   def my_tool(param: str, tool_context: ToolContext) -> dict:
       """Description the model reads."""
       try:
           return my_client.do(param)
       except ValueError as e:
           raise ToolExecutionError(message=str(e), details={"param": param}) from e

   my_tool_instance = FunctionTool(func=my_tool)
   ```

3. **Write the error message for the model.** `ToolErrorRecoveryPlugin` returns `ToolExecutionError.message` to the model as `{"error": ...}`, so say what was wrong and what a valid value looks like (`Unknown timezone 'X'. Use an IANA name such as 'Europe/Paris'.`). Only the message is returned, not `details`.
4. **Register it** on the agent that needs it:

   ```python
   my_agent = LlmAgent(..., tools=[my_tool_instance])
   ```

   Need a hook only this agent's tools use? Attach a callback ([How to add a callback](add-a-callback.md)).
5. **Test both layers:**

   ```python
   # services: no ADK
   def should_reject_bad_input():
       with pytest.raises(ValueError):
           my_client.do("bad")

   # tool: mock the context
   def should_wrap_errors(mock_tool_context):
       with pytest.raises(ToolExecutionError):
           my_tool("bad", mock_tool_context)
   ```

   Add an end-to-end scenario if you want to prove the model recovers from the error (see `TestToolErrors`).

MCP or a custom tool? See [Services and tools](../explanation/services-and-tools.md#mcp-or-a-custom-tool).
