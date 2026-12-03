# How to add a callback to the agent

> **ADK 1 (`v1`)** · Same page for ADK 2: [`main`](https://github.com/julesrubin/google-adk-template/blob/main/docs/how-to/add-a-callback.md) · What differs: [ADK 1 vs ADK 2](../explanation/adk1-vs-adk2.md)

Goal: run something around the agent or its tool calls (log, validate arguments, replace a result).

1. **Pick the hook** and the module named after it in `components/callbacks/`: `before_agent.py`, `after_agent.py`, `tool_callbacks.py` (create another module, such as `before_model.py`, for another hook).
2. **Write the function.** The signature depends on the hook:

   ```python
   # before/after agent
   def log_agent_start(callback_context: CallbackContext) -> None:
       logger.info(f"Agent '{callback_context.agent_name}' execution starting")

   # before tool: return None to run the tool, or a dict to skip it and use the dict
   def check_args(tool: BaseTool, args: dict, tool_context: ToolContext) -> Optional[dict]:
       return None

   # after tool: return None to keep the response, or a dict to replace it
   def tweak(tool: BaseTool, args: dict, tool_context: ToolContext, tool_response: dict) -> Optional[dict]:
       return None
   ```

3. **Attach it to the agent** in `components/agents/root/agent.py`:

   ```python
   root_agent = LlmAgent(..., before_agent_callback=log_agent_start, before_tool_callback=check_args)
   ```

   `before_tool_callback` and `after_tool_callback` run for **every** tool call the agent makes, so check `tool.name` if the callback is meant for one tool.
4. **Mind what you log.** The shipped `log_before_tool` logs the tool arguments at INFO. If arguments can hold user data, log the tool name only, and keep values for DEBUG.
5. **Test it** in `src/test/unit/components/callbacks/`: call the function with a mocked context and assert it returns `None` (or the dict you expect), and add an assertion in `test_root_agent.py` that it is attached.

This template has a single agent, so a callback applies to it. ADK also supports plugins for behaviour that must hold across agents; this branch ships none (see [Plugins and callbacks](../reference/plugins-and-callbacks.md)).
