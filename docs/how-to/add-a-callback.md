# How to add a callback to one agent

> **ADK 2 (`main`)** · Same page for ADK 1: [`v1`](https://github.com/julesrubin/google-adk-template/blob/v1/docs/how-to/add-a-callback.md) · What differs: [ADK 1 vs ADK 2](../explanation/adk1-vs-adk2.md)

Goal: run something for a single agent (log what only it knows, validate its tool arguments...).

1. **Pick the hook** and the module named after it in `components/callbacks/`: `before_agent.py`, `after_model.py`, `tool_callbacks.py` (create a new module such as `before_model.py` for another hook).
2. **Write the function.** Tag logs `[agent:<name>]`; keep user data out of INFO:

   ```python
   def log_something(callback_context: CallbackContext) -> None:
       logger.info(f"[agent:{callback_context.agent_name}] ...")
   ```

   Return `None` to leave behaviour unchanged. Returning a value short-circuits (a `before_tool_callback` returning a dict replaces the tool call).
3. **Attach it to the agent** in `subagents.py`:

   ```python
   LlmAgent(..., before_agent_callback=log_something)
   ```

   `after_model_callback` also fires for partial chunks when streaming; check `llm_response.partial` if you parse the output. `before_tool_callback` fires for **every** tool of the agent, including the built-in `finish_task`: check `tool.name`.
4. **Test it** in `src/test/unit/components/callbacks/` (`caplog` for the log, assert it returns `None`), and add an assertion in `test_subagents.py` that it is attached.

Must it apply to every agent? Use a plugin instead ([How to add a plugin](add-a-plugin.md)).
